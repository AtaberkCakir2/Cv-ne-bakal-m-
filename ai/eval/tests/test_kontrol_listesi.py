"""kontrol_listesi.py: CV satırları, ad ve eş anlamlı arama, liste bölümleri."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

EVAL_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(EVAL_DIR / "scripts"))

import kontrol_listesi as kl  # noqa: E402

SPEC = {
    "cv_id": "syn-900",
    "language": "tr",
    "layout": "multi_column",
    "scanned": False,
    "experience": "intern",
    "header": {"name": "Örnek Kişi", "contact": ["ornek@example.com"]},
    "sidebar": [{"title": "Yetenekler", "list": ["Python (ileri)", "k8s"]}],
    "main": [
        {"title": "Hakkımda", "text": ["Backend geliştirmeyi seviyorum."]},
        {
            "title": "Staj",
            "items": [
                {"heading": "Stajyer", "meta": "2025", "bullets": ["Docker ile servis kurdum, C# değil Go yazdım."]}
            ],
        },
    ],
}


def test_cv_lines_cover_sidebar_lists_and_bullets_but_not_header() -> None:
    lines = list(kl.cv_lines(SPEC))
    assert "Yetenekler › Python (ileri)" in lines
    assert "Staj › Stajyer · 2025 › Docker ile servis kurdum, C# değil Go yazdım." in lines
    assert not any("Örnek Kişi" in x or "example.com" in x for x in lines)


def test_where_uses_word_boundaries_and_ignores_question_mark() -> None:
    lines = list(kl.cv_lines(SPEC))
    assert kl.where("?docker", lines) == ["Staj › Stajyer · 2025 › Docker ile servis kurdum, C# değil Go yazdım."]
    assert kl.where("C", lines) == []  # "C#" C değildir
    assert kl.where("Java", lines) == []


def test_where_falls_back_to_taxonomy_synonyms() -> None:
    taxonomy = pytest.importorskip("extraction.taxonomy")
    if not taxonomy.DEFAULT_TAXONOMY.is_file():
        pytest.skip("taksonomi yok")
    assert kl.where("Kubernetes", list(kl.cv_lines(SPEC)), taxonomy.default_matcher()) == ["Yetenekler › k8s"]


def test_sheet_lists_disagreements() -> None:
    gold = {
        "adjudicator": "claude",
        "skills": [{"skill": "Python", "level": "advanced"}, {"skill": "Kubernetes", "level": "unknown"}],
    }
    pred = [{"skill": "Python", "level": "unknown"}, {"skill": "Docker", "level": "beginner"}]
    out = kl.sheet("syn-900", gold, pred, SPEC)
    assert "**Model buldu, gold'da yok (1):**" in out and "| Docker | `Staj › Stajyer · 2025 ›" in out
    assert "**Gold'da var, model bulmadı (1):**" in out and "| Kubernetes | — (adıyla geçmiyor) |" in out
    assert "| Python | advanced | unknown | `Yetenekler › Python (ileri)` |" in out
