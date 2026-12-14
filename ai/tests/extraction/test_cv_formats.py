"""CV'lerde görülen yazım çeşitleri: tarih aralığı, bölüm başlığı, istek/yokluk cümlesi, seviye, görünmez karakter."""

from __future__ import annotations

from datetime import date

import pytest

from extraction import extract_skills
from extraction.experience import jobs, skill_months
from extraction.headings import heading_kind
from extraction.taxonomy import Lang, default_matcher
from parsing.layout import normalize

TODAY = date(2026, 12, 13)


def _names(text: str, lang: Lang = "tr") -> list[str]:
    return [s.skill for s in extract_skills(text, lang)]


@pytest.mark.parametrize(
    ("period", "months"),
    [
        ("MAYIS 2024 – HAZİRAN 2025", 14),
        ("ARALIK 2023 – KASIM 2024", 12),
        ("APRIL 2024 – JULY 2024", 4),
        ("Ocak 2024 - Hâlâ", 36),
        ("Ocak 2024 - Bugün", 36),
        ("Jan 2024 - Ongoing", 36),
        ("Jan 2024 - to date", 36),
        ("Ocak 2024'ten beri", 36),
        ("Since January 2024", 36),
        ("2024-01 – 2024-12", 12),
        ("2024/01 - 2024/12", 12),
        ("01.01.2024 - 31.12.2024", 12),
        ("Jan '24 – Dec '24", 12),
        ("January, 2024 – December, 2024", 12),
        ("Jan 2024 until Dec 2024", 12),
        ("Jan 2024 − Dec 2024", 12),  # U+2212 eksi işareti
        ("Ocak2024-Aralık2024", 12),
        ("2021 – 2024", 36),
        ("Haziran – Eylül 2026", 4),
    ],
)
def test_date_range_is_read(period: str, months: int) -> None:
    text = f"DENEYİM\nGeliştirici, Acme\n{period}\nPython ile servis yazdım.\n"
    assert skill_months(text, default_matcher(), TODAY) == {"python": months}


@pytest.mark.parametrize(
    "line",
    [
        "Since 2020 we have been using Python in production for all of our internal data services.",
        "2021/22 sezonunda 3 kişilik ekiple çalıştım",
        "Tel: 2024-99",
    ],
)
def test_prose_does_not_start_a_job(line: str) -> None:
    text = f"Deneyim\nGeliştirici, Acme\n2022 – 2024\n{line}\n"
    assert len(jobs(text, TODAY)) == 1


@pytest.mark.parametrize("courses", ["Dersler", "Relevant Coursework"])
@pytest.mark.parametrize(
    "heading",
    [
        "Work Experience",
        "PROFESSIONAL EXPERIENCE",
        "KİŞİSEL PROJELER",
        "Academic Projects",
        "Programlama Dilleri",
        "Programming Languages",
        "Key Skills",
        "Tech Stack",
        "Tools & Technologies",
        "Bilgisayar Becerileri",
        "Achievements",
        "Ek Bilgiler",
    ],
)
def test_heading_after_courses_ends_the_course_list(courses: str, heading: str) -> None:
    """Tanınmayan başlık ders listesini sürdürüyor, altındaki yetkinlikler ders adı sanılıp atılıyordu."""
    assert _names(f"{courses}\nAlgoritmalar\nKriptografi\n\n{heading}\nPython, Docker\n") == ["Python", "Docker"]


def test_course_named_like_a_heading_stays_a_course() -> None:
    assert _names("Courses\nAlgorithms\nProgramming Languages\nComputer Vision\n", "en") == []


@pytest.mark.parametrize("line", ["Python ve Docker", "Skills matter here", "Web Teknolojileri dersi", "", "x" * 60])
def test_ordinary_line_is_not_a_heading(line: str) -> None:
    assert heading_kind(line) is None


@pytest.mark.parametrize(
    ("lang", "text"),
    [
        ("tr", "Kubernetes öğrenmeye başladım."),
        ("tr", "Kubernetes öğrenme aşamasındayım."),
        ("tr", "Kubernetes bilmiyorum."),
        ("tr", "Kubernetes deneyimim yok."),
        ("en", "Looking to learn Kubernetes."),
        ("en", "Hoping to gain experience with Kubernetes."),
        ("en", "No hands-on experience with Kubernetes."),
        ("en", "Not familiar with Kubernetes."),
    ],
)
def test_wish_or_lack_is_not_a_skill(lang: Lang, text: str) -> None:
    assert _names(text, lang) == []


@pytest.mark.parametrize(
    ("lang", "text"),
    [
        ("tr", "Docker kullanıyorum ama Kubernetes bilmiyorum."),
        ("tr", "Docker ile çalıştım, fakat Kubernetes öğrenmek istiyorum."),
        ("en", "I use Docker daily but have no experience with Kubernetes."),
    ],
)
def test_lack_covers_only_its_own_clause(lang: Lang, text: str) -> None:
    assert _names(text, lang) == ["Docker"]


def test_learning_as_part_of_a_name_is_kept() -> None:
    assert len(_names("Machine Learning, Docker", "en")) == 2


@pytest.mark.parametrize(
    ("text", "level"),
    [
        ("Python (very good)", "advanced"),
        ("Python | İleri düzey", "advanced"),
        ("Python\tOrta", "intermediate"),
        ("Python ileri", "advanced"),
        ("Python [temel]", "beginner"),
        ("Python (4/5)", "advanced"),
        ("Python 3/5", "intermediate"),
        ("Python ★★☆☆☆", "beginner"),
        ("İngilizce C1", "advanced"),
        ("English (Professional working proficiency)", "intermediate"),
        # ipucu değil
        ("Python | İleri Excel", "unknown"),
        ("Python ★★", "unknown"),
        ("Python 4/5/2024", "unknown"),
        ("Python", "unknown"),
    ],
)
def test_level_hint_formats(text: str, level: str) -> None:
    assert extract_skills(f"Yetenekler\n{text}\n", "tr")[0].level == level


@pytest.mark.parametrize(
    ("raw", "clean"),
    [
        ("Doc\u2060ker", "Docker"),
        ("\ufeffPyth\u200bon", "Python"),
        ("Postgre\u00ad\nSQL", "PostgreSQL"),
        ("ad\u200b@example.com", "ad@example.com"),
        ("bir\x00iki\tüç\n\ndört", "biriki üç\n\ndört"),
    ],
)
def test_invisible_characters_do_not_split_words(raw: str, clean: str) -> None:
    assert normalize(raw) == clean
