"""Kötü amaçlı PDF'ler (T-073, ai/eval/sizma-testi.md). PDF'ler bellekte elle yazılır; içerik uydurmadır."""

from __future__ import annotations

import base64
import time
import zlib
from collections.abc import Callable
from typing import Any

import pymupdf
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


# --- Süzgeç zincirleri (PR #234 incelemesi, Anıl): her adım bütçeyle açılır ----------------------------------------


def _run_length(data: bytes) -> bytes:
    out = bytearray()
    for i in range(0, len(data), 128):
        chunk = data[i : i + 128]
        out += bytes([len(chunk) - 1]) + chunk
    return bytes(out + b"\x80")


def _lzw_pack(codes: list[int]) -> bytes:
    """Kodları PDF LZW biçiminde (EarlyChange 1) bit dizisine yazar; tablo büyüklüğünü çözücü gibi izler."""
    bits, value, size, width, first = 0, 0, 258, 9, True
    for code in [*codes, 257]:
        value, bits = (value << width) | code, bits + width
        if code == 256:
            size, width, first = 258, 9, True
            continue
        if not first and size < 4096:
            size += 1
        first = False
        if size + 1 >= 1 << width and width < 12:
            width += 1
    pad = -bits % 8
    return (value << pad).to_bytes((bits + pad) // 8, "big")


def _lzw_spaces(top: int, repeats: int, blocks: int = 1) -> bytes:
    """Boşluk dizisi: 258 + i kodu i + 2 boşluktur; `top` koduna kadar kurulur, sonra o kod tekrarlanır. Bloklar
    arasında tablo sıfırlanır (256), tablo hiç dolmaz: MuPDF dolu tabloda son girdileri oluşturmuyor."""
    block = [32, *range(258, top + 1), *[top] * repeats]
    return _lzw_pack([*block, *([256, *block] * (blocks - 1))])


def _encoded(name: str, data: bytes) -> bytes:
    encoders: dict[str, Callable[[bytes], bytes]] = {
        "/FlateDecode": lambda d: zlib.compress(d, 9),
        "/ASCIIHexDecode": lambda d: d.hex().encode() + b">",
        "/ASCII85Decode": lambda d: base64.a85encode(d) + b"~>",
        "/RunLengthDecode": _run_length,
    }
    return encoders[name](data)


def chained(content: bytes, filters: list[str], *, raw: bytes | None = None) -> bytes:
    """Süzgeç dizisi PDF sırasıyla (ilk süzgeç ilk çözülür); `raw` verilirse kodlanmış akış odur."""
    if raw is None:
        raw = content
        for name in reversed(filters):
            raw = _encoded(name, raw)
    head = b"<< /Length %d /Filter [%s] >>\nstream\n" % (len(raw), " ".join(filters).encode())
    return build(
        [
            b"<< /Type /Catalog /Pages 2 0 R >>",
            b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
            b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] /Resources << /Font << /F1 5 0 R >> >> "
            b"/Contents 4 0 R >>",
            head + raw + b"\nendstream",
            b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
        ]
    )


@pytest.mark.parametrize(
    "filters",
    [
        ["/FlateDecode", "/FlateDecode"],
        ["/ASCII85Decode", "/FlateDecode"],
        ["/ASCIIHexDecode"],
        ["/RunLengthDecode"],
        ["/ASCIIHexDecode", "/RunLengthDecode", "/FlateDecode"],
    ],
    ids=lambda f: "+".join(n[1:4] for n in f),
)
def test_filter_chain_is_measured_like_the_library_decodes_it(filters: list[str]) -> None:
    content = text(CV_LINES)
    data = chained(content, filters)
    with pymupdf.open(stream=data, filetype="pdf") as doc:
        assert doc.xref_stream(4) == content  # MuPDF de aynı içeriği görüyor
    assert backends_module.content_size(data, max_bytes=MAX_CONTENT_BYTES, max_chars=10**9)[0] == len(content)
    assert "Python, Docker, Git" in extract_text(data).text


def test_lzw_stream_is_measured_like_the_library_decodes_it() -> None:
    # Tablo dolmadan (4096 girdi) karşılaştırılır: dolarken MuPDF son girdileri oluşturmuyor; gerçek kodlayıcılar
    # orada tabloyu sıfırlar. Bizim çözücü o durumda fazla sayar (güvenli taraf).
    data = chained(b"", ["/LZWDecode"], raw=_lzw_spaces(3999, 3))
    with pymupdf.open(stream=data, filetype="pdf") as doc:
        expected = len(doc.xref_stream(4))
    assert expected == sum(range(1, 3744)) + 3 * 3743
    assert backends_module.content_size(data, max_bytes=MAX_CONTENT_BYTES, max_chars=10**9)[0] == expected


def test_double_flate_bomb_is_rejected() -> None:
    # ~1 KB'lık dosya, 200 MB içerik. Zincir PyMuPDF'le bütçesiz açılıyordu: 2 GB'lık örnekte ~290 MB geçici bellek
    # ve "bozuk PDF" hatası (PDF_UNREADABLE); şimdi ~25 MB ve PDF_TOO_LARGE.
    inner = zlib.compressobj(9)
    packed = b"".join(inner.compress(b" " * 1_000_000) for _ in range(200)) + inner.flush()
    bomb = chained(b"", ["/FlateDecode", "/FlateDecode"], raw=zlib.compress(packed, 9))
    assert len(bomb) < 2_000
    assert_rejected(bomb, Reason.TOO_MUCH_CONTENT, ErrorCode.PDF_TOO_LARGE)


def test_lzw_bomb_is_rejected() -> None:
    bomb = chained(b"", ["/LZWDecode"], raw=_lzw_spaces(3999, 90, blocks=12))  # ~67 KB → ~88 MB
    assert len(bomb) < 80_000
    assert_rejected(bomb, Reason.TOO_MUCH_CONTENT, ErrorCode.PDF_TOO_LARGE)
