"""Markdown rapordan baskıya hazır PDF ve düzenlenebilir Word üretir (ara sınav ve final raporu).

Biçim kuralları LEE Tez ve Proje Yazım Kılavuzu'ndan (bkz. README.md).
Kullanım (repo kökünde):
    python docs/ara-rapor/uret.py                  # ara sınav raporu -> docs/ara-rapor/cikti/
    python docs/ara-rapor/uret.py --rapor final    # final raporu -> docs/final-rapor/cikti/
    --kaynak, --cikti, --ad, --sekiller seçilen raporun ayarını değiştirir; --teslim için bkz. main().
Gerekli: pymupdf, python-docx, Google Chrome, Times New Roman yazı tipi.
"""

import argparse
import hashlib
import html
import json
import re
import shutil
import subprocess
import sys
import tempfile
from dataclasses import dataclass, field
from pathlib import Path

import pymupdf as fitz
from docx import Document
from docx.enum.section import WD_ORIENT, WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import (
    WD_ALIGN_PARAGRAPH,
    WD_LINE_SPACING,
    WD_TAB_ALIGNMENT,
    WD_TAB_LEADER,
)
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

ROOT = Path(__file__).parent
REPO = ROOT.parents[1]
OUT = ROOT / "cikti"
IMG = ROOT / "img"
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
TIMES = r"C:\Windows\Fonts\times.ttf"
FILE_NAME = "CareerAI_Ara_Sinav_Raporu"

# Şekil no -> (görsel, genişlik cm, yatay sayfa mı). SVG görseller üretim sırasında PNG'ye çevrilir.
FIGURES = {
    1: (IMG / "sekil1.png", 15.0, False),
    2: (IMG / "sekil2.png", 23.7, True),
    3: (IMG / "sekil3.png", 13.5, False),
    4: (IMG / "sekil4.png", 23.7, True),
    5: (IMG / "sekil5.png", 8.5, False),
    6: (IMG / "sekil6.png", 11.0, False),
}

# --rapor hazır ayarları: (kaynak, çıktı klasörü, dosya adı, şekil tablosu). Final şekilleri taslaktaki
# "**Şekil N. ...**" ve "[Görsel: ...]" satırlarına göre. Şekil 4 (veri tabanı) için ara rapordaki sadeleştirilmiş
# yatay görsel kullanılır: backend/app/db/erd.svg sayfaya sığınca yazılar ~2 punto oluyor (kılavuz alt sınırı 8 punto).
RAPORLAR = {
    "ara": (ROOT / "ara-sinav-raporu.md", OUT, FILE_NAME, FIGURES),
    "final": (
        REPO / "docs" / "final-rapor" / "final-rapor.md",
        REPO / "docs" / "final-rapor" / "cikti",
        "CareerAI_Final_Raporu",
        {
            # Ara rapordaki görselden; SSE kutusu, Playwright ve öneri okundaki "maskelenmiş metin" çıkarıldı (22.12.2026).
            1: (REPO / "docs" / "final-rapor" / "img" / "sekil1.png", 15.0, False),
            # Ara rapordaki görselle aynı; üst üste binen "Öğrenci" ve ilk mesaj yazısı ayrıldı (23.12.2026).
            2: (REPO / "docs" / "final-rapor" / "img" / "sekil2.png", 23.7, True),
            # Ara rapordaki görselle aynı; sistem kutusunun başlığı çalışma adı "CareerAI" yerine ürün adı.
            3: (REPO / "docs" / "final-rapor" / "img" / "sekil3.png", 13.5, False),
            # Ara rapordaki görselle aynı; consents bağının etiketi "rıza" yerine "onay" (karar #45: açık rıza istenmez).
            4: (REPO / "docs" / "final-rapor" / "img" / "sekil4.png", 23.7, True),
        },
    ),
}

TOC_INDENT = {"h2": 0.5, "h3": 1.0}  # içindekilerde 2. derece 0,5 cm, 3. derece 1 cm girinti


@dataclass
class Block:
    kind: str  # h0 (numarasız), h1, h2, h3, p, bullet, table, table_cap, fig_cap, figure, sign, ref, abbr, toc, lot, lof, meta
    text: str = ""
    rows: list[list[str]] = field(default_factory=list)
    number: int = 0


def parse(md: str) -> tuple[list[list[str]], list[list[str]], list[Block]]:
    md = re.sub(r"<!--.*?-->", "", md, flags=re.DOTALL).replace("\r", "")
    outer, inner, body = re.split(r"\n---\n", md, maxsplit=2)
    groups = lambda part: [g.strip().split("\n") for g in part.strip().split("\n\n") if g.strip()]
    blocks: list[Block] = []
    section = ""
    for chunk in re.split(r"\n\s*\n", body):
        chunk = chunk.strip()
        if not chunk or chunk == "---":
            continue
        if not chunk.startswith("|"):
            # Satırları bölünmüş paragraf tek satır olur (Word'de satır sonu kalmasın).
            chunk = re.sub(r"[ \t]*\n[ \t]*", " ", chunk)
        if chunk.startswith("# "):
            title = chunk[2:].strip()
            section = title
            kind = "h1" if re.match(r"\d+\. ", title) else "h0"
            blocks.append(Block(kind, title))
        elif chunk.startswith("## "):
            blocks.append(Block("h2", chunk[3:].strip()))
        elif chunk.startswith("### "):
            blocks.append(Block("h3", chunk[4:].strip()))
        elif chunk.startswith("|"):
            rows = [[c.strip() for c in line.strip("|").split("|")] for line in chunk.split("\n")]
            blocks.append(Block("table", rows=[r for i, r in enumerate(rows) if i != 1]))
        elif chunk.startswith("• "):
            blocks.append(Block("bullet", chunk[2:]))
        elif m := re.fullmatch(r"\*\*Tablo (\d+)\. (.*)\*\*", chunk):
            blocks.append(Block("table_cap", m[2], number=int(m[1])))
        elif m := re.fullmatch(r"\*\*Şekil (\d+)\. (.*)\*\*", chunk):
            blocks.append(Block("figure", number=int(m[1])))
            blocks.append(Block("fig_cap", m[2], number=int(m[1])))
        elif chunk.startswith("[Görsel:"):
            continue
        elif section == "İÇİNDEKİLER":
            blocks.append(Block("toc"))
        elif section == "TABLOLAR DİZİNİ":
            blocks.append(Block("lot"))
        elif section == "ŞEKİLLER DİZİNİ":
            blocks.append(Block("lof"))
        elif section == "KAYNAKLAR":
            blocks.append(Block("ref", chunk))
        elif section == "KISALTMALAR DİZİNİ":
            blocks.append(Block("abbr", chunk))
        elif section in ("ÖZET", "ABSTRACT") and len(chunk.split()) < 25 and not chunk.startswith(("Anahtar", "Keywords")):
            blocks.append(Block("meta", chunk))
        elif re.search(r"\s{5,}", chunk):
            blocks.append(Block("sign", chunk))
        else:
            blocks.append(Block("p", chunk))
    return groups(outer), groups(inner), blocks


def clean(text: str) -> str:
    return re.sub(r"\*([^*]+)\*", r"\1", text).replace("`", "")


# ---------------------------------------------------------------- HTML / PDF
CSS = """
@page { size: A4; margin: 3cm 2cm 3cm 4cm; }
@page cover { margin: 2cm 3cm; }
@page land { size: A4 landscape; margin: 4cm 3cm 2cm 3cm; }
* { box-sizing: border-box; }
body { font-family: 'Times New Roman', serif; font-size: 12pt; color: #000; margin: 0; }
p { margin: 6pt 0; line-height: 1.72; text-align: justify; orphans: 2; widows: 2; }
.single p, p.single { line-height: 1.15; }
h1, h2, h3 { font-size: 12pt; font-weight: bold; line-height: 1.15; margin: 6pt 0; text-align: left; break-after: avoid; }
h1 { break-before: page; }
.h0 { text-align: center; margin: 0 0 24pt 0; }
.cover { page: cover; position: relative; height: 25.6cm; break-after: page; text-align: center; line-height: 1.15; }
.cover div { position: absolute; left: 0; right: 0; }
.bullet { margin: 6pt 0 6pt 1.5cm; text-indent: -0.75cm; }
.bullet span { display: inline-block; width: 0.75cm; text-indent: 0; }
.cap { font-weight: bold; text-align: center; line-height: 1.15; margin: 6pt 0; break-after: avoid; }
.figcap { break-after: auto; break-before: avoid; }
table { border-collapse: collapse; margin: 6pt auto 12pt; width: 100%; max-width: 15cm; font-size: 10.5pt; line-height: 1.15; break-inside: avoid; }
th, td { padding: 0 0.15cm; height: 0.5cm; text-align: center; vertical-align: middle; font-weight: normal; }
th { font-weight: bold; border-top: 0.75pt solid #000; border-bottom: 0.75pt solid #000; }
tr { break-inside: avoid; }
tr:last-child td { border-bottom: 0.75pt solid #000; }
thead { display: table-header-group; }
.fig { text-align: center; margin: 6pt 0; break-after: avoid; }
.landwrap { page: land; break-before: page; break-after: page; }
.ref { line-height: 1.15; margin: 6pt 0 6pt 1cm; text-indent: -1cm; }
.abbr { line-height: 1.15; }
.meta { line-height: 1.72; margin: 0; text-align: left; }
.sign { display: flex; justify-content: space-between; line-height: 1.15; margin-top: 24pt; }
.tocl { display: flex; align-items: baseline; line-height: 1.15; margin: 3pt 0; }
.tocl .t { flex: 0 1 auto; }
.tocl .d { flex: 1 1 auto; border-bottom: 1px dotted #000; margin: 0 4px; transform: translateY(-3px); }
mark { background: #ffe066; }
.mk { position: absolute; font-size: 1px; color: #fff; }
"""

OUTER_TOPS = [4, 12, 18, 22, 26]
INNER_TOPS = [4, 8, 12, 16, 20, 24]


def h(text: str) -> str:
    t = html.escape(text)
    t = re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", t)
    t = re.sub(r"\*([^*]+)\*", r"<i>\1</i>", t)
    t = t.replace("`", "")
    return re.sub(r"(\[DOLDUR[^\]]*\])", r"<mark>\1</mark>", t)


def cover_html(groups: list[list[str]], tops: list[int], logo: bool) -> str:
    assert len(groups) == len(tops), (len(groups), len(tops))
    parts = []
    for i, (group, top) in enumerate(zip(groups, tops)):
        lines = "<br>".join(h(x) for x in group)
        if logo and i == 0:
            logo_uri = (IMG / "logo.png").resolve().as_uri()  # nisantasi.edu.tr Kurumsal Kimlik, lacivert tik
            lines = f'<img src="{logo_uri}" alt="İstanbul Nişantaşı Üniversitesi" style="height:2cm;display:block;margin:0 auto 0.3cm">' + lines
        parts.append(f'<div style="top:{top - 2}cm">{lines}</div>')
    return f'<section class="cover">{"".join(parts)}</section>'


def index_entries(blocks: list[Block]) -> tuple[list[Block], list[Block], list[Block]]:
    headings = [b for b in blocks if b.kind in ("h0", "h1", "h2", "h3")]
    return headings, [b for b in blocks if b.kind == "table_cap"], [b for b in blocks if b.kind == "fig_cap"]


def toc_line(text: str, page: str, indent: float = 0) -> str:
    return (
        f'<div class="tocl" style="padding-left:{indent}cm"><span class="t">{h(text)}</span>'
        f'<span class="d"></span><span>{page}</span></div>'
    )


def body_html(blocks: list[Block], pages: dict[str, str], marks: bool) -> str:
    headings, tables, figures = index_entries(blocks)
    out: list[str] = []

    def mark(key: str) -> str:
        return f'<span class="mk">§{key}§</span>' if marks else ""

    i = 0
    while i < len(blocks):
        b = blocks[i]
        if b.kind == "h0":
            out.append(f'<h1 class="h0">{mark(f"H{id(b)}")}{h(b.text)}</h1>')
        elif b.kind == "h1":
            out.append(f'<h1>{mark(f"H{id(b)}")}{h(b.text)}</h1>')
        elif b.kind in ("h2", "h3"):
            out.append(f'<{b.kind}>{mark(f"H{id(b)}")}{h(b.text)}</{b.kind}>')
        elif b.kind == "p":
            out.append(f"<p>{h(b.text)}</p>")
        elif b.kind == "meta":
            out.append(f'<p class="meta">{h(b.text)}</p>')
        elif b.kind == "bullet":
            out.append(f'<p class="bullet"><span>•</span>{h(b.text)}</p>')
        elif b.kind == "sign":
            left, right = re.split(r"\s{5,}", b.text)
            out.append(f'<div class="sign"><span>{h(left)}</span><span>{h(right)}</span></div>')
        elif b.kind == "ref":
            out.append(f'<p class="ref">{h(b.text)}</p>')
        elif b.kind == "abbr":
            out.append(f'<p class="abbr">{h(b.text)}</p>')
        elif b.kind == "table_cap":
            out.append(f'<p class="cap">{mark(f"T{b.number}")}Tablo {b.number}. {h(b.text)}</p>')
        elif b.kind == "table":
            head, *rest = b.rows
            ths = "".join(f"<th>{h(c)}</th>" for c in head)
            trs = "".join("<tr>" + "".join(f"<td>{h(c)}</td>" for c in r) + "</tr>" for r in rest)
            out.append(f"<table><thead><tr>{ths}</tr></thead><tbody>{trs}</tbody></table>")
        elif b.kind == "figure":
            img, width, land = FIGURES[b.number]
            cap = blocks[i + 1]
            uri = img.resolve().as_uri()
            fig = (
                f'<div class="fig"><img src="{uri}" style="width:{width}cm;max-height:{13.7 if land else 20.5}cm;'
                f'object-fit:contain"></div><p class="cap figcap">{mark(f"F{b.number}")}Şekil {b.number}. {h(cap.text)}</p>'
            )
            out.append(f'<div class="landwrap">{fig}</div>' if land else fig)
            i += 1
        elif b.kind == "toc":
            for e in headings:
                if e.text == "İÇİNDEKİLER":
                    continue
                out.append(toc_line(e.text, pages.get(f"H{id(e)}", "0"), TOC_INDENT.get(e.kind, 0)))
        elif b.kind == "lot":
            out += [toc_line(f"Tablo {e.number}. {e.text}", pages.get(f"T{e.number}", "0")) for e in tables]
        elif b.kind == "lof":
            out += [toc_line(f"Şekil {e.number}. {e.text}", pages.get(f"F{e.number}", "0")) for e in figures]
        i += 1
    return "\n".join(out)


def chrome_pdf(doc_html: str, name: str) -> Path:
    path = OUT / f"_{name}.html"
    path.write_text(doc_html, encoding="utf-8")
    pdf = OUT / f"_{name}.pdf"
    pdf.unlink(missing_ok=True)
    # Ayrı profil: kullanıcının Chrome'u açıkken komut açık pencereye devredilip PDF sessizce üretilmiyordu.
    profile = tempfile.mkdtemp(prefix="uret-chrome-")
    try:
        result = subprocess.run(
            [CHROME, "--headless=new", "--disable-gpu", "--no-pdf-header-footer", "--allow-file-access-from-files",
             f"--user-data-dir={profile}", f"--print-to-pdf={pdf.resolve()}", path.resolve().as_uri()],
            check=False, capture_output=True, timeout=180,
        )  # fmt: skip
    finally:
        path.unlink()
        shutil.rmtree(profile, ignore_errors=True)
    if result.returncode != 0 or not pdf.exists() or pdf.stat().st_size == 0:
        stderr = result.stderr.decode("utf-8", errors="replace").strip()[-800:]
        raise SystemExit(f"Chrome PDF üretmedi ({pdf}), çıkış kodu {result.returncode}.\n{stderr}")
    return pdf


def roman(n: int) -> str:
    out = ""
    for v, s in ((10, "x"), (9, "ix"), (5, "v"), (4, "iv"), (1, "i")):
        while n >= v:
            out += s
            n -= v
    return out


def build_pdf(outer: list[list[str]], inner: list[list[str]], blocks: list[Block]) -> tuple[Path, dict[str, str]]:
    covers = cover_html(outer, OUTER_TOPS, True) + cover_html(inner, INNER_TOPS, False)

    def page_doc(pages: dict[str, str], marks: bool) -> str:
        return (
            f'<!doctype html><html lang="tr"><head><meta charset="utf-8"><style>{CSS}</style></head><body>'
            f"{covers}{body_html(blocks, pages, marks)}</body></html>"
        )

    # 1. geçiş: işaretlerle hangi başlık hangi sayfada, bul.
    first = chrome_pdf(page_doc({}, True), "gecis1")
    doc = fitz.open(first)
    locations: dict[str, int] = {}
    for idx, page in enumerate(doc):
        for key in re.findall(r"§([HTF]\d+)§", page.get_text()):
            locations[key] = idx
    giris_block = next(b for b in blocks if b.kind == "h1")
    giris = locations[f"H{id(giris_block)}"]
    doc.close()
    first.unlink()

    def label(idx: int) -> str:
        return str(idx - giris + 1) if idx >= giris else roman(idx - 1)

    pages = {k: label(v) for k, v in locations.items()}

    # 2. geçiş: gerçek numaralarla, işaretsiz.
    second = chrome_pdf(page_doc(pages, False), "gecis2")
    doc = fitz.open(second)
    for idx, page in enumerate(doc):
        if idx < 2:
            continue
        text = label(idx)
        font = fitz.Font(fontfile=TIMES)
        width = font.text_length(text, 12)
        rect = page.rect
        landscape = rect.width > rect.height
        right = rect.width - (3 if landscape else 2) * 72 / 2.54
        page.insert_text((right - width, rect.height - 1.5 * 72 / 2.54), text, fontsize=12, fontname="tnr", fontfile=TIMES)
    doc.set_metadata({"title": "Yapay Zekâ Destekli Kariyer ve Eğitim Yönlendirme Sistemi", "author": "Ataberk Çakır, Burak Doğan, Anıl Akyıl"})
    final = OUT / f"{FILE_NAME}.pdf"
    doc.save(final, garbage=3, deflate=True)
    count = doc.page_count
    doc.close()
    second.unlink()
    print(f"PDF: {final.name}, {count} sayfa, Giriş sayfası (dosyada): {giris + 1}")
    return final, pages


# ---------------------------------------------------------------- Word
def set_font(run, size: float = 12, bold: bool | None = None, italic: bool | None = None) -> None:
    run.font.name = "Times New Roman"
    run._element.get_or_add_rPr().get_or_add_rFonts().set(qn("w:eastAsia"), "Times New Roman")
    run.font.size = Pt(size)
    run.font.color.rgb = RGBColor(0, 0, 0)
    if bold is not None:
        run.bold = bold
    if italic is not None:
        run.italic = italic


def add_text(par, text: str, size: float = 12, bold: bool | None = None) -> None:
    for part in re.split(r"(\*\*[^*]+\*\*|\*[^*]+\*|\[DOLDUR[^\]]*\])", text.replace("`", "")):
        if not part:
            continue
        if part.startswith("[DOLDUR"):
            run = par.add_run(part)
            set_font(run, size, bold)
            highlight = OxmlElement("w:highlight")
            highlight.set(qn("w:val"), "yellow")
            run._element.get_or_add_rPr().append(highlight)
        elif part.startswith("**"):
            set_font(par.add_run(part[2:-2]), size, True)
        elif part.startswith("*"):
            set_font(par.add_run(part[1:-1]), size, bold, True)
        else:
            set_font(par.add_run(part), size, bold)


def fmt(par, *, line: float = 1.5, before: float = 6, after: float = 6, align=WD_ALIGN_PARAGRAPH.JUSTIFY, keep_next=False) -> None:
    pf = par.paragraph_format
    pf.line_spacing = line
    pf.line_spacing_rule = WD_LINE_SPACING.MULTIPLE
    pf.space_before = Pt(before)
    pf.space_after = Pt(after)
    pf.alignment = align
    pf.keep_with_next = keep_next
    pf.widow_control = True


def margins(section, top: float, bottom: float, left: float, right: float) -> None:
    section.top_margin, section.bottom_margin = Cm(top), Cm(bottom)
    section.left_margin, section.right_margin = Cm(left), Cm(right)
    section.footer_distance = Cm(1.5)


def page_field(section, numfmt: str | None, start: int | None) -> None:
    section.footer.is_linked_to_previous = False
    par = section.footer.paragraphs[0]
    par.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    if not par.runs:
        run = par.add_run()
        set_font(run)
        for tag, text in (("begin", None), (None, " PAGE "), ("end", None)):
            if tag:
                el = OxmlElement("w:fldChar")
                el.set(qn("w:fldCharType"), tag)
            else:
                el = OxmlElement("w:instrText")
                el.text = text
            run._element.append(el)
    # add_section önceki bölümün ayarlarını kopyalar: eski numara ayarı kalırsa numaralama her bölümde başa döner.
    sect = section._sectPr
    for old in sect.findall(qn("w:pgNumType")):
        sect.remove(old)
    if numfmt:
        pg = OxmlElement("w:pgNumType")
        pg.set(qn("w:fmt"), numfmt)
        if start is not None:
            pg.set(qn("w:start"), str(start))
        cols = sect.find(qn("w:cols"))
        if cols is not None:
            cols.addprevious(pg)
        else:
            sect.append(pg)


def outline(par, level: int) -> None:
    el = OxmlElement("w:outlineLvl")
    el.set(qn("w:val"), str(level))
    par._p.get_or_add_pPr().append(el)


def table_borders(table) -> None:
    def edge(cell, name: str) -> None:
        tc_pr = cell._tc.get_or_add_tcPr()
        borders = tc_pr.find(qn("w:tcBorders"))
        if borders is None:
            borders = OxmlElement("w:tcBorders")
            tc_pr.append(borders)
        el = OxmlElement(f"w:{name}")
        for k, v in (("val", "single"), ("sz", "6"), ("space", "0"), ("color", "000000")):
            el.set(qn(f"w:{k}"), v)
        borders.append(el)

    for cell in table.rows[0].cells:
        edge(cell, "top")
        edge(cell, "bottom")
    for cell in table.rows[-1].cells:
        edge(cell, "bottom")


def cover_docx(doc, groups: list[list[str]], tops: list[int], logo: bool) -> None:
    previous = 2.0
    for i, (group, top) in enumerate(zip(groups, tops)):
        lines = group
        if logo and i == 0:
            par = doc.add_paragraph()
            par.add_run().add_picture(str(IMG / "logo.png"), height=Cm(2))
            fmt(par, line=1.0, before=0, after=0, align=WD_ALIGN_PARAGRAPH.CENTER)
            par.paragraph_format.space_before = Cm(max(top - previous, 0))
            previous = top + 2.3
            top = previous
        for j, line in enumerate(lines):
            par = doc.add_paragraph()
            add_text(par, line)
            fmt(par, line=1.0, before=0, after=0, align=WD_ALIGN_PARAGRAPH.CENTER)
            if j == 0:
                # 12 punto tek satır ≈ 0,49 cm; bir sonraki öğe kılavuzdaki konumdan başlasın.
                par.paragraph_format.space_before = Cm(max(top - previous, 0))
        previous = top + len(lines) * 0.49


def build_docx(outer: list[list[str]], inner: list[list[str]], blocks: list[Block], pages: dict[str, str]) -> Path:
    doc = Document()
    style = doc.styles["Normal"]
    style.font.name = "Times New Roman"
    style.font.size = Pt(12)
    style.element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    for section in doc.sections:
        section.page_width, section.page_height = Cm(21), Cm(29.7)
    first = doc.sections[0]
    margins(first, 2, 2, 3, 3)
    cover_docx(doc, outer, OUTER_TOPS, True)
    doc.add_page_break()
    cover_docx(doc, inner, INNER_TOPS, False)

    roman_sec = doc.add_section(WD_SECTION.NEW_PAGE)
    margins(roman_sec, 3, 3, 4, 2)
    page_field(roman_sec, "lowerRoman", 1)
    headings, tables, figures = index_entries(blocks)
    first_h1 = next(b for b in blocks if b.kind == "h1")

    def toc(text: str, page: str, indent: float = 0) -> None:
        par = doc.add_paragraph()
        add_text(par, f"{clean(text)}\t{page}")
        fmt(par, line=1.0, before=3, after=3, align=WD_ALIGN_PARAGRAPH.LEFT)
        par.paragraph_format.left_indent = Cm(indent)
        par.paragraph_format.tab_stops.add_tab_stop(Cm(15), WD_TAB_ALIGNMENT.RIGHT, WD_TAB_LEADER.DOTS)

    def portrait_section(numfmt=None) -> None:
        sec = doc.add_section(WD_SECTION.NEW_PAGE)
        sec.orientation = WD_ORIENT.PORTRAIT
        sec.page_width, sec.page_height = Cm(21), Cm(29.7)
        margins(sec, 3, 3, 4, 2)
        page_field(sec, numfmt, None)

    numfmt_now = "lowerRoman"
    i = 0
    need_break = False
    while i < len(blocks):
        b = blocks[i]
        if b.kind in ("h0", "h1"):
            if b is first_h1:
                sec = doc.add_section(WD_SECTION.NEW_PAGE)
                margins(sec, 3, 3, 4, 2)
                page_field(sec, "decimal", 1)
                numfmt_now = "decimal"
                new_page = False
            else:
                new_page = need_break
            par = doc.add_paragraph()
            par.paragraph_format.page_break_before = new_page
            add_text(par, b.text, bold=True)
            if b.kind == "h0":
                fmt(par, line=1.0, before=0, after=24, align=WD_ALIGN_PARAGRAPH.CENTER, keep_next=True)
            else:
                fmt(par, line=1.0, align=WD_ALIGN_PARAGRAPH.LEFT, keep_next=True)
            if b.text != "İÇİNDEKİLER":
                outline(par, 0)
            need_break = True
        elif b.kind in ("h2", "h3"):
            par = doc.add_paragraph()
            add_text(par, b.text, bold=True)
            fmt(par, line=1.0, align=WD_ALIGN_PARAGRAPH.LEFT, keep_next=True)
            outline(par, 1 if b.kind == "h2" else 2)
        elif b.kind == "p":
            par = doc.add_paragraph()
            add_text(par, b.text)
            fmt(par)
        elif b.kind == "meta":
            par = doc.add_paragraph()
            add_text(par, b.text)
            fmt(par, before=0, after=0, align=WD_ALIGN_PARAGRAPH.LEFT)
        elif b.kind == "bullet":
            par = doc.add_paragraph()
            add_text(par, f"•\t{b.text}")
            fmt(par)
            par.paragraph_format.left_indent = Cm(1.5)
            par.paragraph_format.first_line_indent = Cm(-0.75)
        elif b.kind == "sign":
            left, right = re.split(r"\s{5,}", b.text)
            par = doc.add_paragraph()
            add_text(par, f"{left}\t{right}")
            fmt(par, line=1.0, before=24, after=0, align=WD_ALIGN_PARAGRAPH.LEFT)
            par.paragraph_format.tab_stops.add_tab_stop(Cm(15), WD_TAB_ALIGNMENT.RIGHT)
        elif b.kind == "ref":
            par = doc.add_paragraph()
            add_text(par, b.text)
            fmt(par, line=1.0)
            par.paragraph_format.left_indent = Cm(1)
            par.paragraph_format.first_line_indent = Cm(-1)
        elif b.kind == "abbr":
            par = doc.add_paragraph()
            add_text(par, b.text)
            fmt(par, line=1.0)
        elif b.kind == "table_cap":
            par = doc.add_paragraph()
            add_text(par, f"Tablo {b.number}. {b.text}", bold=True)
            fmt(par, line=1.0, align=WD_ALIGN_PARAGRAPH.CENTER, keep_next=True)
        elif b.kind == "table":
            head = b.rows[0]
            table = doc.add_table(rows=len(b.rows), cols=len(head))
            table.alignment = WD_TABLE_ALIGNMENT.CENTER
            for r, row in enumerate(b.rows):
                for c, value in enumerate(row):
                    cell = table.cell(r, c)
                    par = cell.paragraphs[0]
                    add_text(par, value, size=10.5, bold=r == 0)
                    fmt(par, line=1.0, before=0, after=0, align=WD_ALIGN_PARAGRAPH.CENTER)
            table_borders(table)
            tr_pr = table.rows[0]._tr.get_or_add_trPr()
            tr_pr.append(OxmlElement("w:tblHeader"))
            spacer = doc.add_paragraph()
            fmt(spacer, line=1.0, before=0, after=6)
        elif b.kind == "figure":
            img, width, land = FIGURES[b.number]
            cap = blocks[i + 1]
            if land:
                sec = doc.add_section(WD_SECTION.NEW_PAGE)
                sec.orientation = WD_ORIENT.LANDSCAPE
                sec.page_width, sec.page_height = Cm(29.7), Cm(21)
                margins(sec, 4, 2, 3, 3)
                page_field(sec, numfmt_now, None)
            par = doc.add_paragraph()
            fmt(par, line=1.0, align=WD_ALIGN_PARAGRAPH.CENTER, keep_next=True)
            pix = fitz.Pixmap(str(img))
            max_h = 13.7 if land else 20.5
            w = min(width, max_h * pix.width / pix.height)
            par.add_run().add_picture(str(img), width=Cm(w))
            cap_par = doc.add_paragraph()
            add_text(cap_par, f"Şekil {b.number}. {cap.text}", bold=True)
            fmt(cap_par, line=1.0, align=WD_ALIGN_PARAGRAPH.CENTER)
            if land:
                portrait_section(numfmt_now)
            i += 1
        elif b.kind == "toc":
            for e in headings:
                if e.text != "İÇİNDEKİLER":
                    toc(e.text, pages.get(f"H{id(e)}", ""), TOC_INDENT.get(e.kind, 0))
        elif b.kind == "lot":
            for e in tables:
                toc(f"Tablo {e.number}. {e.text}", pages.get(f"T{e.number}", ""))
        elif b.kind == "lof":
            for e in figures:
                toc(f"Şekil {e.number}. {e.text}", pages.get(f"F{e.number}", ""))
        i += 1
    doc.core_properties.title = "Yapay Zekâ Destekli Kariyer ve Eğitim Yönlendirme Sistemi"
    doc.core_properties.author = "Ataberk Çakır, Burak Doğan, Anıl Akyıl"
    path = OUT / f"{FILE_NAME}.docx"
    doc.save(path)
    print(f"Word: {path.name}")
    return path


def load_figures(path: Path) -> dict[int, tuple[Path, float, bool]]:
    """Şekil tablosu JSON'u: {"1": {"gorsel": "docs/ara-rapor/img/sekil1.png", "genislik": 15, "yatay": false}}.

    Görsel yolları repo köküne göredir (mutlak yol da olur); genişlik cm, yatay sayfa isteğe bağlı.
    """
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return {int(k): (REPO / v["gorsel"], float(v["genislik"]), bool(v.get("yatay", False))) for k, v in data.items()}
    except (OSError, ValueError, KeyError, TypeError) as e:
        raise SystemExit(f"Şekil tablosu okunamadı ({path}): {e!r}") from e


def raster(img: Path, width: float, land: bool, tmp: Path) -> Path:
    """SVG'yi baskıdaki boyutunda 300 dpi PNG'ye çevirir (Word SVG almaz); diğer görseller olduğu gibi kalır."""
    if img.suffix.lower() != ".svg":
        return img
    with fitz.open(img) as svg:
        rect = svg[0].rect
        width_cm = min(width, (13.7 if land else 20.5) * rect.width / rect.height)
        zoom = width_cm / 2.54 * 300 / rect.width
        png = tmp / f"{img.stem}-{hashlib.sha1(str(img.resolve()).encode()).hexdigest()[:8]}.png"
        svg[0].get_pixmap(matrix=fitz.Matrix(zoom, zoom)).save(png)
    return png


def main() -> int:
    """`python uret.py` → ara rapor, docs/ara-rapor/cikti/ (repoda, öğrenci numarasız); `--rapor final` → final raporu.

    `--teslim KLASOR` → basılacak kopya KLASOR'e üretilir; öğrenci numaraları KLASOR/kapak.json'dan
    ({"Ataberk ÇAKIR": "...", ...}) okunur. Numaralar kişisel veri olduğu için repoya girmez (CLAUDE.md kural 4);
    KLASOR repo dışında olmalı.
    """
    global OUT, FIGURES, FILE_NAME
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description="Markdown rapordan baskıya hazır PDF ve Word üretir (LEE kılavuzu).")
    parser.add_argument("--rapor", choices=RAPORLAR, default="ara", help="hazır ayar (varsayılan: ara)")
    parser.add_argument("--kaynak", type=Path, help="kaynak markdown dosyası")
    parser.add_argument("--ad", help="çıktı dosya adı, uzantısız")
    parser.add_argument(
        "--sekiller",
        type=Path,
        help='şekil tablosu JSON\'u: {"1": {"gorsel": "docs/ara-rapor/img/sekil1.png", "genislik": 15, "yatay": false}};'
        " yollar repo köküne göre, genişlik cm, SVG olabilir",
    )
    where = parser.add_mutually_exclusive_group()
    where.add_argument("--cikti", type=Path, help="çıktı klasörü")
    where.add_argument("--teslim", type=Path, help="öğrenci numaralı basılacak kopya için repo dışı klasör")
    args = parser.parse_args()

    if args.kaynak and args.rapor == "ara" and not (args.cikti or args.ad or args.teslim):
        raise SystemExit("--kaynak ile --rapor final ya da --cikti/--ad verin: ara raporun çıktıları üzerine yazılmasın.")
    if args.ad and Path(args.ad).name != args.ad:
        raise SystemExit("--ad sadece dosya adı olmalı (klasör ayırıcısı olmadan).")
    source, OUT, FILE_NAME, FIGURES = RAPORLAR[args.rapor]
    source = args.kaynak or source
    OUT = (args.cikti or OUT).resolve()
    FILE_NAME = args.ad or FILE_NAME
    if args.sekiller:
        FIGURES = load_figures(args.sekiller)
    if not source.is_file():
        raise SystemExit(f"Kaynak bulunamadı: {source}")
    text = source.read_text(encoding="utf-8")
    if args.teslim:
        OUT = args.teslim.resolve()
        if REPO in OUT.parents or OUT == REPO:
            raise SystemExit("Teslim klasörü repo dışında olmalı: öğrenci numaraları commit'lenmesin.")
        if not (OUT / "kapak.json").is_file():
            raise SystemExit(f"Öğrenci numaraları için {OUT / 'kapak.json'} gerekli.")
        numbers = json.loads((OUT / "kapak.json").read_text(encoding="utf-8"))
        for name, number in numbers.items():
            marker = f"{name} ([DOLDUR: öğrenci no])"
            if marker not in text:
                raise SystemExit(f"Kapakta bulunamadı: {marker}")
            text = text.replace(marker, f"{name} ({number})")
    OUT.mkdir(parents=True, exist_ok=True)
    outer, inner, blocks = parse(text)
    used = sorted({b.number for b in blocks if b.kind == "figure"})
    for n in used:
        if n not in FIGURES or not FIGURES[n][0].is_file():
            missing = FIGURES[n][0] if n in FIGURES else "şekil tablosunda değil"
            raise SystemExit(f"Şekil {n} için görsel yok: {missing}")
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        FIGURES = {
            n: (raster(img, width, land, Path(tmp)), width, land)
            for n, (img, width, land) in FIGURES.items()
            if n in used
        }
        _, pages = build_pdf(outer, inner, blocks)
        build_docx(outer, inner, blocks, pages)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
