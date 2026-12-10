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
_NOW = r"halen|günümüz|devam\s+ediyor|şu\s+an|present|current(?:ly)?|now|today"
# "Mart 2024 – halen", "2019 – 2024", "Jan 2017 – May 2021", "03/2022 – 05/2024", "Haziran – Eylül 2026"
_RANGE = re.compile(
    r"(?<![\w/])(?:"
    rf"(?:(?P<sm>{_MONTH})\.?\s+)?(?P<sy>(?:19|20)\d{{2}})"
    r"|(?P<snum>\d{1,2})[./](?P<snumy>(?:19|20)\d{2})"
    rf"|(?P<sonly>{_MONTH})"
    r")\s*(?:–|—|-|to)\s*(?:"
    rf"(?P<now>{_NOW})"
    rf"|(?:(?P<em>{_MONTH})\.?\s+)?(?P<ey>(?:19|20)\d{{2}})"
    r"|(?P<enum>\d{1,2})[./](?P<enumy>(?:19|20)\d{2})"
    r")(?!\w)",
    re.IGNORECASE,
)

# Bölüm başlıkları (kısa, tarihsiz satır). Deneyim: iş ve staj. Proje ve eğitim: kılavuzda "sadece okul/kişisel
# projede geçiyor" → beginner. Diğer: yetenek listesi, diller, özet… (seviye ipucu vermez).
_HEADERS: list[tuple[str, re.Pattern[str]]] = [
    (
        "experience",
        re.compile(
            r"^(?:iş\s+ve\s+staj\s+|iş\s+|profesyonel\s+|mesleki\s+|çalışma\s+|staj\s+)?"
            r"(?:deneyim(?:i|im|ler|leri|lerim)?|tecrübe(?:si|m|ler|leri|lerim)?|staj(?:lar|ları|larım)?"
            r"|(?:work\s+|professional\s+)?experience|employment(?:\s+history)?|internships?)(?:\s+ve\s+\w+)?$",
            re.IGNORECASE,
        ),
    ),
    (
        "project",
        re.compile(
            r"^(?:(?:kişisel\s+|okul\s+|personal\s+|selected\s+|academic\s+)?(?:projeler|projects?)(?:\s+(?:ve|and)\s+\w+)?"
            r"|gönüllü\s+\w+|volunteer\w*(?:\s+\w+)?|activities|etkinlikler|hackathon(?:lar|s)?)$",
            re.IGNORECASE,
        ),
    ),
    (
        "education",
        re.compile(
            r"^(?:eğitim(?:ler)?|education|training|kurslar|courses|dersler|relevant\s+coursework|sertifikalar"
            r"|certifications?|sertifikalar\s+ve\s+\w+)$",
            re.IGNORECASE,
        ),
    ),
    (
        "other",
        re.compile(
            r"^(?:teknik\s+)?(?:yetenekler|yetkinlikler|beceriler|teknik|teknolojiler|araçlar|skills|technical\s+skills"
            r"|tools|technologies|diller|yabancı\s+diller|languages|referanslar|references|hakkımda|profil|özet"
            r"|summary|profile|about(?:\s+me)?|ödüller|awards|yayınlar|publications|hobiler|interests|ilgi\s+alanları"
            r"|other|diğer|yönetim|iletişim|contact)$",
            re.IGNORECASE,
        ),
    ),
]
_MAX_HEADER = 40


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
    for start, _end, content in _split(text):
        if not content or len(content) > _MAX_HEADER or _RANGE.search(content):
            continue
        name = content.rstrip(":").strip()
        found = next((k for k, rx in _HEADERS if rx.match(name)), None)
        if found is not None:
            out.append((kind, begin, start))
            kind, begin = found, start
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
            m = _RANGE.search(content)
            months = _months(m, today) if m else None
            if m and months:
                head = prev if prev is not None and not content[: m.start()].strip(" ·|,–-") else start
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


def _month(name: str | None) -> int | None:
    return _MONTHS.get(name.lower().rstrip(".")) if name else None


def _months(m: re.Match[str], today: date) -> frozenset[int] | None:
    """Aralıktaki aylar (iki uç dahil). Sadece yıl yazılmışsa yıl başından yıl başına sayılır: "2019 – 2024" 5 yıl."""
    g = m.groupdict()
    em: int | None
    sm: int | None
    if g["now"]:
        ey, em = today.year, today.month
    elif g["ey"]:
        ey, em = int(g["ey"]), _month(g["em"])
    else:
        ey, em = int(g["enumy"]), int(g["enum"])
    if g["sy"]:
        sy, sm = int(g["sy"]), _month(g["sm"])
    elif g["snumy"]:
        sy, sm = int(g["snumy"]), int(g["snum"])
    else:  # "Haziran – Eylül 2026": başlangıç yılı bitişle aynı
        sy, sm = ey, _month(g["sonly"])
    if not all(1 <= x <= 12 for x in (sm, em) if x is not None):
        return None
    first = sy * 12 + (sm or 1)
    # "2019 – 2024": yıl farkı kadar (bitiş yılının başına); "Mart 2021 – 2023" de öyle
    last = ey * 12 + em if em is not None else ey * 12
    if last < first or last - first > 50 * 12:
        return None
    return frozenset(range(first, last + 1))
