"""CV PDF'inden metin çıkarma (T-020).

Kurallar (karar #9, kabul kriteri):
- Tamamen bellek içi: girdi `bytes`, dosya diske yazılmaz, metin loglanmaz.
- Önce pdfplumber; hata verirse veya çok az metin çıkarsa PyMuPDF yedeği denenir, uzun olan alınır.
- Çok sütunlu CV düzeni `layout` modülünde okuma sırasına dizilir.
- Bozuk / şifreli / büyük PDF için sözleşmedeki hata kodlarıyla `PdfError`.

Metin `MIN_TEXT_CHARS`'tan kısaysa `needs_ocr=True` döner; OCR (T-029) ve gerekirse NO_TEXT_FOUND
hatası bir üst katmanın işidir.
"""

from __future__ import annotations

import logging
from collections.abc import Callable
from dataclasses import dataclass, field
from typing import Literal

from parsing import backends
from parsing.errors import PdfError, Reason
from parsing.layout import Page, normalize, page_text, unmapped

MAX_BYTES = 5 * 1024 * 1024
MAX_PAGES = 5
MIN_TEXT_CHARS = 200
# Karakterlerin bu oranından fazlası harfe çevrilemediyse (fontun eşlemesi bozuk) metne güvenilmez: yedek kütüphane,
# o da okuyamazsa OCR denenir.
MAX_UNMAPPED_RATIO = 0.1
# T-073: kötü amaçlı PDF'e karşı (ai/eval/sizma-testi.md). Sentetik CV'lerde içerik ~7 KB ve ~1.300 karakter;
# 5 sayfalık yoğun gerçek CV ~25 bin karakter. Sınırlar bunların çok üstünde.
MAX_CONTENT_BYTES = 10 * 1024 * 1024
MAX_TEXT_CHARS = 50_000

Backend = Literal["pdfplumber", "pymupdf", "tesseract"]

logger = logging.getLogger(__name__)


def _is_time_limit(exc: BaseException) -> bool:
    """İşçinin süre aşımı (Celery/billiard `SoftTimeLimitExceeded`) `Exception`'dan türer; "bozuk PDF" sayılıp
    yutulmamalı, görevin kendisi bitmeli. ai/ Celery'ye bağımlı olmasın diye sınıf adına bakılır."""
    return type(exc).__name__ == "SoftTimeLimitExceeded"


@dataclass(frozen=True)
class ParseResult:
    text: str
    page_count: int
    backend: Backend
    multi_column_pages: int
    page_texts: tuple[str, ...] = field(default=(), repr=False)  # sayfa sayfa metin (yarısı taranmış PDF için)
    garbled: bool = False  # font eşlemesi bozuk, metnin çoğu eksik

    @property
    def needs_ocr(self) -> bool:
        return self.garbled or len(self.text) < MIN_TEXT_CHARS


def extract_text(data: bytes, *, max_bytes: int = MAX_BYTES, max_pages: int = MAX_PAGES) -> ParseResult:
    if len(data) > max_bytes:
        raise PdfError(Reason.TOO_MANY_BYTES)
    if b"%PDF-" not in data[:1024]:
        raise PdfError(Reason.NOT_PDF)

    try:
        page_count, encrypted = backends.inspect(data)
    except Exception as exc:  # noqa: BLE001 — açılamayan her dosya "bozuk" sayılır
        if _is_time_limit(exc):
            raise
        logger.info("PDF açılamadı: %s", type(exc).__name__)
        raise PdfError(Reason.CORRUPT) from exc
    if encrypted:
        raise PdfError(Reason.ENCRYPTED)
    if page_count > max_pages:
        raise PdfError(Reason.TOO_MANY_PAGES)
    try:
        content, chars = backends.content_size(data, max_bytes=MAX_CONTENT_BYTES, max_chars=MAX_TEXT_CHARS)
    except Exception as exc:  # noqa: BLE001 — ölçülemeyen dosya (PyMuPDF'in bomba koruması dahil) "bozuk" sayılır
        if _is_time_limit(exc):
            raise
        logger.info("PDF içeriği ölçülemedi: %s", type(exc).__name__)
        raise PdfError(Reason.CORRUPT) from exc
    if content > MAX_CONTENT_BYTES or chars > MAX_TEXT_CHARS:
        logger.info("PDF içeriği sınırı aşıyor: %d bayt, %d karakter", content, chars)
        raise PdfError(Reason.TOO_MUCH_CONTENT)

    try:
        data = backends.upright(data)
    except Exception as exc:  # noqa: BLE001 — sayfa yönü düzeltilemezse dosya olduğu gibi okunur
        if _is_time_limit(exc):
            raise
        logger.warning("sayfa yönü düzeltilemedi: %s", type(exc).__name__)

    readers: list[tuple[Backend, Callable[[bytes], list[Page]]]] = [
        ("pdfplumber", backends.pdfplumber_pages),
        ("pymupdf", backends.pymupdf_pages),
    ]
    best: ParseResult | None = None
    for name, read in readers:
        try:
            result = _build(read(data), name)
        except Exception as exc:  # noqa: BLE001 — bir kütüphane düşerse diğeri denenir
            if _is_time_limit(exc):
                raise
            logger.warning("%s ile okunamadı: %s", name, type(exc).__name__)
            continue
        if best is None or (not result.garbled, len(result.text)) > (not best.garbled, len(best.text)):
            best = result
        if not best.needs_ocr:
            break

    if best is None:
        raise PdfError(Reason.CORRUPT)
    return best


def _build(pages: list[Page], backend: Backend) -> ParseResult:
    texts: list[str] = []
    multi = 0
    for page in pages:
        text, has_columns = page_text(page)
        texts.append(text)
        multi += has_columns
    raw = "\n\n".join(texts)
    return ParseResult(
        text=normalize(raw),
        page_count=len(pages),
        backend=backend,
        multi_column_pages=multi,
        page_texts=tuple(normalize(t) for t in texts),
        garbled=(bad := unmapped(raw)) > 0
        and bad > MAX_UNMAPPED_RATIO * (bad + sum(c.isalnum() for c in normalize(raw))),
    )
