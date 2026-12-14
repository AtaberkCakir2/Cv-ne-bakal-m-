"""Deneyim süresinden seviye (etiketleme kılavuzu, ai/eval/etiketleme-kilavuzu.md → Seviye).

Kılavuz: iş/staj deneyiminde ≥ 3 yıl kullanılmış → `advanced`, 1–3 yıl → `intermediate`. Bu hesabı LLM'e
bırakmıyoruz (T-055, v4 deneyi: 8B model yetkinliği doğru işe bağlayıp tarih aralığından süre hesaplayamadı).
Burada kod, deneyim bölümündeki her işin tarih aralığını okur ve o işin satırlarında geçen yetkinliklere süreyi
verir. Aynı yetkinlik birden çok işte geçiyorsa aralıkların birleşimi alınır (çakışan aylar bir kez sayılır).

    found = evidence(masked_text, matcher)        # {slug: Evidence(months, experience, project)}
    evidence_level(found.get("python"))           # "advanced" | "intermediate" | "beginner" | None

1 yıldan kısa deneyim için seviye verilmez (kılavuz bir şey söylemiyor); yazılı ifade her zaman kazanır, bu
yüzden sonuç sadece yazılı seviyesi olmayan yetkinliklere uygulanır (`extraction.llm.merge`).
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import date

from extraction.extract import Level
from extraction.headings import heading_kind
from extraction.taxonomy import Matcher

ADVANCED_MONTHS = 36
INTERMEDIATE_MONTHS = 12

_MONTHS = {
    # Türkçe
    "ocak": 1, "şubat": 2, "mart": 3, "nisan": 4, "mayıs": 5, "haziran": 6,
    "temmuz": 7, "ağustos": 8, "eylül": 9, "ekim": 10, "kasım": 11, "aralık": 12,
    "oca": 1, "şub": 2, "mar": 3, "nis": 4, "may": 5, "haz": 6, "tem": 7, "ağu": 8, "eyl": 9, "eki": 10, "kas": 11,
    "ara": 12,
    # İngilizce
    "january": 1, "february": 2, "march": 3, "april": 4, "june": 6, "july": 7, "august": 8, "september": 9,
    "october": 10, "november": 11, "december": 12,
    "jan": 1, "feb": 2, "apr": 4, "jun": 6, "jul": 7, "aug": 8, "sep": 9, "sept": 9, "oct": 10, "nov": 11,
    "dec": 12,
}  # fmt: skip
_MONTH = "|".join(sorted(map(re.escape, _MONTHS), key=len, reverse=True))
_NOW = (
    r"halen|hâlâ|hala|günümüz|bugün|devam(?:\s+ediyor|\s+etmekte)?|sürüyor|şu\s+an|şimdi|present|current(?:ly)?|now|today"
    r"|ongoing|(?:to\s+)?date"
)
_YEAR = r"(?:19|20)\d{2}"


def _point(p: str) -> str:
    """Tarih: "01.03.2024", "03/2024", "2024-03", "Mart 2024", "Mart '24", "March, 2024", "2024". `p`: grup öneki."""
    return (
        rf"(?:\d{{1,2}}[./-](?P<{p}dm>\d{{1,2}})[./-](?P<{p}dy>{_YEAR})"
        rf"|(?P<{p}nm>\d{{1,2}})[./](?P<{p}ny>{_YEAR})"
        rf"|(?P<{p}iy>{_YEAR})[-/.](?P<{p}im>0[1-9]|1[0-2])(?:-\d{{2}})?(?!\d)"
        rf"|(?P<{p}m>{_MONTH})\.?,?\s*(?:(?P<{p}my>{_YEAR})|['’‘](?P<{p}sy>\d{{2}}))(?!\d)"
        rf"|(?P<{p}y>{_YEAR})(?!\d))"
    )


_DASH = r"(?:[–—−‑‐‒-]{1,2}|to|until|till)"
# "Mart 2024 – halen", "2019 – 2024", "Jan 2017 – May 2021", "03/2022 – 05/2024", "Haziran – Eylül 2026"
_RANGE = re.compile(
    rf"(?<![\w/])(?:{_point('s')}|(?P<sonly>{_MONTH})\.?)\s*{_DASH}\s*(?:(?P<now>{_NOW})|{_point('e')})(?!\w)",
    re.IGNORECASE,
)
# Bitişi yazılmamış süren iş: "Ocak 2024'ten beri", "Since January 2024".
_SINCE = re.compile(
    rf"(?<![\w/])(?:since\s+{_point('a')}(?!\w)|{_point('b')}['’]?\s?(?:ten|tan|den|dan)\s+(?:beri|bu\s+yana)(?!\w))",
    re.IGNORECASE,
)
# "Since 2020 we use Python…" gibi düz yazı yeni iş başlatmasın: tarih dışında satırda en fazla bu kadar metin olabilir.
_SINCE_MAX_REST = 50

# Bölüm türleri. Deneyim: iş ve staj. Proje ve eğitim (dersler dahil): kılavuzda "sadece okul/kişisel projede geçiyor"
# → beginner. Diğer: yetenek listesi, diller, özet… (seviye ipucu vermez).
_SECTION_KIND = {"experience": "experience", "project": "project", "education": "education", "courses": "education"}


@dataclass(frozen=True)
class Job:
    start: int  # metindeki ilk karakter (iş başlığı satırı)
    end: int
    months: frozenset[int]  # çalışılan aylar, yıl*12 + ay


@dataclass
class Evidence:
    """Bir yetkinliğin CV'de nerede geçtiği."""

    months: int = 0  # tarihli işlerde kullanıldığı ay sayısı (birleşim)
    experience: bool = False  # deneyim bölümünde geçiyor (tarihi okunamasa da)
    project: bool = False  # proje veya eğitim bölümünde geçiyor


def sections(text: str) -> list[tuple[str, int, int]]:
    """(tür, başlangıç, bitiş): başlıkla başlayan bölümler. İlk başlıktan önceki kısım "other"."""
    out: list[tuple[str, int, int]] = []
    kind, begin = "other", 0
    after_blank = True
    in_courses = False
    for start, _end, content in _split(text):
        found = heading_kind(content, in_courses=in_courses and not after_blank)
        after_blank = not content
        if found is not None:
            out.append((kind, begin, start))
            kind, begin = _SECTION_KIND.get(found, "other"), start
            in_courses = found == "courses"
    out.append((kind, begin, len(text)))
    return [s for s in out if s[2] > s[1]]


def jobs(text: str, today: date) -> list[Job]:
    """Deneyim bölümlerindeki işler. Her iş tarih aralığı satırıyla başlar (tarihten önce metin yoksa bir üstteki
    başlık satırı dahil) ve bir sonraki işe ya da bölüm sonuna kadar sürer."""
    out: list[Job] = []
    for kind, begin, finish in sections(text):
        if kind != "experience":
            continue
        current: tuple[int, frozenset[int]] | None = None  # (başlangıç, aylar)
        prev: int | None = None  # bir önceki boş olmayan satır (iş başlığı adayı); ilk satır bölüm başlığı
        for start, _end, content in _split(text[begin:finish]):
            if not content:
                continue
            found = _find_range(content, today)
            if found:
                at, months = found
                head = prev if prev is not None and not content[:at].strip(" ·|,–-") else start
                if current is not None:
                    out.append(Job(begin + current[0], begin + head, current[1]))
                current = (head, months)
            prev = start if start > 0 else None
        if current is not None:
            out.append(Job(begin + current[0], finish, current[1]))
    return out


def evidence(text: str, matcher: Matcher, today: date | None = None) -> dict[str, Evidence]:
    """{slug: Evidence}. Sadece deneyim, proje ve eğitim bölümlerinde geçen yetkinlikler."""
    today = today or current_date()
    out: dict[str, Evidence] = {}
    for kind, begin, finish in sections(text):
        if kind in ("experience", "project", "education"):
            for mention in matcher.mentions(text[begin:finish]):
                ev = out.setdefault(mention.skill.slug, Evidence())
                ev.experience |= kind == "experience"
                ev.project |= kind != "experience"
    months: dict[str, set[int]] = {}
    for job in jobs(text, today):
        for mention in matcher.mentions(text[job.start : job.end]):
            months.setdefault(mention.skill.slug, set()).update(job.months)
    for slug, ms in months.items():
        out[slug].months = len(ms)
    return out


def skill_months(text: str, matcher: Matcher, today: date | None = None) -> dict[str, int]:
    """{slug: ay}: yetkinliğin geçtiği tarihli işlerin ay birleşimi."""
    return {slug: ev.months for slug, ev in evidence(text, matcher, today).items() if ev.months}


def level_from_months(months: int | None) -> Level | None:
    if months is None:
        return None
    if months >= ADVANCED_MONTHS:
        return "advanced"
    if months >= INTERMEDIATE_MONTHS:
        return "intermediate"
    return None


def evidence_level(ev: Evidence | None) -> Level | None:
    """Kılavuzun süre/yer kuralı: ≥ 3 yıl iş → advanced, 1–3 yıl → intermediate, sadece proje/eğitimde → beginner.
    Deneyimde geçip süresi 1 yıldan kısa (veya okunamayan) yetkinlik için karar verilmez (None)."""
    if ev is None:
        return None
    by_months = level_from_months(ev.months)
    if by_months is not None:
        return by_months
    if ev.project and not ev.experience:
        return "beginner"
    return None


def current_date() -> date:
    """Bugün: "halen" süren işlerin bitişi. Golden testleri bunu sabitler (sonuç ay değiştikçe değişmesin)."""
    return date.today()


# --- Yardımcılar --------------------------------------------------------------------------------------------------


def _split(text: str) -> list[tuple[int, int, str]]:
    out, pos = [], 0
    for raw in text.splitlines(keepends=True):
        out.append((pos, pos + len(raw), raw.strip().strip("#*_•- ").strip()))
        pos += len(raw)
    return out


def _month(name: str) -> int | None:
    """ "HAZİRAN", "ARALIK" Türkçe, "APRIL" İngilizce küçültülür ("İ".lower() iki karakterdir, "I" → "ı")."""
    dotted = name.replace("İ", "i")
    return _MONTHS.get(dotted.replace("I", "ı").lower()) or _MONTHS.get(dotted.lower())


def _read(m: re.Match[str], p: str) -> tuple[int, int | None] | None:
    """`_point(p)` gruplarından (yıl, ay); sadece yıl yazılmışsa ay None."""
    g = m.groupdict()
    for year, month in ((f"{p}dy", f"{p}dm"), (f"{p}ny", f"{p}nm"), (f"{p}iy", f"{p}im")):
        if g[year]:
            return int(g[year]), int(g[month])
    if g[f"{p}my"]:
        return int(g[f"{p}my"]), _month(g[f"{p}m"])
    if g[f"{p}sy"]:
        short = int(g[f"{p}sy"])
        return (2000 if short < 70 else 1900) + short, _month(g[f"{p}m"])
    return (int(g[f"{p}y"]), None) if g[f"{p}y"] else None


def _find_range(content: str, today: date) -> tuple[int, frozenset[int]] | None:
    """Satırdaki ilk tarih aralığı: (satırdaki yeri, aylar)."""
    m = _RANGE.search(content)
    if m:
        months = _months(m, today)
        return (m.start(), months) if months else None
    m = _SINCE.search(content)
    if m and len(content) - (m.end() - m.start()) <= _SINCE_MAX_REST:
        start = _read(m, "a") or _read(m, "b")
        months = _span(start, (today.year, today.month)) if start else None
        return (m.start(), months) if months else None
    return None


def _months(m: re.Match[str], today: date) -> frozenset[int] | None:
    end = (today.year, today.month) if m["now"] else _read(m, "e")
    if end is None:
        return None
    # "Haziran – Eylül 2026": başlangıç yılı bitişle aynı
    start = (end[0], _month(m["sonly"])) if m["sonly"] else _read(m, "s")
    return _span(start, end) if start else None


def _span(start: tuple[int, int | None], end: tuple[int, int | None]) -> frozenset[int] | None:
    """Aralıktaki aylar (iki uç dahil). Sadece yıl yazılmışsa yıl başından yıl başına sayılır: "2019 – 2024" 5 yıl."""
    (sy, sm), (ey, em) = start, end
    if not all(1 <= x <= 12 for x in (sm, em) if x is not None):
        return None
    first = sy * 12 + (sm or 1)
    # "2019 – 2024": yıl farkı kadar (bitiş yılının başına); "Mart 2021 – 2023" de öyle
    last = ey * 12 + em if em is not None else ey * 12
    if last < first or last - first > 50 * 12:
        return None
    return frozenset(range(first, last + 1))
