"""Sahada görülen sıra dışı PDF'ler: çift basılmış kalın yazı, harf aralığı açılmış başlık, yan/ters sayfa, bozuk font
eşlemesi, kaybolan tire, marka işaretleri."""

from __future__ import annotations

import pymupdf
import pytest

from extraction.extract import extract_skills
from parsing import backends, extract_text
from parsing.layout import Page, Word, normalize
from pii import mask
from tests.parsing.conftest import _font_buffer, make_pdf, single_column_cv

LINES = [
    "Elif Kaya",
    "elif.kaya@example.com",
    "DENEYİM",
    "Yazılım Stajyeri, Örnek Yazılım 01/2023 06/2024",
    "Python ve Docker ile servis geliştirdim.",
    "PostgreSQL üzerinde sorgu yazdım, Git kullandım.",
    "EĞİTİM",
    "Örnek Üniversitesi, Bilgisayar Mühendisliği bölümü, lisans derecesi",
    "YETENEKLER",
    "Python, Docker, Kubernetes, React, PostgreSQL, Redis, Linux",
]


def draw(*, shifts: tuple[float, ...] = (0.0,), spacing: float = 0.0, rotation: int = 0) -> bytes:
    """`shifts`: her harfin basıldığı kaymalar; `spacing`: büyük harfli satırlarda ve adda harf aralığı."""
    font = pymupdf.Font(fontbuffer=_font_buffer())
    with pymupdf.open() as doc:
        page = doc.new_page()
        page.insert_font(fontname="F", fontbuffer=_font_buffer())
        for i, line in enumerate(LINES):
            x, y = 50.0, 60 + 24 * i
            for c in line:
                for dx in shifts:
                    page.insert_text((x + dx, y), c, fontname="F", fontsize=11)
                x += font.text_length(c, 11) + (spacing if i == 0 or line.isupper() else 0)
        page.set_rotation(rotation)
        return bytes(doc.tobytes())


def flat(data: bytes) -> str:
    return " ".join(extract_text(data).text.split())


EXPECTED = " ".join(LINES)


@pytest.mark.parametrize("shift", [0.2, 0.5, 0.9])
def test_double_printed_bold_is_read_once(shift: float) -> None:
    text = flat(draw(shifts=(0.0, shift)))
    assert text == EXPECTED
    assert "kaya" not in mask(text, "tr").text.casefold()


@pytest.mark.parametrize("spacing", [2, 4, 6, 9])
def test_spaced_letters_become_words(spacing: float) -> None:
    """ "E L İ F  K A Y A" ad olarak maskelenir, "Y E T E N E K L E R" başlık olarak tanınır, harfler R/C sayılmaz."""
    text = flat(draw(spacing=spacing))
    assert text == EXPECTED
    assert "KAYA" not in mask(text, "tr").text.upper()
    assert "R" not in {s.skill for s in extract_skills(text, "tr")}


def test_few_single_letters_are_not_joined() -> None:
    items = [*single_column_cv(), (50.0, 700.0, "Diller: C R Go", 11)]
    assert "C R Go" in flat(make_pdf([items]))


@pytest.mark.parametrize("rotation", [90, 180, 270])
def test_sideways_page_is_read_upright(rotation: int) -> None:
    assert flat(draw(rotation=rotation)) == EXPECTED


@pytest.mark.parametrize("rotation", [90, 180, 270])
def test_page_that_already_looks_upright_is_untouched(rotation: int) -> None:
    """Yatay sayfa: içerik döndürülmüş, `/Rotate` ile düz görünüyor."""
    with pymupdf.open() as doc:
        page = doc.new_page(width=842, height=842)
        page.insert_font(fontname="F", fontbuffer=_font_buffer())
        page.set_rotation(rotation)
        for i, line in enumerate(LINES):
            point = pymupdf.Point(50, 60 + 24 * i) * page.derotation_matrix
            page.insert_text(point, line, fontname="F", fontsize=11, rotate=rotation)
        data = bytes(doc.tobytes())
    assert backends.upright(data) is data
    assert flat(data) == EXPECTED


def _page(text: str) -> list[Page]:
    words = text.split()
    return [Page(600, 800, [Word(50 + 60 * (i % 8), 50 + 20 * (i // 8), 100, 60, w) for i, w in enumerate(words)])]


def test_unmapped_font_falls_back_and_then_needs_ocr(monkeypatch: pytest.MonkeyPatch) -> None:
    data = make_pdf([single_column_cv()])
    broken = "Elif " + "(cid:12)(cid:7)a(cid:3) " * 150
    monkeypatch.setattr(backends, "pdfplumber_pages", lambda _: _page(broken))
    assert extract_text(data).backend == "pymupdf"

    monkeypatch.setattr(backends, "pymupdf_pages", lambda _: _page("\ufffd\ufffda\ufffd " * 150))
    result = extract_text(data)
    assert result.needs_ocr and result.garbled
    assert "cid" not in result.text and "\ufffd" not in result.text


def test_a_few_unmapped_bullets_do_not_need_ocr(monkeypatch: pytest.MonkeyPatch) -> None:
    text = "(cid:127) Python ve Docker ile servis geliştirdim " * 8
    monkeypatch.setattr(backends, "pdfplumber_pages", lambda _: _page(text))
    result = extract_text(make_pdf([single_column_cv()]))
    assert result.backend == "pdfplumber" and not result.needs_ocr


@pytest.mark.parametrize(
    ("raw", "clean"),
    [
        ("01/2023 \u00ad 06/2024", "01/2023 - 06/2024"),
        ("2021\u00ad2024", "2021-2024"),
        ("full\u00adstack", "full-stack"),
        ("Postgre\u00ad\nSQL", "PostgreSQL"),
        ("Java™, Oracle®, C♯", "Java, Oracle, C#"),
    ],
)
def test_hyphen_and_marks(raw: str, clean: str) -> None:
    assert normalize(raw) == clean
