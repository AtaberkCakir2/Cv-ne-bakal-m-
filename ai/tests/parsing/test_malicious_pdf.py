"""Kötü amaçlı PDF'ler (T-073, ai/eval/sizma-testi.md). PDF'ler bellekte elle yazılır; içerik uydurmadır."""

from __future__ import annotations

import time
import zlib
from typing import Any

import pytest

from parsing import backends as backends_module
from parsing import extract_text
from parsing.errors import ErrorCode, PdfError, Reason
from parsing.extract import MAX_CONTENT_BYTES
from tests.parsing.conftest import make_pdf, single_column_cv


def build(objects: list[bytes]) -> bytes:
    """Nesne gövdelerinden xref tablosuyla geçerli bir PDF (1. nesne katalog)."""
    out = bytearray(b"%PDF-1.7\n")
    offsets = []
    for number, body in enumerate(objects, 1):
        offsets.append(len(out))
        out += f"{number} 0 obj\n".encode() + body + b"\nendobj\n"
    xref = len(out)
    out += f"xref\n0 {len(objects) + 1}\n0000000000 65535 f \n".encode()
    out += b"".join(f"{o:010d} 00000 n \n".encode() for o in offsets)
    out += f"trailer\n<< /Size {len(objects) + 1} /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF\n".encode()
    return bytes(out)


def stream(data: bytes, extra: bytes = b"") -> bytes:
    packed = zlib.compress(data, 9)
    return b"<< /Length %d /Filter /FlateDecode %s>>\nstream\n" % (len(packed), extra) + packed + b"\nendstream"


def one_page(content: bytes, *, catalog_extra: bytes = b"", xobject: bytes | None = None) -> bytes:
    resources = b"/Font << /F1 5 0 R >>" + (b" /XObject << /X1 6 0 R >>" if xobject else b"")
    objects = [
        b"<< /Type /Catalog /Pages 2 0 R " + catalog_extra + b">>",
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] /Resources << " + resources + b" >> /Contents 4 0 R >>",
        stream(content),
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
    ]
    if xobject is not None:
        objects.append(stream(xobject, b"/Type /XObject /Subtype /Form /BBox [0 0 595 842] "))
    return build(objects)


def text(lines: list[str], size: float = 11, lead: float = 14) -> bytes:
    body = [f"BT /F1 {size} Tf {lead} TL 40 800 Td".encode()]
    body += [b"(" + line.encode("latin-1") + b") Tj T*" for line in lines]
    return b"\n".join([*body, b"ET"])


CV_LINES = ["Yetenekler: Python, Docker, Git, SQL", "Deneyim: FastAPI ile servis gelistirdim."] * 6


def assert_rejected(data: bytes, reason: Reason, code: ErrorCode, *, max_seconds: float = 5) -> None:
    started = time.perf_counter()
    with pytest.raises(PdfError) as e:
        extract_text(data)
    assert (e.value.reason, e.value.code) == (reason, code)
    assert time.perf_counter() - started < max_seconds


def test_compression_bomb_is_rejected_before_text_extraction() -> None:
    # ~60 KB dosya, açılınca 60 MB içerik: eskiden pdfplumber hepsini belleğe açıyordu (400 MB'lık örnekte +383 MB).
    bomb = one_page(b" " * 60_000_000)
    assert len(bomb) < 100_000
    assert_rejected(bomb, Reason.TOO_MUCH_CONTENT, ErrorCode.PDF_TOO_LARGE)


def test_bomb_hidden_in_form_xobject_is_counted() -> None:
    bomb = one_page(text(CV_LINES) + b"\n/X1 Do", xobject=b" " * (MAX_CONTENT_BYTES + 1_000_000))
    assert_rejected(bomb, Reason.TOO_MUCH_CONTENT, ErrorCode.PDF_TOO_LARGE)


def test_word_flood_is_rejected_quickly() -> None:
    # 1 puntoluk yazıyla tek sayfaya ~100 bin kelime: eskiden sayfa başına ~25 sn ve ~580 MB.
    flood = one_page(text([" ".join(["abc"] * 40)] * 2500, size=1, lead=0.3))
    assert_rejected(flood, Reason.TOO_MUCH_CONTENT, ErrorCode.PDF_TOO_LARGE)


def test_cyclic_page_tree_does_not_hang() -> None:
    cyclic = build(
        [
            b"<< /Type /Catalog /Pages 2 0 R >>",
            b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
            b"<< /Type /Pages /Parent 2 0 R /Kids [2 0 R] /Count 1 >>",
        ]
    )
    started = time.perf_counter()
    try:
        result = extract_text(cyclic)
    except PdfError as e:
        assert e.code == ErrorCode.PDF_UNREADABLE
    else:
        assert result.needs_ocr and result.text == ""
    assert time.perf_counter() - started < 5


def test_javascript_and_open_action_are_ignored() -> None:
    # Sadece metin okunur; eylem ve betikler hiçbir kütüphanede çalıştırılmaz.
    data = one_page(text(CV_LINES), catalog_extra=b"/OpenAction << /S /JavaScript /JS (app.alert(1);) >> ")
    result = extract_text(data)
    assert "Python, Docker, Git" in result.text and "app.alert" not in result.text


def test_normal_cv_is_well_under_the_limits() -> None:
    data = make_pdf([single_column_cv()] * 5)
    content, chars = backends_module.content_size(data, max_bytes=MAX_CONTENT_BYTES, max_chars=10**9)
    assert content < MAX_CONTENT_BYTES // 100
    assert 0 < chars < 10_000
    assert extract_text(data).page_count == 5


def test_worker_time_limit_in_content_check_is_not_swallowed(monkeypatch: pytest.MonkeyPatch) -> None:
    class SoftTimeLimitExceeded(Exception):  # noqa: N818 — Celery'deki adla aynı olmalı
        pass

    def timed_out(_: bytes, **__: Any) -> None:
        raise SoftTimeLimitExceeded()

    monkeypatch.setattr(backends_module, "content_size", timed_out)
    with pytest.raises(SoftTimeLimitExceeded):
        extract_text(make_pdf([single_column_cv()]))
