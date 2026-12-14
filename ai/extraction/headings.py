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
    r"(?:yetenek(?:ler|lerim|leri)?|yetkinlik(?:ler|lerim|leri)?|beceri(?:ler|lerim|leri)?|skills?(?:\s+summary)?|expertise"
    r"|competenc(?:y|ies)|proficienc(?:y|ies)|teknolojiler|araçlar|tools|technologies|frameworks|libraries)"
)
_JOB_ADJ = r"(?:relevant|work|job|professional|industry|internship|research|teaching|practical)"
_SOCIAL = r"(?:ödüller|başarılar(?:ım)?|awards?|honou?rs?|achievements?|accomplishments?)"

_HEADINGS: list[tuple[Heading, str]] = [
    (
        "skills",
        rf"(?:{_SKILL_ADJ}\s+){{0,2}}{_SKILL_NOUN}(?:{_AND}{_SKILL_NOUN})*"
        r"|teknik|(?:(?:kullandığım|bildiğim)\s+)?(?:teknolojiler|araçlar|programlar)"
        r"|(?:teknik\s+)?bilgi\s+ve\s+beceri(?:ler|lerim|leri)?|bilgisayar\s+(?:bilgisi|bilgileri|programları)"
        r"|uzmanlık(?:\s+alanları(?:m)?)?|areas?\s+of\s+expertise"
        rf"|(?:programming\s+)?languages{_AND}(?:frameworks|tools|technologies|libraries)"
        r"|tech(?:nology|nical)?\s+stack|teknoloji\s+yığını",
    ),
    (
        "languages",
        r"(?:(?:bildiğim|konuştuğum)\s+)?(?:yabancı\s+)?diller"
        r"|(?:yabancı\s+)?dil(?:\s+(?:bilgisi|bilgileri|becerileri|yetkinliği|yetkinlikleri|seviyesi))?"
        r"|(?:foreign\s+|spoken\s+)?languages|(?:foreign\s+)?language\s+(?:skills|proficiency|knowledge)",
    ),
    (
        "courses",
        r"(?:(?:aldığım|ilgili|seçmeli|önemli|öne\s+çıkan)\s+)?dersler|lisans\s+dersleri|ders\s+listesi"
        r"|(?:(?:relevant|selected|key|related)\s+)?(?:courses|coursework)",
    ),
    (
        "experience",
        r"(?:iş\s+ve\s+staj\s+|iş\s+|profesyonel\s+|mesleki\s+|çalışma\s+|staj\s+|araştırma\s+|freelance\s+)?"
        r"(?:deneyim(?:i|im|ler|leri|lerim)?|tecrübe(?:si|m|ler|leri|lerim)?|staj(?:lar|ları|larım)?"
        rf"|(?:{_JOB_ADJ}(?:{_AND}{_JOB_ADJ})*\s+)*experiences?|employment(?:\s+history)?|internships?"
        r"|(?:work|career|job|professional)\s+history|(?:iş|mesleki|kariyer|çalışma)\s+geçmiş(?:i|im)|mesleki\s+geçmiş"
        r"|kariyer|(?:iş|çalışma)\s+hayatı|freelance(?:\s+(?:work|projects|projeler|çalışmalar|işler))?)"
        r"(?:\s+ve\s+\w+)?",
    ),
    (
        "project",
        r"(?:(?:kişisel|okul|akademik|seçili|yaptığım|geliştirdiğim|yazılım|personal|selected|academic|side|school"
        r"|university|key|notable|software)\s+)?"
        r"(?:projeler(?:im)?|projects?)(?:\s+(?:ve|and)\s+\w+)?"
        r"|(?:github|okul|üniversite|lisans)\s+projeleri(?:m)?|proje\s+deneyim(?:i|im|leri|lerim)|projects?\s+experience"
        r"|bitirme\s+(?:projesi|projem|tezi)|(?:graduation|capstone)\s+project|(?:sosyal|kültürel)\s+etkinlikler"
        r"|gönüllü\s+\w+|gönüllülük|volunteer\w*(?:\s+\w+)?|activities|etkinlikler|hackathon(?:lar|s)?"
        r"|açık\s+kaynak(?:\s+katkı(?:lar|ları|larım))?|open[\s-]source(?:\s+(?:contributions?|projects?))?",
    ),
    (
        "education",
        rf"eğitim(?:ler|im)?(?:\s+(?:bilgileri|bilgilerim|durumu|geçmişi))?(?:{_AND}\w+)?"
        r"|öğrenim(?:\s+(?:bilgileri|durumu|geçmişi))?|akademik\s+(?:geçmiş|eğitim|bilgiler)"
        rf"|(?:academic\s+)?education(?:{_AND}\w+)?|educational\s+background|academic\s+background"
        rf"|trainings?(?:{_AND}\w+)?|(?:kurs|seminer)(?:lar|ler)?(?:{_AND}\w+)|kurslar|seminerler"
        rf"|sertifika(?:lar|larım)(?:{_AND}\w+)?|(?:licen[sc]es?{_AND})?(?:certifications?|certificates?)(?:{_AND}\w+)?",
    ),
    (
        "other",
        r"referanslar|references|sınavlar|sınav\s+sonuçları|exams|test\s+scores|hakkımda|(?:kişisel\s+)?profil|(?:kariyer\s+)?özet(?:i)?|(?:professional\s+)?summary"
        rf"|(?:professional\s+)?profile|about(?:\s+me)?|{_SOCIAL}(?:{_AND}{_SOCIAL})*|yayınlar(?:ım)?|publications?"
        r"|hobiler(?:im)?|hobbies|interests|ilgi\s+alanları(?:m)?|other|diğer|yönetim|iletişim(?:\s+bilgileri)?"
        r"|contact(?:\s+information)?|alanlar|(?:career\s+)?objective|kariyer\s+hedefi(?:m)?"
        r"|(?:ek|kişisel)\s+bilgiler|(?:additional|personal)\s+(?:information|details)|leadership",
    ),
]
_COMPILED = [(kind, re.compile(rf"^(?:{rx})$", re.IGNORECASE)) for kind, rx in _HEADINGS]
# Üniversitede ders adı da olan başlıklar: ders listesinin içinde ancak boş satırdan sonra başlık sayılır.
_ALSO_A_COURSE = re.compile(
    r"^(?:programming\s+languages|programlama\s+dilleri|bitirme\s+(?:projesi|tezi)|seminerler"
    r"|(?:graduation|capstone)\s+project)$",
    re.IGNORECASE,
)
_PROGRAMMING_LANGUAGES = re.compile(r"^(?:programming\s+languages|programlama\s+dilleri)$", re.IGNORECASE)
# Başlığın süsü: numara ("1. Deneyim", "II. Eğitim"), simge, çizgi ve parantez ("● DENEYİM", "— DENEYİM —").
# "-" ve "•" bilerek yok: liste maddesinin işaretidir.
_NUMBER = re.compile(r"^(?:\d{1,2}|[IVX]{1,4})[.)]\s+")
_ORNAMENT = " \t#*_:|[]<>{}●■□◆◇▪▫►▶➤➢★☆✦✔❖│┃─━═—–=~"


def heading_kind(line: str, *, in_courses: bool = False) -> Heading | None:
    """Satır bir bölüm başlığıysa türü, değilse None. `in_courses`: satır ders listesinin ortasında."""
    name = _NUMBER.sub("", line.strip().strip(_ORNAMENT)).strip(_ORNAMENT)
    if not name or len(name) > MAX_HEADING:
        return None
    if in_courses and _ALSO_A_COURSE.match(name):
        return None
    if _PROGRAMMING_LANGUAGES.match(name):
        return "skills"
    return next((kind for kind, rx in _COMPILED if rx.match(name)), None)
