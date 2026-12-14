"""Taranmış CV'ler için OCR yedeği (T-029).

Kurallar (karar #9, kabul kriteri):
- Tamamen bellek içi. Sayfalar PyMuPDF ile 300 DPI görüntüye çevrilir ve Tesseract'a stdin'den verilir, metin
  stdout'tan okunur. `pdf2image` (PDF'i geçici dosyaya yazar) ve `pytesseract` (görüntüyü geçici dosyaya yazar)
  bu yüzden kullanılmaz.
- OCR metni ve Tesseract'ın stderr'i loglanmaz, hata mesajına girmez.
- Tesseract kurulu değilse veya çalışamazsa `OcrError` (sözleşmede INTERNAL); bu kullanıcının dosyasının suçu değildir.
  OCR çalışıp yine metin çıkmazsa `PdfError(NO_TEXT)` (sözleşmede NO_TEXT_FOUND).
"""

from __future__ import annotations

import logging
import os
import shutil
import subprocess  # noqa: S404 — sabit argümanlarla, kabuk olmadan çalışır
import time
from collections.abc import Iterator, Sequence
from dataclasses import replace

import pymupdf

from parsing.errors import PdfError, Reason
from parsing.extract import MIN_TEXT_CHARS, ParseResult, extract_text
from parsing.layout import normalize

DPI = 300
LANGUAGES = "tur+eng"
PAGE_TIMEOUT_SECONDS = 120
# Bozuk veya kötü niyetli PDF'te dev sayfa belleği doldurmasın: A3'ün 300 DPI hali (4961 px) sığar, üstü küçültülür.
MAX_PAGE_SIDE_PX = 5000
# Boş sayfada Tesseract birkaç gürültü karakteri dönebilir; bu kadar harf yoksa metin çıkmamış sayılır.
MIN_LETTERS = 20
# Sayfanın en az bu kadarını tek görsel kaplıyorsa taranmış sayfadır (fotoğraf veya logo değil).
SCANNED_IMAGE_SHARE = 0.5

logger = logging.getLogger(__name__)


class OcrError(RuntimeError):
    """Tesseract çalıştırılamadı. Mesajda CV içeriği olmaz."""


def extract_with_ocr(data: bytes, *, budget_s: float | None = None) -> ParseResult:
    """PDF'ten metin çıkarır; metin `MIN_TEXT_CHARS`'tan kısaysa OCR'a başvurur. Worker'ın giriş noktası.
    `budget_s`: OCR'ın bütün sayfalar için en fazla süresi (analizin kalan bütçesinden); aşılırsa `OcrError`."""
    result = extract_text(data)  # boyut, sayfa sayısı ve şifre denetimleri burada
    if result.needs_ocr:
        text = ocr_pdf(data, budget_s=budget_s)
        if len(text) > len(result.text) or (result.garbled and len(text) >= MIN_TEXT_CHARS):
            result = ParseResult(text=text, page_count=result.page_count, backend="tesseract", multi_column_pages=0)
    elif scanned := _scanned_pages(data, result.page_texts):
        result = _fill_scanned(data, result, scanned, budget_s)
    if sum(c.isalpha() for c in result.text) < MIN_LETTERS:
        raise PdfError(Reason.NO_TEXT)
    return result


def _scanned_pages(data: bytes, texts: tuple[str, ...]) -> list[int]:
    """Metni olmayan ama büyük ölçüde görselle kaplı sayfalar (metinli CV'ye eklenmiş taranmış sayfa)."""
    empty = [i for i, t in enumerate(texts) if sum(c.isalpha() for c in t) < MIN_LETTERS]
    if not empty:
        return []
    with pymupdf.open(stream=data, filetype="pdf") as doc:
        return [i for i in empty if _image_share(doc[i]) >= SCANNED_IMAGE_SHARE]


def _image_share(page: pymupdf.Page) -> float:
    area = abs(page.rect.get_area())
    if not area:  # bozuk (boyutsuz) sayfa
        return 0.0
    return max(
        (abs((pymupdf.Rect(i["bbox"]) & page.rect).get_area()) / area for i in page.get_image_info()), default=0.0
    )


def _fill_scanned(data: bytes, result: ParseResult, scanned: list[int], budget_s: float | None) -> ParseResult:
    """Taranmış sayfaların OCR metnini yerine koyar. OCR çalışamazsa diğer sayfaların metniyle devam edilir."""
    try:
        read = _ocr_pages(data, budget_s=budget_s, only=scanned)
    except OcrError:
        logger.warning("taranmış sayfalar okunamadı: %d / %d", len(scanned), result.page_count)
        return result
    texts = [read.get(i, text) for i, text in enumerate(result.page_texts)]
    return replace(result, text=normalize("\n\n".join(texts)), page_texts=tuple(texts))


def ocr_pdf(data: bytes, *, budget_s: float | None = None) -> str:
    """Tüm sayfaların OCR metni; kurallar `_ocr_pages`'te."""
    return normalize("\n\n".join(_ocr_pages(data, budget_s=budget_s).values()))


def _ocr_pages(data: bytes, *, budget_s: float | None, only: Sequence[int] | None = None) -> dict[int, str]:
    """Sayfaları (`only`: sadece bu numaralar) sırayla OCR'dan geçirir: sayfa numarası → metin. Sayfa başına zaman
    aşımı `PAGE_TIMEOUT_SECONDS` ile bütçeden kalan sürenin küçüğüdür; bütçe biterse `OcrError` (işçinin 180 sn sınırına
    OCR yüzünden takılmasın)."""
    command = _command()
    deadline = None if budget_s is None else time.monotonic() + budget_s
    texts: dict[int, str] = {}
    for number, page in _render_pages(data, only):
        timeout = float(PAGE_TIMEOUT_SECONDS)
        if deadline is not None:
            timeout = min(timeout, deadline - time.monotonic())
            if timeout <= 0:
                raise OcrError("OCR için ayrılan süre doldu")
        texts[number] = _run(command, page, timeout)
    return texts


def _render_pages(data: bytes, only: Sequence[int] | None = None) -> Iterator[tuple[int, bytes]]:
    try:
        with pymupdf.open(stream=data, filetype="pdf") as doc:
            for number, page in enumerate(doc.pages()):
                if only is not None and number not in only:
                    continue
                longest = max(page.rect.width, page.rect.height)
                if longest <= 0:  # bozuk (boyutsuz) sayfa: görüntüsü yok, atlanır
                    continue
                dpi = min(DPI, int(MAX_PAGE_SIDE_PX * 72 / longest))
                yield number, page.get_pixmap(dpi=dpi, colorspace=pymupdf.csGRAY).tobytes("png")
    except pymupdf.FileDataError as exc:
        raise PdfError(Reason.CORRUPT) from exc


def _command() -> list[str]:
    binary = os.environ.get("TESSERACT_CMD") or shutil.which("tesseract")
    if not binary:
        raise OcrError("Tesseract bulunamadı (PATH veya TESSERACT_CMD)")
    return [binary, "stdin", "stdout", "-l", LANGUAGES, "--dpi", str(DPI)]


def _run(command: list[str], png: bytes, timeout: float = PAGE_TIMEOUT_SECONDS) -> str:
    try:
        done = subprocess.run(  # noqa: S603 — komut sabit, girdi sadece stdin'den
            command, input=png, capture_output=True, timeout=timeout, check=False
        )
    except FileNotFoundError:
        raise OcrError("Tesseract bulunamadı (PATH veya TESSERACT_CMD)") from None
    except subprocess.TimeoutExpired:
        # `from None`: TimeoutExpired yarım OCR çıktısını taşır, hata zincirinde kalmasın.
        raise OcrError(f"Tesseract {timeout:.0f} saniyede bitmedi") from None
    if done.returncode != 0:
        logger.warning("Tesseract çıkış kodu: %s", done.returncode)
        raise OcrError(f"Tesseract hata verdi (çıkış kodu {done.returncode})")
    return done.stdout.decode("utf-8", errors="replace")
