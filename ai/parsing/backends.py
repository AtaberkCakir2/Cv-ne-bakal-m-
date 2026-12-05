"""PDF kütüphanelerinden kelime + koordinat okuma. Her şey bellekte; diske hiçbir şey yazılmaz."""

from __future__ import annotations

import io
import zlib

import pdfplumber
import pymupdf

from parsing.layout import Page, Word


def pdfplumber_pages(data: bytes) -> list[Page]:
    with pdfplumber.open(io.BytesIO(data)) as pdf:
        return [
            Page(
                width=float(page.width),
                height=float(page.height),
                words=[
                    Word(float(w["x0"]), float(w["top"]), float(w["x1"]), float(w["bottom"]), str(w["text"]))
                    for w in page.extract_words(keep_blank_chars=False, use_text_flow=False)
                ],
            )
            for page in pdf.pages
        ]


def pymupdf_pages(data: bytes) -> list[Page]:
    with pymupdf.open(stream=data, filetype="pdf") as doc:
        pages = []
        for page in doc:
            words = [
                Word(float(x0), float(y0), float(x1), float(y1), str(text))
                for x0, y0, x1, y1, text, *_ in page.get_text("words")
            ]
            pages.append(Page(width=float(page.rect.width), height=float(page.rect.height), words=words))
        return pages


def content_size(data: bytes, *, max_bytes: int, max_chars: int) -> tuple[int, int]:
    """(sayfa içeriği + form XObject'lerin açılmış bayt toplamı, PyMuPDF metin uzunluğu). T-073: pdfplumber
    akışları sınırsız açar; birkaç yüz KB'lık sıkıştırma bombası yüzlerce MB bellek, 1 puntoluk kelime yığını
    sayfa başına ~25 sn harcatır. Bu ölçüm hızlıdır, Flate akışlarını parça parça açar ve sınır aşılınca durur
    (dönen değer o zaman sınırın üstündedir). Görseller sayılmaz: metin okurken açılmazlar."""
    with pymupdf.open(stream=data, filetype="pdf") as doc:
        xrefs = [x for page in doc for x in page.get_contents()]
        xrefs += [x for x in range(1, doc.xref_length()) if doc.xref_get_key(x, "Subtype") == ("name", "/Form")]
        total = 0
        for xref in dict.fromkeys(xrefs):
            total += _stream_size(doc, xref, max_bytes - total)
            if total > max_bytes:
                return total, 0
        chars = 0
        for page in doc:
            chars += len(page.get_text("text"))
            if chars > max_chars:
                break
        return total, chars


def _stream_size(doc: pymupdf.Document, xref: int, budget: int) -> int:
    kind, value = doc.xref_get_key(xref, "Filter")
    if kind == "null":
        return len(doc.xref_stream_raw(xref))
    if value.strip("[] ") != "/FlateDecode":
        # Başka süzgeçler CV'lerde nadir; PyMuPDF'in kendi bomba korumasıyla açılır.
        return len(doc.xref_stream(xref))
    inflater = zlib.decompressobj()
    pending = doc.xref_stream_raw(xref)
    size = 0
    try:
        while pending and size <= budget:
            size += len(inflater.decompress(pending, _CHUNK))
            pending = inflater.unconsumed_tail
    except zlib.error:
        pass  # bozuk akış: açılabilen kadarı sayılır, okumayı kütüphaneler dener
    return size


_CHUNK = 1 << 20


def inspect(data: bytes) -> tuple[int, bool]:
    """(sayfa sayısı, şifreli mi). Açılamazsa kütüphanenin hatası yükselir."""
    with pymupdf.open(stream=data, filetype="pdf") as doc:
        encrypted = bool(doc.needs_pass) and not doc.authenticate("")
        return doc.page_count, encrypted
