"""Sık görülen yazım çeşitleri: başlık, tarih, seviye ölçeği, olumsuz ifade, yabancı dil. Örnekler sentetiktir."""

from __future__ import annotations

import time
from datetime import date

import pytest

from extraction.experience import evidence, evidence_level, jobs
from extraction.extract import extract_skills
from extraction.headings import heading_kind
from extraction.taxonomy import default_matcher

TODAY = date(2026, 12, 1)


def _skills(line: str) -> dict[str, tuple[str, int | None]]:
    return {s.skill: (s.level, s.years) for s in extract_skills(f"YETENEKLER\n{line}\n", "tr")}


def _levels(line: str) -> dict[str, str]:
    return {name: level for name, (level, _) in _skills(line).items()}


@pytest.mark.parametrize(
    ("line", "kind"),
    [
        ("İŞ GEÇMİŞİ", "experience"),
        ("Çalışma Hayatı", "experience"),
        ("WORK & INTERNSHIP EXPERIENCE", "experience"),
        ("Research Experience", "experience"),
        ("EĞİTİM DURUMU", "education"),
        ("Öğrenim Bilgileri", "education"),
        ("EĞİTİM VE SERTİFİKALAR", "education"),
        ("Education & Training", "education"),
        ("KURS VE SERTİFİKALAR", "education"),
        ("BİLGİ VE BECERİLER", "skills"),
        ("Uzmanlık Alanları", "skills"),
        ("SKILLS SUMMARY", "skills"),
        ("Languages & Frameworks", "skills"),
        ("DİL BECERİLERİ", "languages"),
        ("Language Skills", "languages"),
        ("PROJE DENEYİMİ", "project"),
        ("Bitirme Projesi", "project"),
        ("ÖNE ÇIKAN DERSLER", "courses"),
        ("SINAVLAR", "other"),
        ("1. DENEYİM", "experience"),
        ("II. Eğitim", "education"),
        ("● DENEYİM", "experience"),
        ("DENEYİM ─────", "experience"),
        ("— PROJELER —", "project"),
        ("[Yetenekler]", "skills"),
    ],
)
def test_heading_variants(line: str, kind: str) -> None:
    assert heading_kind(line) == kind


@pytest.mark.parametrize(
    "line", ["Kariyerime yazılım ekibinde devam ediyorum", "Python ve araçlar", "Eğitim ekibi lideri", "3 proje"]
)
def test_sentences_are_not_headings(line: str) -> None:
    assert heading_kind(line) is None


def test_graduation_project_in_course_list_does_not_end_it() -> None:
    assert heading_kind("Bitirme Projesi", in_courses=True) is None


@pytest.mark.parametrize(
    ("text", "months"),
    [
        ("15 Haziran 2023 - 20 Eylül 2023", 4),
        ("June 15, 2023 - Sept 20, 2023", 4),
        ("06-2023 - 05-2024", 12),
        ("03/22 - 05/24", 27),
        ("2023 Haziran - 2024 Mart", 10),
        ("2023 HAZİRAN - 2024 MART", 10),
        ("Haziran 2023 / Eylül 2023", 4),
        ("01/2023 → 06/2024", 18),
        ("Haziran 2023 ile Eylül 2023 arası", 4),
        ("Haziran 2023’den Mart 2024’e kadar", 10),
        ("June 2023 through May 2024", 12),
        ("Mart 2024'ten itibaren", 34),
        ("2021-22", 12),
        ("Fall 2022 - Spring 2023", 7),
        ("Ocak 2025 -", 24),
        ("Ocak 2025 –\nMart 2026", 15),
        ("Ocak 2025 –\nhalen", 24),
        ("Yaz 2024", 3),
        ("Summer 2024", 3),
        ("Haziran 2023 (2 ay)", 2),
        ("Haziran 2023", 1),
    ],
)
def test_date_variants(text: str, months: int) -> None:
    found = jobs(f"DENEYİM\nYazılım Geliştirici, Örnek Ltd.\n{text}\nPython kullandım.\n", TODAY)
    assert [len(j.months) for j in found] == [months]


@pytest.mark.parametrize(
    "line",
    [
        "Not ortalaması 3.25 - 3.50",
        "Satışları 2021 and 2023 boyunca artırdım",
        "• Haziran 2023",
        "Projeyi Haziran 2023 içinde tamamlayıp müşteriye teslim ettik",
        "2023",
    ],
)
def test_other_numbers_do_not_start_a_job(line: str) -> None:
    assert jobs(f"DENEYİM\n{line}\nPython\n", TODAY) == []


def test_short_job_does_not_inherit_previous_duration() -> None:
    """Tek tarihli staj, üstündeki 5 yıllık işin devamı sayılmaz."""
    text = (
        "İŞ GEÇMİŞİ\nGeliştirici, Örnek A.Ş. | 2019 - 2024\nPython ile servis yazdım.\n"
        "Stajyer, Örnek B Ltd. | Yaz 2018\nDocker ile paketleme yaptım.\n"
    )
    found = evidence(text, default_matcher(), TODAY)
    assert evidence_level(found["python"]) == "advanced"
    assert found["docker"].months == 3 and evidence_level(found["docker"]) == "beginner"  # 3 aylık staj


@pytest.mark.parametrize(
    ("line", "level"),
    [
        ("Python: 9/10", "advanced"),
        ("Python %80", "advanced"),
        ("Python (60%)", "intermediate"),
        ("Python 3/10", "beginner"),
        ("Python: %150", None),
        ("iyi derecede Python", "intermediate"),
        ("Python'da ileri düzeydeyim", "advanced"),
        ("Python konusunda temel bilgi sahibiyim", "beginner"),
    ],
)
def test_single_skill_levels(line: str, level: str | None) -> None:
    assert _levels(line).get("Python") in ({level} if level else {None, "unknown"})


@pytest.mark.parametrize(
    ("line", "levels"),
    [
        ("İleri düzey: Python, SQL", {"Python": "advanced", "SQL": "advanced"}),
        ("• Temel: Docker, Redis", {"Docker": "beginner", "Redis": "beginner"}),
        ("Advanced: Python | Familiar with: Docker", {"Python": "advanced", "Docker": "beginner"}),
        ("İleri: Python, SQL (orta)", {"Python": "advanced", "SQL": "intermediate"}),
        ("Proficient in Python and SQL. Docker", {"Python": "advanced", "SQL": "advanced", "Docker": "unknown"}),
        ("Expert in React, familiar with Docker", {"React": "advanced", "Docker": "beginner"}),
        ("Temel yetenekler: Python", {"Python": "unknown"}),
    ],
)
def test_shared_levels(line: str, levels: dict[str, str]) -> None:
    assert _levels(line) == levels


@pytest.mark.parametrize(
    ("line", "years"),
    [
        ("1,5 yıl Python deneyimi", 1),
        ("Python (2.5 years)", 2),
        ("üç yıl Python", 3),
        ("2 yıldan fazla Python", 2),
        ("Python: 3 yıl", 3),
    ],
)
def test_years(line: str, years: int) -> None:
    assert _skills(line)["Python"][1] == years


@pytest.mark.parametrize(
    "line",
    [
        "React kullandım, Docker kullanmadım",
        "React biliyorum, Docker'a aşina değilim",
        "React biliyorum, Docker deneyimi yok",
        "React biliyorum, Docker bilgisi bulunmamaktadır",
        "React biliyorum, Docker deneyimi kazanmak istiyorum",
    ],
)
def test_lack_applies_only_to_its_own_skill(line: str) -> None:
    assert set(_skills(line)) == {"React"}


@pytest.mark.parametrize(
    ("line", "levels"),
    [
        ("İngilizce B2 Almanca A1", {"İngilizce": "intermediate", "Almanca": "beginner"}),
        ("Çok iyi derecede İngilizce", {"İngilizce": "advanced"}),
        ("İngilizce - IELTS 7.5", {"İngilizce": "unknown"}),
        ("YDS 85 (İngilizce)", {"İngilizce": "unknown"}),
        ("İngilizce dokümanları okudum", {}),
    ],
)
def test_spoken_languages(line: str, levels: dict[str, str]) -> None:
    assert _levels(line) == levels


def test_very_long_line_is_processed_quickly() -> None:
    """Tek satıra binlerce yetkinlik yazılmış dosya işçiyi oyalamasın (satır uzunluğunun karesiyle artmamalı)."""
    start = time.perf_counter()
    extract_skills("YETENEKLER\n" + "İleri: Python, " * 1500, "tr")
    assert time.perf_counter() - start < 5


WRAPPED_CV = """DENEYİM
Oyun Geliştirici — Örnek Stüdyo
Mart 2022 – Mart 2025
• Mobil oyunlarda performans
optimizasyonu yaptım; ekip liderliği ve kod incelemesi sorumluluğu üstlendim.
"""


def test_wrapped_and_inflected_skills_in_experience() -> None:
    # Değerlendirme setinde kaçırılanlar (15.12): satır sonunda bölünen ad, Türkçe ekli ad (T-083 hazırlığı).
    found = {s.skill for s in extract_skills(WRAPPED_CV, "tr")}
    assert {"Performans Optimizasyonu", "Liderlik", "Kod İnceleme"} <= found
    ev = evidence(WRAPPED_CV, default_matcher(), TODAY)
    assert evidence_level(ev["performance-optimization"]) == "advanced"  # 3 yıllık işte geçiyor


def test_british_spelling_in_english_cv() -> None:
    found = {
        s.skill for s in extract_skills("SKILLS\nStrong in performance optimisation and data visualisation\n", "en")
    }
    assert "Performans Optimizasyonu" in found
