"""PDF kütüphanelerinden kelime + koordinat okuma. Her şey bellekte; diske hiçbir şey yazılmaz."""

from __future__ import annotations

import base64
import io
import zlib

import pdfplumber
import pymupdf

from parsing.layout import Page, Word

# Kalınlık taklidi: bazı araçlar kalın yazıyı aynı harfi en çok bu kadar (pt) kaydırarak iki kez basar; ikinci kopya
# atılmazsa metin "PPyytthhoonn" çıkar, yetkinlik de e-posta da bulunmaz.
DUPLICATE_TOLERANCE = 1.0


def upright(data: bytes) -> bytes:
    """Yan veya ters kaydedilmiş sayfaları düzeltir: yazısı sayfa çevrilmemişken düz duran sayfanın `/Rotate` değeri
    kaldırılır. Yazısı da döndürülmüş (açılınca düz görünen) yatay sayfalara dokunmaz. Dosya bellekte kalır."""
    with pymupdf.open(stream=data, filetype="pdf") as doc:
        turned = False
        for page in doc:
            if page.rotation:
                rotation = page.rotation
                page.set_rotation(0)
                if _mostly_horizontal(page):
                    turned = True
                else:
                    page.set_rotation(rotation)
        return bytes(doc.tobytes()) if turned else data


def _mostly_horizontal(page: pymupdf.Page) -> bool:
    horizontal = total = 0
    for block in page.get_text("dict", flags=pymupdf.TEXT_PRESERVE_WHITESPACE)["blocks"]:
        for line in block.get("lines", ()):
            size = sum(len(span["text"]) for span in line["spans"])
            total += size
            horizontal += size if line["dir"][0] > 0.9 else 0
    return horizontal > total / 2


def pdfplumber_pages(data: bytes) -> list[Page]:
    with pdfplumber.open(io.BytesIO(data)) as pdf:
        return [
            Page(
                width=float(page.width),
                height=float(page.height),
                words=[
                    Word(float(w["x0"]), float(w["top"]), float(w["x1"]), float(w["bottom"]), str(w["text"]))
                    for w in page.dedupe_chars(tolerance=DUPLICATE_TOLERANCE).extract_words(
                        keep_blank_chars=False, use_text_flow=False
                    )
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
    """Akışın açılmış boyu; bütçe aşılınca durur (dönen değer o zaman bütçenin üstündedir). Süzgeç zinciri
    (`[/ASCII85Decode /FlateDecode]`, `[/FlateDecode /FlateDecode]` …) sırayla, her adım bütçeyle açılır. Zincirde
    oran çarpılır: 4 KB'lık çift Flate akışı 2 GB içerik demektir; PyMuPDF bunu bütçesiz açıp kendi korumasıyla
    ~300 MB'ta kesiyordu."""
    kind, value = doc.xref_get_key(xref, "Filter")
    if kind == "null":
        return len(doc.xref_stream_raw(xref))
    names = [_FILTER_ALIASES.get(n, n) for n in value.strip("[] ").replace("/", " /").split()]
    if not all(n in _DECODERS for n in names):
        # Görüntü süzgeçleri (DCT, JPX, CCITT, JBIG2) sayfa içeriğinde geçersizdir; PyMuPDF'in korumasına kalır.
        return len(doc.xref_stream(xref))
    data = doc.xref_stream_raw(xref)
    for name in names:
        data = _DECODERS[name](data, budget)
        if len(data) > budget:
            break
    return len(data)


_CHUNK = 1 << 20
_WHITESPACE = b" \t\r\n\f\x00"


def _flate(data: bytes, budget: int) -> bytes:
    inflater = zlib.decompressobj()
    out = bytearray()
    pending = data
    try:
        while pending and len(out) <= budget:
            out += inflater.decompress(pending, _CHUNK)
            pending = inflater.unconsumed_tail
    except zlib.error:
        pass  # bozuk akış: açılabilen kadarı sayılır, okumayı kütüphaneler dener
    return bytes(out)


def _ascii_hex(data: bytes, budget: int) -> bytes:
    digits = bytes(c for c in data.split(b">", 1)[0] if c not in _WHITESPACE)
    try:
        return bytes.fromhex((digits + b"0" * (len(digits) % 2)).decode("ascii"))
    except ValueError:
        return b""


def _ascii85(data: bytes, budget: int) -> bytes:
    # Çıktı en çok girdinin 4 katı ("z": 1 bayt → 4 sıfır bayt); girdi dosya boyuyla sınırlı.
    body = data.split(b"~>", 1)[0].removeprefix(b"<~")
    try:
        return base64.a85decode(body, ignorechars=_WHITESPACE)
    except ValueError:
        return b""


def _run_length(data: bytes, budget: int) -> bytes:
    out = bytearray()
    i = 0
    while i < len(data) and len(out) <= budget:
        n = data[i]
        if n == 128:
            break
        if n < 128:
            out += data[i + 1 : i + 2 + n]
            i += n + 2
        else:
            out += data[i + 1 : i + 2] * (257 - n)
            i += 2
    return bytes(out)


def _lzw(data: bytes, budget: int) -> bytes:
    """LZWDecode (EarlyChange 1; PDF'te varsayılan). Bir kod en çok 4 KB'a açılır, bütçe her koddan sonra bakılır."""
    out = bytearray()
    table = [bytes([i]) for i in range(256)] + [b"", b""]
    width, buffer, bits, prev = 9, 0, 0, b""
    for byte in data:
        buffer, bits = (buffer << 8) | byte, bits + 8
        while bits >= width:
            bits -= width
            code = (buffer >> bits) & ((1 << width) - 1)
            if code == 256:
                table, width, prev = table[:258], 9, b""
                continue
            if code == 257:
                return bytes(out)
            if code < len(table):
                entry = table[code]
            elif code == len(table) and prev:
                entry = prev + prev[:1]
            else:
                return bytes(out)  # bozuk akış
            out += entry
            if prev and len(table) < 4096:
                table.append(prev + entry[:1])
            prev = entry
            if len(table) + 1 >= 1 << width and width < 12:
                width += 1
            if len(out) > budget:
                return bytes(out)
    return bytes(out)


_DECODERS = {
    "/FlateDecode": _flate,
    "/ASCIIHexDecode": _ascii_hex,
    "/ASCII85Decode": _ascii85,
    "/RunLengthDecode": _run_length,
    "/LZWDecode": _lzw,
}
_FILTER_ALIASES = {
    "/Fl": "/FlateDecode",
    "/AHx": "/ASCIIHexDecode",
    "/A85": "/ASCII85Decode",
    "/RL": "/RunLengthDecode",
    "/LZW": "/LZWDecode",
}


def inspect(data: bytes) -> tuple[int, bool]:
    """(sayfa sayısı, şifreli mi). Açılamazsa kütüphanenin hatası yükselir."""
    with pymupdf.open(stream=data, filetype="pdf") as doc:
        encrypted = bool(doc.needs_pass) and not doc.authenticate("")
        return doc.page_count, encrypted
