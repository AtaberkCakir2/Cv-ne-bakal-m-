"""Taksonomide olmayan LLM önerilerinin süzgeci ve yarım kalan yanıt. Ollama sahte transport ile."""

from __future__ import annotations

import json
from typing import Any

import pytest

from extraction.llm import MAX_UNVERIFIED, ExtractionResult, extract_skills_v2
from extraction.taxonomy import DEFAULT_TAXONOMY
from extraction.unverified import looks_like_skill

pytestmark = pytest.mark.skipif(not DEFAULT_TAXONOMY.is_file(), reason="scraper/taxonomy/skills.csv yok")

CV = """[AD SOYAD]
Yazılım Geliştirici, İstanbul
DENEYİM
Örnek Yazılım A.Ş. Ocak 2023 - Mart 2024
Python 3.11 ve Airbyte ile servis geliştirdim. React 18 kullandım.
İleride Foobar öğrenmek istiyorum. Bazqux bilmiyorum.
EĞİTİM
Örnek Üniversitesi, Bilgisayar Mühendisliği
Dersler: Ayrık Matematik, Lineer Cebir
YETENEKLER
Docker, Quuxdb, REST API'leri
"""


def run(*names: str, text: str = CV) -> ExtractionResult:
    content = json.dumps({"skills": [{"skill": n, "level": "unknown"} for n in names]})
    return extract_skills_v2(text, transport=lambda _: {"message": {"content": content}})


def unverified(result: ExtractionResult) -> list[str]:
    return [s.skill for s in result.skills if not s.verified]


@pytest.mark.parametrize(
    "name",
    [
        "İstanbul",
        "Yazılım Geliştirici",
        "Örnek Yazılım A.Ş.",
        "Örnek Üniversitesi",
        "Bilgisayar Mühendisliği",
        "2023",
        "Ocak 2023",
        "Ocak 2023 - Mart 2024",
        "DENEYİM",
        "Yetenekler",
        "servis geliştirdim",
        "ile",
        "Foobar",
        "Bazqux",
        "Ayrık Matematik",
        "Metinde olmayan",
    ],
)
def test_non_skills_are_rejected(name: str) -> None:
    result = run(name)
    assert unverified(result) == [] and result.rejected == 1


def test_real_names_outside_taxonomy_are_kept() -> None:
    assert unverified(run("Airbyte", "Quuxdb", "airbyte")) == ["Airbyte", "Quuxdb"]


@pytest.mark.parametrize(
    "name",
    ["Robotik", "Veri Dağıtım", "Eğitim Yönetimi", "İlk Yardım", "Prompt Engineering", "LangChain", "gRPC", "3D Baskı"],
)
def test_filter_keeps_plausible_skills(name: str) -> None:
    assert looks_like_skill(name)


@pytest.mark.parametrize(
    ("name", "skill"),
    [
        ("Python 3.11", "Python"),
        ("React 18", "React"),
        ("REST API'leri", "REST API"),
        ("REST APIs", "REST API"),
        ("Temel Docker", "Docker"),
        ("Python programlama dili", "Python"),
    ],
)
def test_version_and_suffix_map_to_taxonomy(name: str, skill: str) -> None:
    result = run(name)
    assert unverified(result) == []
    assert {s.skill for s in result.skills if s.source == "both"} == {skill}


def test_unverified_list_is_capped() -> None:
    names = [f"Quux{chr(97 + i)}{chr(97 + i)}" for i in range(MAX_UNVERIFIED + 5)]
    result = run(*names, text="YETENEKLER\n" + ", ".join(names))
    assert unverified(result) == names[:MAX_UNVERIFIED] and result.rejected == 5


def _truncated(content: str, calls: list[int]) -> Any:
    def send(_: dict[str, Any]) -> dict[str, Any]:
        calls.append(1)
        return {"message": {"content": content}, "done_reason": "length"}

    return send


def test_truncated_response_keeps_complete_items() -> None:
    calls: list[int] = []
    content = '{"skills": [{"skill": "Airbyte", "level": "advanced"}, {"skill": "Quu'
    result = extract_skills_v2(CV, transport=_truncated(content, calls))
    assert unverified(result) == ["Airbyte"] and result.llm_error is None and len(calls) == 1


def test_truncated_response_without_items_is_retried() -> None:
    calls: list[int] = []
    assert extract_skills_v2(CV, transport=_truncated('{"skills": [{"sk', calls)).llm_error == "INTERNAL"
    assert len(calls) == 2


CERT_CV = """[AD SOYAD]
SERTİFİKALAR
AWS Certified Cloud Practitioner, Certified ScrumMaster, ISTQB Foundation Level, OSCP
YETENEKLER
AWS, Scrum
"""


@pytest.mark.parametrize(
    ("name", "skill"),
    [("AWS Certified Cloud Practitioner", "AWS"), ("Certified ScrumMaster", "Scrum")],
)
def test_certificate_maps_to_its_skill(name: str, skill: str) -> None:
    # Etiketleme kılavuzu: sertifika yetkinliği açıkça veriyorsa o yetkinlik; ayrıca doğrulanmamış ad olarak kalmaz.
    result = run(name, text=CERT_CV)
    assert unverified(result) == []
    assert {s.skill for s in result.skills if s.source == "both"} == {skill}


@pytest.mark.parametrize("name", ["ISTQB Foundation Level", "OSCP", "CompTIA Security+", "Azure Fundamentals"])
def test_certificate_without_skill_is_not_a_skill(name: str) -> None:
    assert not looks_like_skill(name)
