"""Deneyim süresinden seviye (etiketleme kılavuzu, ai/eval/etiketleme-kilavuzu.md → Seviye).

Kılavuz: iş/staj deneyiminde ≥ 3 yıl kullanılmış → `advanced`, 1–3 yıl → `intermediate`, 1 yıldan kısa →
`beginner` (ör. 3 aylık yaz stajı). Bu hesabı LLM'e
bırakmıyoruz (T-055, v4 deneyi: 8B model yetkinliği doğru işe bağlayıp tarih aralığından süre hesaplayamadı).
Burada kod, deneyim bölümündeki her işin tarih aralığını okur ve o işin satırlarında geçen yetkinliklere süreyi
verir. Aynı yetkinlik birden çok işte geçiyorsa aralıkların birleşimi alınır (çakışan aylar bir kez sayılır).

    found = evidence(masked_text, matcher)        # {slug: Evidence(months, experience, project)}
    evidence_level(found.get("python"))           # "advanced" | "intermediate" | "beginner" | None

Tarihi okunamayan işte geçen yetkinliğe seviye verilmez; yazılı ifade her zaman kazanır, bu yüzden sonuç sadece
yazılı seviyesi olmayan yetkinliklere uygulanır (`extraction.llm.merge`).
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
    # Mevsim: başladığı ay
    "ilkbahar": 3, "bahar": 3, "yaz": 6, "sonbahar": 9, "güz": 9, "kış": 12,
    "spring": 3, "summer": 6, "fall": 9, "autumn": 9, "winter": 12,
}  # fmt: skip
_MONTH = "|".join(sorted(map(re.escape, _MONTHS), key=len, reverse=True))
_NOW = (
    r"halen|hâlâ|hala|günümüz|bugün|devam(?:\s+ediyor|\s+etmekte)?|sürüyor|şu\s+an|şimdi|present|current(?:ly)?|now|today"
    r"|ongoing|(?:to\s+)?date"
)
_SEASONS = frozenset({"ilkbahar", "bahar", "yaz", "sonbahar", "güz", "kış"}) | frozenset(
    {"spring", "summer", "fall", "autumn", "winter", "wınter", "sprıng"}
)
_YEAR = r"(?:19|20)\d{2}"


def _point(p: str) -> str:
    """Tarih: "01.03.2024", "03/2024", "2024-03", "Mart 2024", "Mart '24", "March, 2024", "2024",
    "15 Mart 2024", "March 15, 2024", "2024 Mart", "03-2024", "03/24". `p`: grup öneki."""
    return (
        rf"(?:\d{{1,2}}[./-](?P<{p}dm>\d{{1,2}})[./-](?P<{p}dy>{_YEAR})"
        rf"|(?P<{p}nm>\d{{1,2}})[./-](?P<{p}ny>{_YEAR})"
        rf"|(?P<{p}tm>0[1-9]|1[0-2])/(?P<{p}ty>1[3-9]|[2-4]\d)(?![\d/])"
        rf"|(?P<{p}iy>{_YEAR})[-/.](?P<{p}im>0[1-9]|1[0-2])(?:-\d{{2}})?(?!\d)"
        rf"|(?P<{p}fy>{_YEAR})\s+(?P<{p}fm>{_MONTH})(?!\w)"
        rf"|(?:\d{{1,2}}\.?\s+)?(?P<{p}m>{_MONTH})\.?,?\s*(?:\d{{1,2}},\s*)?(?:(?P<{p}my>{_YEAR})|['’‘](?P<{p}sy>\d{{2}}))(?!\d)"
        rf"|(?P<{p}y>{_YEAR})(?!\d))"
    )


_DASH = r"(?:[–—−‑‐‒-]{1,2}|[→➔~/]|to|until|till|through|ile|['’]?\s?(?:den|dan|ten|tan)(?:\s+itibaren)?(?=\s))"
# "Mart 2024 – halen", "2019 – 2024", "Jan 2017 – May 2021", "03/2022 – 05/2024", "Haziran – Eylül 2026"
_RANGE = re.compile(
    rf"(?<![\w/])(?:{_point('s')}|(?P<sonly>{_MONTH})\.?)\s*{_DASH}\s*(?:(?P<now>{_NOW})|{_point('e')})(?!\w)",
    re.IGNORECASE,
)
# Bitişi yazılmamış süren iş: "Ocak 2024'ten beri", "Since January 2024".
_SINCE = re.compile(
    rf"(?<![\w/])(?:since\s+{_point('a')}(?!\w)|{_point('b')}['’]?\s?(?:ten|tan|den|dan)\s+(?:beri|bu\s+yana|itibaren)(?!\w))",
    re.IGNORECASE,
)
# Kısa yıl biçimi: "2021-22". "2021-12" yukarıdaki yıl-ay biçimidir; "2021-22 sezonunda…" düz yazıdır.
_SHORT_YEARS = re.compile(r"(?:^|[|,;·(]\s*)(?P<y1>20\d{2})\s*[–—-]\s*(?P<y2>1[3-9]|[2-4]\d)\s*(?=$|[|,;·)])")
# Satır sonunda kalmış aralık ("Ocak 2023 –"): dar sütunda bitiş alt satıra düşer, altında tarih yoksa iş sürüyor.
_OPEN = re.compile(rf"(?<![\w/]){_point('o')}\s*[–—−‑‐‒-]$", re.IGNORECASE)
_END_LINE = re.compile(rf"^(?:(?:{_NOW})|{_point('x')})(?!\w)", re.IGNORECASE)
# Tek tarihli kısa iş: "Yaz Stajı | Haziran 2023 (2 ay)", "Summer 2024". Aralık olmadığı için eskiden bir önceki işin
# devamı sayılıyor, yetkinlikleri o işin süresini alıyordu. Tarih satırın başında veya sonunda, ayraçla ayrılmış olmalı.
_SINGLE = re.compile(
    rf"(?:^|[|,;·(–—-]\s*){_point('d')}(?:\s*\(?\s*(?P<count>\d{{1,2}})\s*(?:ay|months?|mos?)(?!\w))?\s*\)?\s*(?:$|[|,;·–—-])",
    re.IGNORECASE,
)
_SINGLE_MAX_REST = 70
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
        lines = [ln for ln in _split(text[begin:finish]) if ln[2]]
        wrapped = False  # satır, üstteki aralığın alt satıra düşmüş bitişi
        for i, (start, end, content) in enumerate(lines):
            if wrapped:
                wrapped = False
                continue
            # `_split` satır sonundaki "-" işaretini de siler; açık aralık ham satırda aranır.
            raw = text[begin + start : begin + end].strip()
            if _OPEN.search(raw):
                tail = _END_LINE.match(lines[i + 1][2]) if i + 1 < len(lines) else None
                wrapped = tail is not None
                content = f"{raw} {tail.group() if tail else 'halen'}"
            found = _find_range(content, today)
            if found is None and not _BULLET.match(text[begin + start : finish]):
                found = _single_date(content)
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
    """{slug: Evidence}. Sadece deneyim, proje ve eğitim bölümlerinde geçen yetkinlikler.

    Deneyim bölümündeki öğrenci kulübü, topluluk, CTF takımı veya hackathon kaydı iş değildir (kılavuz: süreye göre
    seviye sadece iş, staj veya gönüllü iş için): orada geçen yetkinlik proje gibi sayılır, süresi seviye vermez."""
    today = today or current_date()
    all_jobs = jobs(text, today)
    activities = [(j.start, j.end) for j in all_jobs if is_activity(_head(text, j))]

    def in_activity(at: int) -> bool:
        return any(a <= at < b for a, b in activities)

    out: dict[str, Evidence] = {}
    for kind, begin, finish in sections(text):
        if kind in ("experience", "project", "education"):
            for mention in matcher.mentions(text[begin:finish]):
                ev = out.setdefault(mention.skill.slug, Evidence())
                work = kind == "experience" and not in_activity(begin + mention.start)
                ev.experience |= work
                ev.project |= not work
    months: dict[str, set[int]] = {}
    for job in all_jobs:
        if (job.start, job.end) in activities:
            continue
        for mention in matcher.mentions(text[job.start : job.end]):
            months.setdefault(mention.skill.slug, set()).update(job.months)
    for slug, ms in months.items():
        out[slug].months = len(ms)
    return out


# İş değil, okul/topluluk etkinliği: "CTF Takımı Üyesi — … Siber Güvenlik Kulübü", "IEEE Student Branch", "Hackathon".
_ACTIVITY = re.compile(
    r"(?<!\w)(?:kulüb\w*|kulüp\w*|topluluğ\w*|topluluk\w*|club|society|student\s+(?:chapter|branch)|ctf|hackathon\w*"
    r"|game\s*jam)(?!\w)",
    re.IGNORECASE,
)


_VOLUNTEER = re.compile(r"(?<!\w)(?:gönüllü\w*|volunteer\w*)(?!\w)", re.IGNORECASE)


def is_activity(head: str) -> bool:
    """İş başlığı satırı (tarih satırı dahil) bir kulüp/topluluk/CTF/hackathon kaydı mı. Kulüpte gönüllü görev
    ("Gönüllü Web Sorumlusu — … Kulübü") iştir: kılavuz gönüllü işi iş sayar."""
    return bool(_ACTIVITY.search(head)) and not _VOLUNTEER.search(head)


def _head(text: str, job: Job) -> str:
    """İşin ilk iki satırı: başlık ve (ayrı satırdaysa) tarih satırı. Madde işaretli satırlar dahil değil."""
    lines = text[job.start : job.end].split("\n")
    return " ".join(ln for ln in lines[:2] if not _BULLET.match(ln))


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
    if months > 0:  # kılavuz: 1 yıldan kısa iş/staj (ör. 3 aylık yaz stajı) → beginner
        return "beginner"
    return None


def evidence_level(ev: Evidence | None) -> Level | None:
    """Kılavuzun süre/yer kuralı: ≥ 3 yıl iş → advanced, 1–3 yıl → intermediate, 1 yıldan kısa iş veya sadece
    proje/eğitimde → beginner. Deneyimde geçip tarihi okunamayan yetkinlik için karar verilmez (None)."""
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


_BULLET = re.compile(r"[ \t]*[•·*-]")


def _single_date(content: str) -> tuple[int, frozenset[int]] | None:
    """Tek tarihli iş: yazılan ay sayısı, yazılmamışsa mevsimde 3, ayda 1 ay. Sadece yıl ("2023") iş başlatmaz."""
    m = _SINGLE.search(content)
    if m is None or len(content) - (m.end() - m.start()) > _SINGLE_MAX_REST:
        return None
    point = _read(m, "d")
    if point is None or point[1] is None or not 1 <= point[1] <= 12:
        return None
    name = (m["dm"] or m["dfm"] or "").replace("İ", "i").replace("I", "ı").lower()
    count = int(m["count"]) if m["count"] else 3 if name in _SEASONS else 1
    first = point[0] * 12 + point[1]
    at = m.start() + len(m.group()) - len(m.group().lstrip(" |,;·(–—-"))
    return at, frozenset(range(first, first + count))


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
    if g[f"{p}ty"]:
        return 2000 + int(g[f"{p}ty"]), int(g[f"{p}tm"])
    if g[f"{p}fy"]:
        return int(g[f"{p}fy"]), _month(g[f"{p}fm"])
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
    m = _SHORT_YEARS.search(content)
    if m:
        months = _span((int(m["y1"]), None), (2000 + int(m["y2"]), None))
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
