"""CV bölüm başlıkları: çıkarım kuralları (`extract`) ve süre hesabı (`experience`) aynı listeyi kullanır.

    heading_kind("KİŞİSEL PROJELER")                        # "project"
    heading_kind("Programlama Dilleri", in_courses=True)    # None: ders listesinde bir ders adı olabilir

Eksik başlığın bedeli yüksektir: tanınmayan başlık önceki bölümü sürdürür. "Dersler" bölümünden sonra tanınmayan
"Work Experience" gelince o bölümdeki bütün yetkinlikler ders adı sayılıp atılıyordu.
"""

from __future__ import annotations

import re
from typing import Literal

Heading = Literal["skills", "languages", "courses", "experience", "project", "education", "other"]
MAX_HEADING = 40

_AND = r"(?:\s*(?:&|,|/)\s*|\s+(?:ve|and)\s+)"
_SKILL_ADJ = (
    r"(?:teknik|temel|yazılım|bilgisayar|mesleki|programlama|kişisel|sosyal|dijital|technical|core|key|hard|soft"
    r"|computer|software|programming|professional|it|additional|other|diğer)"
)
_SKILL_NOUN = (
    r"(?:yetenek(?:ler|lerim|leri)|yetkinlik(?:ler|lerim|leri)|beceri(?:ler|lerim|leri)|skills?|expertise"
    r"|competenc(?:y|ies)|proficienc(?:y|ies)|teknolojiler|araçlar|tools|technologies|frameworks|libraries)"
)
_SOCIAL = r"(?:ödüller|başarılar(?:ım)?|awards?|honou?rs?|achievements?|accomplishments?)"

_HEADINGS: list[tuple[Heading, str]] = [
    (
        "skills",
        rf"(?:{_SKILL_ADJ}\s+){{0,2}}{_SKILL_NOUN}(?:{_AND}{_SKILL_NOUN})*"
        r"|teknik|(?:kullandığım|bildiğim)\s+(?:teknolojiler|araçlar|programlar)"
        r"|tech(?:nology|nical)?\s+stack|teknoloji\s+yığını",
    ),
    ("languages", r"(?:yabancı\s+)?diller|(?:yabancı\s+)?dil(?:\s+bilgisi)?|(?:foreign\s+|spoken\s+)?languages"),
    ("courses", r"(?:aldığım\s+|ilgili\s+)?dersler|ders\s+listesi|(?:relevant\s+)?(?:courses|coursework)"),
    (
        "experience",
        r"(?:iş\s+ve\s+staj\s+|iş\s+|profesyonel\s+|mesleki\s+|çalışma\s+|staj\s+)?"
        r"(?:deneyim(?:i|im|ler|leri|lerim)?|tecrübe(?:si|m|ler|leri|lerim)?|staj(?:lar|ları|larım)?"
        r"|(?:relevant\s+|work\s+|professional\s+|industry\s+)*experience|employment(?:\s+history)?|internships?"
        r"|(?:work|career)\s+history)(?:\s+ve\s+\w+)?",
    ),
    (
        "project",
        r"(?:(?:kişisel|okul|akademik|seçili|personal|selected|academic|side|school|university|key)\s+)?"
        r"(?:projeler(?:im)?|projects?)(?:\s+(?:ve|and)\s+\w+)?"
        r"|gönüllü\s+\w+|gönüllülük|volunteer\w*(?:\s+\w+)?|activities|etkinlikler|hackathon(?:lar|s)?"
        r"|açık\s+kaynak(?:\s+katkı(?:lar|ları|larım))?|open[\s-]source(?:\s+(?:contributions?|projects?))?",
    ),
    (
        "education",
        r"eğitim(?:ler|im)?(?:\s+bilgileri)?|(?:academic\s+)?education|training|kurslar"
        r"|sertifikalar(?:ım)?(?:\s+ve\s+\w+)?|certifications?|certificates?",
    ),
    (
        "other",
        r"referanslar|references|hakkımda|(?:kişisel\s+)?profil|(?:kariyer\s+)?özet(?:i)?|(?:professional\s+)?summary"
        rf"|(?:professional\s+)?profile|about(?:\s+me)?|{_SOCIAL}(?:{_AND}{_SOCIAL})*|yayınlar(?:ım)?|publications?"
        r"|hobiler(?:im)?|hobbies|interests|ilgi\s+alanları(?:m)?|other|diğer|yönetim|iletişim(?:\s+bilgileri)?"
        r"|contact(?:\s+information)?|alanlar|(?:career\s+)?objective|kariyer\s+hedefi(?:m)?"
        r"|(?:ek|kişisel)\s+bilgiler|(?:additional|personal)\s+(?:information|details)|leadership",
    ),
]
_COMPILED = [(kind, re.compile(rf"^(?:{rx})$", re.IGNORECASE)) for kind, rx in _HEADINGS]
# Üniversitede ders adı da olan başlıklar: ders listesinin içinde ancak boş satırdan sonra başlık sayılır.
_ALSO_A_COURSE = re.compile(r"^(?:programming\s+languages|programlama\s+dilleri)$", re.IGNORECASE)


def heading_kind(line: str, *, in_courses: bool = False) -> Heading | None:
    """Satır bir bölüm başlığıysa türü, değilse None. `in_courses`: satır ders listesinin ortasında."""
    name = line.strip().strip("#*_ ").rstrip(":").strip()
    if not name or len(name) > MAX_HEADING:
        return None
    if _ALSO_A_COURSE.match(name):
        return None if in_courses else "skills"
    return next((kind for kind, rx in _COMPILED if rx.match(name)), None)
