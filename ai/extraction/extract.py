"""CV metninden yetkinlik çıkarımı v1: taksonomi sözlüğü + kurallar (T-031). LLM gerektirmez (yedek yol).

    from extraction import extract_skills, to_present_skills
    skills = extract_skills(masked_text, "tr")   # list[ExtractedSkill]
    to_present_skills(skills)                    # contracts/analysis_result.schema.json: present_skills

Girdi maskelenmiş CV metnidir (pii.mask). Kurallar ai/eval/etiketleme-kilavuzu.md ile aynıdır:
- istek/hedef cümlesindeki yetkinlik alınmaz ("ileride Go öğrenmek istiyorum", "Şu an Next.js öğreniyorum");
- yokluk bildiren yan cümledeki yetkinlik alınmaz ("Docker kullanıyorum ama Kubernetes bilmiyorum" → Docker);
- ders listesi satırındaki yetkinlik alınmaz ("Dersler: Kriptografi, İşletim Sistemleri");
- kategori başlığı yetkinlik sayılmaz ("DevOps: Docker, Kubernetes" → Docker, Kubernetes);
- konuşulan dil (İngilizce, Türkçe…) sadece Diller bölümünde veya seviyesiyle yazılmışsa alınır
  ("İngilizce: B2" evet, "Türkçe metinlerde sınıflandırma" hayır).
Seviye, adın hemen yanındaki ipucundan okunur ("Python (ileri düzey)", "Java — orta", "ileri düzey SQL", "B2");
deneyim yılı aynı ipucundan veya aynı cümle parçasındaki "N yıl"dan ("4 yıl Python deneyimi").
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Any, Literal

from extraction.headings import heading_kind
from extraction.taxonomy import Lang, Matcher, Mention, default_matcher

Level = Literal["beginner", "intermediate", "advanced", "unknown"]
_LEVEL_RANK: dict[Level, int] = {"unknown": 0, "beginner": 1, "intermediate": 2, "advanced": 3}

HUMAN_LANGUAGES = frozenset({"english", "turkish", "german", "french", "spanish", "arabic", "russian", "japanese"})

# Seviye ipuçları (küçük harf). Sıra önemli: "upper intermediate" "intermediate"dan önce denenir.
_LEVEL_WORDS: list[tuple[str, Level]] = [
    (r"ana\s*dil(?:i|im)?|native|mother\s+tongue|anadil", "advanced"),
    (
        r"c1|c2|fluent|akıcı|proficient|uzman|expert|ileri(?:\s+(?:düzey|seviye))?|advanced|çok\s+iyi|very\s+good"
        r"|excellent|mükemmel|(?:full\s+professional|bilingual)\s+proficiency",
        "advanced",
    ),
    (
        r"upper[\s-]intermediate|b1|b2|orta(?:\s+(?:düzey|seviye))?|intermediate|iyi|good|working\s+knowledge"
        r"|(?:professional|limited)\s+working\s+proficiency",
        "intermediate",
    ),
    (
        r"a1|a2|temel(?:\s+(?:düzey|seviye))?|başlangıç|beginner|basic|elementary|familiar|aşina"
        r"|giriş(?:\s+düzey)?",
        "beginner",
    ),
]
_LEVEL_RE = [(re.compile(rf"(?<!\w)(?:{p})(?!\w)", re.IGNORECASE), lv) for p, lv in _LEVEL_WORDS]
_LEVEL_BEFORE = re.compile(
    r"(?<!\w)(?:(ileri|orta|temel|başlangıç|advanced|intermediate|basic|beginner)\s+(?:düzey(?:de)?|seviye(?:de)?|level)?"
    r"|((?:çok\s+)?iyi)\s+(?:düzeyde|seviyede|derecede))\s*$",
    re.IGNORECASE,
)
# Addan sonra cümleyle yazılmış seviye: "Python'da ileri düzeydeyim", "Docker konusunda temel bilgi sahibiyim".
_LEVEL_SENTENCE = re.compile(
    r"^(?:['’]?[dt][ae])?(?:\s+(?:konusunda|hakkında|ile\s+ilgili))?\s+(ileri|orta|temel|başlangıç|(?:çok\s+)?iyi)"
    r"\s+(?:düzey|seviye|derece|bilgi)",
    re.IGNORECASE,
)
# Satırdaki yetkinliklerin ortak seviyesi: "İleri düzey: Python, SQL", "Advanced: Go | Familiar with: Docker".
_LEVEL_LABEL = re.compile(
    r"(?:^|[;|.•])[ \t•*-]*(ileri|orta|temel|başlangıç|uzman|(?:çok\s+)?iyi|advanced|intermediate|beginner|basic|expert"
    r"|proficient|familiar)(?:\s+(?:düzey(?:de)?|seviye(?:de)?|derece(?:de)?|level|with|in))?[ \t]*:",
    re.IGNORECASE,
)
# İngilizce kalıp, aynı cümledeki listeye uygulanır: "Proficient in Python and SQL", "Familiar with Docker".
_LEVEL_PHRASES: list[tuple[str, Level]] = [
    (
        r"(?:proficient|expert|fluent)\s+(?:in|with|at)|(?:strong|deep|in-depth|excellent)\s+(?:knowledge|command)\s+of",
        "advanced",
    ),
    (r"(?:good|solid|working)\s+(?:knowledge|command|understanding)\s+of", "intermediate"),
    (r"familiar(?:ity)?\s+with|(?:basic|some)\s+(?:knowledge|understanding)\s+of|beginner\s+(?:in|at)", "beginner"),
]
_PHRASE_RE = [(re.compile(rf"(?<!\w)(?:{p})(?!\w)", re.IGNORECASE), lv) for p, lv in _LEVEL_PHRASES]
_NUMBER_WORDS = {
    "bir": 1, "iki": 2, "üç": 3, "dört": 4, "beş": 5, "altı": 6, "yedi": 7, "sekiz": 8, "dokuz": 9, "on": 10,
    "one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10,
}  # fmt: skip
# "1,5 yıl": tam kısım okunur (5 yıl değil).
_YEARS = re.compile(
    rf"(?<![\w.,])(\d{{1,2}}|{'|'.join(_NUMBER_WORDS)})(?:[.,]\d{{1,2}})?\s*\+?\s*"
    r"(?:yıl(?:lık|dır|dir|ı|dan)?|years?|yrs?)(?!\w)",
    re.IGNORECASE,
)
# Adın hemen ardından gelen ipucu: "(ileri düzey)", " — orta", ": B2"
_AFTER_HINT = re.compile(r"^[ \t]*(?:[(\[]([^)\]\n]{1,40})[)\]]|[:=—–-][ \t]*([^,;·|\n(]{1,30}))")
# Ayraç yerine boşluk, tablo çizgisi veya sekme: ipucu ancak alanın tamamı seviye ise sayılır ("Python ileri",
# "Python | İleri düzey"; "Python | İleri Excel" değil).
_LEVEL_CELL = re.compile(
    r"^[ \t]*[|\t ][ \t]*((?:ileri|orta|temel|başlangıç|uzman|advanced|intermediate|beginner|basic|expert)"
    r"(?:\s+(?:düzey|seviye|level)(?:de|si)?)?|[abc][12])[ \t]*(?=[,;·|\n\t)]|$)",
    re.IGNORECASE,
)
# Yabancı dilde seviye ayraçsız da sürebilir: "İngilizce B2 Almanca A1".
_CEFR_AFTER = re.compile(r"^[ \t]+([abc][12])(?!\w)", re.IGNORECASE)
# Görsel ölçek (etiketleme kılavuzu): 5 üzerinden 1–2 temel, 3 orta, 4–5 ileri. "4/5", "★★★★☆".
_SCALE = re.compile(r"^[ \t]*[(\[:|–-]?[ \t]*(?:([0-5])\s*/\s*5(?![\d/])|([★●⬤]{1,5})([☆○]{0,4})(?![★●⬤☆○]))")

# Yüzde ve 10 üzerinden ölçek, 5'lik ölçekle aynı oranlarda: %75+ ileri, %50–74 orta, altı temel.
_PERCENT = re.compile(r"^[ \t]*[(\[:|–-]?[ \t]*(?:%\s?(\d{1,3})|(\d{1,3})\s?%|(\d{1,2})\s*/\s*10)(?![\d/%.,]\d?)")

# İstek/hedef ("Go öğrenmek istiyorum") ve yokluk ("Kubernetes bilmiyorum") cümlesindeki yetkinlik CV sahibinde yoktur.
_GOAL = re.compile(
    r"öğren(?:mek|meyi)\s+(?:istiyorum|planlıyorum|hedefliyorum|düşünüyorum|isterim)|öğreniyorum|ileride|hedefim"
    r"|öğrenme\s+aşamasında|öğrenmekteyim|öğrenmeye\s+(?:yeni\s+)?(?:başladım|başlıyorum|devam|çalışıyorum)"
    r"|uzmanlaşmak\s+istiyorum"
    r"|(?:want(?:ing)?|plan(?:ning)?|would\s+like|eager|keen|excited|looking|hop(?:e|ing)|aim(?:ing)?|aspir(?:e|ing))"
    r"\s+to\s+(?:learn|master|(?:gain|get)\s+experience)"
    r"|(?:currently|still|actively)\s+(?:learning|studying)|interested\s+in\s+learning",
    re.IGNORECASE,
)
_LACKS = re.compile(
    r"bilmiyorum|(?:bilgim|deneyimim|tecrübem)\s+yok|hiç\s+kullanmadım"
    r"|(?<!\w)no\s+(?:(?:prior|previous|hands-on|professional|practical)\s+)?(?:experience|knowledge)\s+(?:with|in|of)"
    r"|never\s+used|(?:not|un)\s*familiar\s+with|(?:don['’]?t|do\s+not)\s+know|haven['’]?t\s+used",
    re.IGNORECASE,
)
# Sadece hemen önündeki yetkinliği olumsuzlayan ifade: "React kullandım, Redux kullanmadım", "Docker deneyimim yok".
_LACKS_AFTER = re.compile(
    r"^(?:['’]?[^\W\d_]{1,4})?\s+(?:(?:konusunda|hakkında|ile|ilgili)\s+)*(?:(?:hiç|henüz|daha\s+önce)\s+)*"
    r"(?:kullanmadım|çalışmadım|bilmem|bilmiyorum|aşina\s+değilim"
    r"|(?:bilgi|deneyim|tecrübe)(?:m|im|si|i)?\s+(?:yok(?:tur)?|bulunmuyor|bulunmamakta(?:dır)?)"
    r"|(?:bilgi|deneyim|tecrübe)(?:si|i)?\s+(?:edinmek|kazanmak)\s+(?:istiyorum|isterim|hedefliyorum))(?!\w)",
    re.IGNORECASE,
)
_LANGUAGE_EXAM = re.compile(
    r"(?<!\w)(?:IELTS|TOEFL|TOEIC|YDS|YÖKDİL|e-?YDS|PTE|DELF|DALF|TestDaF|Goethe|DELE)(?!\w)", re.IGNORECASE
)
# "Docker kullanıyorum ama Kubernetes bilmiyorum": olumsuzluk sadece kendi yan cümlesindedir.
_CONTRAST = re.compile(r",?\s+(?:ama|fakat|ancak|but|however)\s+", re.IGNORECASE)
_COURSES_LINE = re.compile(
    r"^[\s•\-*]*(?:aldığım\s+)?(?:dersler|ders\s+listesi|ilgili\s+dersler|courses|relevant\s+coursework|coursework)\b",
    re.IGNORECASE,
)
_LANGUAGE_LABEL = re.compile(r"(?<!\w)(?:dil(?:ler)?|yabancı\s+dil|languages?)\s*:", re.IGNORECASE)
_CLAUSE_END = re.compile(r"[;!?\n]|[.,](?!\d)|(?<!\d)[.,]|\s·\s")
_SENTENCE_END = re.compile(r"(?<=[.!?;])\s+|\n")


# İpuçları yetkinliğin bu kadar yakınında aranır. Sıradan satır çok daha kısadır; tek satıra binlerce yetkinlik yazılmış
# dosyada süre satır uzunluğunun karesiyle artmasın.
_WINDOW = 500


@dataclass
class ExtractedSkill:
    skill: str  # taksonomideki standart ad
    slug: str
    category: str
    level: Level = "unknown"
    years: int | None = None
    mentions: int = 0
    in_skills_section: bool = False
    confidence: float = field(default=0.0)


@dataclass(frozen=True)
class _Line:
    start: int
    end: int
    section: str  # "skills" | "languages" | "courses" | "other"


def extract_skills(text: str, lang: Lang = "tr", *, matcher: Matcher | None = None) -> list[ExtractedSkill]:
    """Metinde geçen yetkinlikler, ilk geçtiği sıraya göre."""
    matcher = matcher or default_matcher()
    lines = _lines(text)
    goal_spans = [(s, e) for s, e in _clauses(text) if _GOAL.search(text, s, e) or _LACKS.search(text, s, e)]
    result: dict[str, ExtractedSkill] = {}
    for mention in matcher.mentions(text, lang):
        line = next(ln for ln in lines if ln.start <= mention.start < ln.end)
        near = _Line(max(line.start, mention.start - _WINDOW), min(line.end, mention.end + _WINDOW), line.section)
        if not _counts(text, mention, near, goal_spans):
            continue
        s = mention.skill
        item = result.setdefault(s.slug, ExtractedSkill(s.canonical_name, s.slug, s.category))
        item.mentions += 1
        item.in_skills_section |= line.section in ("skills", "languages")
        level, years = _hints(text, mention, near)
        # Yetenekler bölümündeki ipucu öncelikli; yoksa ilk bulunan ipucu.
        if level != "unknown" and (item.level == "unknown" or line.section == "skills"):
            item.level = level
        if years is not None and (item.years is None or years > item.years):
            item.years = years
    for item in result.values():
        item.confidence = _confidence(item)
    return list(result.values())


def to_present_skills(skills: list[ExtractedSkill]) -> list[dict[str, Any]]:
    """contracts/analysis_result.schema.json → present_skills. Sözlükten gelen her yetkinlik taksonomidedir."""
    return [{"skill": s.skill, "level": s.level, "confidence": s.confidence, "verified": True} for s in skills]


# --- Kurallar -----------------------------------------------------------------------------------------------------


def _lines(text: str) -> list[_Line]:
    out: list[_Line] = []
    section = "other"
    pos = 0
    after_blank = True
    for raw in text.splitlines(keepends=True):
        kind = heading_kind(raw, in_courses=section == "courses" and not after_blank)
        if kind is not None:
            section = kind if kind in ("skills", "languages", "courses") else "other"
        line_section = "courses" if _COURSES_LINE.match(raw) else section
        out.append(_Line(pos, pos + len(raw), line_section))
        pos += len(raw)
        after_blank = not raw.strip()
    if not out or out[-1].end < len(text):
        out.append(_Line(pos, len(text) + 1, section))
    return out


def _sentences(text: str) -> list[tuple[int, int]]:
    spans, last = [], 0
    for m in _SENTENCE_END.finditer(text):
        spans.append((last, m.start()))
        last = m.end()
    spans.append((last, len(text)))
    return spans


def _clauses(text: str) -> list[tuple[int, int]]:
    """Cümleler; "ama", "but" gibi karşıtlık bağlacından da bölünür."""
    out = []
    for start, end in _sentences(text):
        last = start
        for m in _CONTRAST.finditer(text, start, end):
            out.append((last, m.start()))
            last = m.end()
        out.append((last, end))
    return out


def _counts(text: str, mention: Mention, line: _Line, goal_spans: list[tuple[int, int]]) -> bool:
    if line.section == "courses" and not _inside_parens(text, line.start, mention.start):
        return False
    if any(s <= mention.start < e for s, e in goal_spans):
        return False
    before = text[line.start : mention.start]
    after = text[mention.end : line.end]
    if _LACKS_AFTER.match(after):
        return False
    # Kategori başlığı: satır başında "DevOps: Docker, …" (ardından seviye, ölçek veya yıl gelmiyorsa).
    if (
        not before.strip(" \t•-*")
        and re.match(r"[ \t]*:[ \t]*\S", after)
        and _level_in(after[:20]) == _scale_or_cell(after) == "unknown"
        and not _YEARS.match(after.lstrip(" \t:"))
    ):
        return False
    if mention.skill.slug in HUMAN_LANGUAGES:
        return (
            line.section == "languages"
            or bool(_LANGUAGE_LABEL.search(before))
            or bool(_LANGUAGE_EXAM.search(text, line.start, line.end))
            or _hints(text, mention, line)[0] != "unknown"
        )
    return True


def _inside_parens(text: str, line_start: int, pos: int) -> bool:
    seg = text[line_start:pos]
    return seg.count("(") > seg.count(")")


def _level_in(s: str) -> Level:
    for rx, lv in _LEVEL_RE:
        if rx.search(s):
            return lv
    return "unknown"


def _hints(text: str, mention: Mention, line: _Line) -> tuple[Level, int | None]:
    after = text[mention.end : line.end]
    level: Level = "unknown"
    years: int | None = None
    m = _AFTER_HINT.match(after)
    if m:
        hint = m.group(1) or m.group(2) or ""
        level = _level_in(hint)
        y = _YEARS.search(hint)
        years = _year_count(y) if y else None
    if level == "unknown":
        level = _scale_or_cell(after)
    if level == "unknown" and mention.skill.slug in HUMAN_LANGUAGES and (c := _CEFR_AFTER.match(after)):
        level = _level_in(c.group(1))
    before = text[line.start : mention.start]
    if level == "unknown" and (b := _LEVEL_BEFORE.search(before)):
        level = _level_in(b.group(1) or b.group(2))
    if level == "unknown" and (a := _LEVEL_SENTENCE.match(after)):
        level = _level_in(a.group(1))
    if level == "unknown":
        level = _shared_level(before)
    if years is None:
        years = _clause_years(text, mention, line)
    return level, years


def _year_count(m: re.Match[str]) -> int:
    word = m.group(1).replace("İ", "i").lower()
    return _NUMBER_WORDS[word] if word in _NUMBER_WORDS else int(word)


def _shared_level(before: str) -> Level:
    """Satırda daha önce yazılmış ve bu yetkinliği de kapsayan seviye: etiket ("İleri düzey: …") veya kalıp
    ("Proficient in …"). Birden çoksa en yakındaki."""
    best: tuple[int, Level] = (-1, "unknown")
    for label in _LEVEL_LABEL.finditer(before):
        best = (label.end(), _level_in(label.group(1)))
    sentence = max(before.rfind(c) for c in ".;|") + 1
    for rx, lv in _PHRASE_RE:
        for m in rx.finditer(before, sentence):
            best = max(best, (m.end(), lv), key=lambda b: b[0])
    return best[1]


def _scale_or_cell(after: str) -> Level:
    cell = _LEVEL_CELL.match(after)
    if cell:
        return _level_in(cell.group(1))
    p = _PERCENT.match(after)
    if p:
        percent = int(p.group(1) or p.group(2) or int(p.group(3)) * 10)
        if not 0 < percent <= 100:
            return "unknown"
        return "advanced" if percent >= 75 else "intermediate" if percent >= 50 else "beginner"
    m = _SCALE.match(after)
    if not m or (m.group(2) and len(m.group(2)) + len(m.group(3)) != 5):
        return "unknown"
    score = int(m.group(1)) if m.group(1) else len(m.group(2))
    return "advanced" if score >= 4 else "intermediate" if score == 3 else "beginner" if score else "unknown"


def _clause_years(text: str, mention: Mention, line: _Line) -> int | None:
    """Aynı cümle parçasındaki "N yıl": önce addan önceki en yakın, yoksa sonraki."""
    left = line.start
    for m in _CLAUSE_END.finditer(text, line.start, mention.start):
        left = m.end()
    right_m = _CLAUSE_END.search(text, mention.end, line.end)
    right = right_m.start() if right_m else line.end
    before = list(_YEARS.finditer(text, left, mention.start))
    if before:
        return _year_count(before[-1])
    after = _YEARS.search(text, mention.end, right)
    return _year_count(after) if after else None


def _confidence(item: ExtractedSkill) -> float:
    """Sözlük eşleşmesi kesindir; güven yetkinliğin CV'de ne kadar desteklendiğini gösterir (0,6–0,95)."""
    score = 0.6
    if item.in_skills_section:
        score += 0.15
    if item.mentions >= 2:
        score += 0.1
    if item.level != "unknown" or item.years is not None:
        score += 0.1
    return round(min(score, 0.95), 2)
