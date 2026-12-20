"""Deneyim süresinden seviye (extraction.experience) ve v2 birleştirmesine etkisi."""

from __future__ import annotations

import json
from datetime import date
from typing import Any

import pytest

from extraction.experience import Evidence, evidence, evidence_level, jobs, level_from_months, sections
from extraction.llm import Transport, extract_skills_v2
from extraction.taxonomy import DEFAULT_TAXONOMY, default_matcher

TODAY = date(2026, 12, 1)

CV_TR = """[AD SOYAD]
Yetenekler
• Python
• Docker (temel)
• React

Deneyim
Backend Geliştirici — Örnek Şirket
Mart 2022 – halen · İstanbul
• FastAPI ve Docker ile servisler yazdım.
Stajyer — Örnek Ajans
Temmuz 2021 – Eylül 2021
• React ile panel geliştirdim.

Projeler
Kişisel proje
• Vue ile bir yapılacaklar uygulaması.

Eğitim
Bilgisayar Mühendisliği
2017 – 2021
"""


def _months(range_text: str) -> int:
    text = f"Deneyim\nİş — Şirket\n{range_text}\n• iş\n"
    (job,) = jobs(text, TODAY)
    return len(job.months)


@pytest.mark.parametrize(
    ("range_text", "months"),
    [
        ("Mart 2022 – halen", 4 * 12 + 7 + 3),  # 03.2022 – 12.2026, iki uç dahil: 58
        ("Jan 2017 – May 2021", 4 * 12 + 5),
        ("2019 – 2024", 5 * 12),  # sadece yıl: yıl farkı
        ("2021 - 2023", 24),
        ("Haziran – Eylül 2026", 4),
        ("03/2022 – 05/2024", 27),
        ("Sep 2024 – present", 28),
        ("Temmuz 2025 – Ekim 2025 (4 ay)", 4),
    ],
)
def test_range_months(range_text: str, months: int) -> None:
    assert _months(range_text) == months


def test_unreadable_or_reversed_range_is_not_a_job() -> None:
    assert jobs("Deneyim\nİş\n2024 – 2019\nBir süre\n", TODAY) == []


@pytest.mark.parametrize(
    "header",
    [
        "Deneyim",
        "Deneyimler",
        "Deneyimlerim",
        "İş Deneyimi",
        "İŞ DENEYİMİ",
        "İş Deneyimleri:",
        "İş Tecrübesi",
        "Tecrübeler",
        "TECRÜBELERİM",
        "Mesleki Deneyim",
        "Staj Deneyimi",
        "Stajlar",
        "İş ve Staj Deneyimi",
        "Deneyim ve Etkinlikler",
        "Work Experience",
    ],
)
def test_experience_headers(header: str) -> None:
    text = f"Özet\nkısa\n{header}\nGeliştirici — Şirket\n2021 – 2024\n• Python\nEğitim\nOkul\n"
    assert [k for k, _, _ in sections(text)] == ["other", "experience", "education"]
    assert [len(j.months) for j in jobs(text, TODAY)] == [36]


@pytest.mark.parametrize("line", ["İş deneyimi olan adaylar", "3 yıl deneyimi var", "Staj arıyorum"])
def test_sentence_is_not_an_experience_header(line: str) -> None:
    assert [k for k, _, _ in sections(f"Özet\n{line}\n")] == ["other"]


def test_sections_and_jobs() -> None:
    kinds = [k for k, _, _ in sections(CV_TR)]
    assert kinds == ["other", "other", "experience", "project", "education"]
    found = jobs(CV_TR, TODAY)
    assert [len(j.months) for j in found] == [58, 3]
    # iş başlığı satırı işe dahil, bir sonraki işin başlığı değil
    assert CV_TR[found[0].start :].startswith("Backend Geliştirici")
    assert "Stajyer" not in CV_TR[found[0].start : found[0].end]


@pytest.mark.skipif(not DEFAULT_TAXONOMY.is_file(), reason="scraper/taxonomy/skills.csv yok")
def test_evidence_per_skill() -> None:
    ev = evidence(CV_TR, default_matcher(), TODAY)
    assert ev["docker"].months == 58 and ev["docker"].experience
    assert ev["react"].months == 3
    assert ev["vue"] == Evidence(months=0, experience=False, project=True)
    assert "python" not in ev  # sadece yetenek listesinde


@pytest.mark.skipif(not DEFAULT_TAXONOMY.is_file(), reason="scraper/taxonomy/skills.csv yok")
def test_overlapping_jobs_count_once() -> None:
    text = "Experience\nDev — A\nJan 2020 – Dec 2021\n• Python\nDev — B\nJan 2021 – Dec 2022\n• Python\n"
    assert evidence(text, default_matcher(), TODAY)["python"].months == 36


def test_level_rules() -> None:
    assert level_from_months(36) == "advanced"
    assert level_from_months(12) == "intermediate"
    assert level_from_months(11) == "beginner"  # kılavuz: 1 yıldan kısa iş/staj
    assert level_from_months(1) == "beginner"
    assert level_from_months(0) is None and level_from_months(None) is None
    assert evidence_level(Evidence(months=40, experience=True)) == "advanced"
    assert evidence_level(Evidence(months=3, experience=True)) == "beginner"  # 3 aylık staj
    assert evidence_level(Evidence(months=3, experience=True, project=True)) == "beginner"
    assert evidence_level(Evidence(experience=True)) is None  # tarihi okunamayan iş: karar yok
    assert evidence_level(Evidence(project=True)) == "beginner"
    assert evidence_level(None) is None


def _fake(levels: dict[str, str]) -> Transport:
    def send(body: dict[str, Any]) -> dict[str, Any]:
        skills = [{"skill": k, "level": v} for k, v in levels.items()]
        return {"message": {"content": json.dumps({"skills": skills})}}

    return send


@pytest.mark.skipif(not DEFAULT_TAXONOMY.is_file(), reason="scraper/taxonomy/skills.csv yok")
def test_v2_level_order_written_then_evidence_then_llm() -> None:
    llm = {"Python": "advanced", "Docker": "advanced", "FastAPI": "beginner", "React": "advanced", "Vue": "advanced"}
    result = extract_skills_v2(CV_TR, "tr", transport=_fake(llm), today=TODAY)
    level = {s.slug: s.level for s in result.skills}
    assert level["docker"] == "beginner"  # yazılı "(temel)" süreden önce gelir
    assert level["fastapi"] == "advanced"  # 58 ay iş: LLM'in tahmini değişir
    assert level["react"] == "beginner"  # 3 aylık staj (kılavuz: 1 yıldan kısa → beginner), LLM'inki değişir
    assert level["vue"] == "beginner"  # sadece kişisel projede
    assert level["python"] == "advanced"  # sadece listede: LLM'inki kalır


@pytest.mark.skipif(not DEFAULT_TAXONOMY.is_file(), reason="scraper/taxonomy/skills.csv yok")
def test_v2_fallback_also_uses_evidence() -> None:
    def broken(body: dict[str, Any]) -> dict[str, Any]:
        return {"message": {"content": "bozuk"}}

    result = extract_skills_v2(CV_TR, "tr", transport=broken, today=TODAY)
    assert result.llm_error == "INTERNAL"
    assert {s.slug: s.level for s in result.skills}["fastapi"] == "advanced"


@pytest.mark.parametrize(
    ("head", "activity"),
    [
        ("CTF Takımı Üyesi — Örnek Üniversitesi Siber Güvenlik Kulübü 2024 – halen", True),
        ("IEEE Student Branch, Committee Member Sep 2023 – present", True),
        ("Hackathon 2. si · 48 saat", True),
        ("Gönüllü Web Sorumlusu — Örnek Kulübü Ekim 2024 – halen", False),  # kılavuz: gönüllü iş iştir
        ("System Admin (volunteer) — Student Club Sep 2024 – present", False),
        ("Backend Geliştirici — Örnek A.Ş. 2021 – 2024", False),
        ("Clubhouse Engineer — Örnek Inc. 2020 – 2024", False),  # kelimenin parçası değil
    ],
)
def test_club_and_ctf_entries_are_not_jobs(head: str, activity: bool) -> None:
    from extraction.experience import is_activity

    assert is_activity(head) is activity


@pytest.mark.skipif(not DEFAULT_TAXONOMY.is_file(), reason="scraper/taxonomy/skills.csv yok")
def test_club_membership_gives_beginner_not_duration() -> None:
    """Deneyim bölümündeki kulüp kaydı: süre (35 ay) seviye vermez, proje gibi beginner."""
    text = (
        "DENEYİM VE ETKİNLİKLER\n"
        "CTF Takımı Üyesi — Örnek Üniversitesi Siber Güvenlik Kulübü\n2024 – halen\n"
        "• Burp Suite ile web soruları çözdüm.\n"
        "Backend Stajyeri — Örnek A.Ş.\nHaziran 2025 – Eylül 2025\n"
        "• Docker ile servisleri paketledim.\n"
    )
    found = evidence(text, default_matcher(), TODAY)
    assert found["burp-suite"].months == 0 and evidence_level(found["burp-suite"]) == "beginner"
    assert found["docker"].months == 4 and evidence_level(found["docker"]) == "beginner"
