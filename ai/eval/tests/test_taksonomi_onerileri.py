"""eval/scripts/taksonomi_onerileri.py (T-019 → T-017): gold'daki `?` adların sayımı."""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

import taksonomi_onerileri as t  # noqa: E402


def dataset(tmp_path: Path) -> Path:
    (tmp_path / "gold").mkdir()
    (tmp_path / "manifest.csv").write_text(
        "cv_id,target_role\nsyn-1,mobile-developer\nsyn-2,mobile-developer\nsyn-3,qa-engineer\n", encoding="utf-8"
    )
    golds = {
        "syn-1": ["Kotlin", "?Room", "?MVVM"],
        "syn-2": ["?room", "?Room"],  # aynı CV'de iki kez, büyük/küçük harf farkı: 1 sayılır
        "syn-3": ["?Appium"],
    }
    for cv_id, skills in golds.items():
        body = {"cv_id": cv_id, "skills": [{"skill": s, "level": "unknown", "years": None} for s in skills]}
        (tmp_path / "gold" / f"{cv_id}.json").write_text(json.dumps(body), encoding="utf-8")
    return tmp_path


def test_counts_cvs_and_roles(tmp_path: Path) -> None:
    found = t.collect(dataset(tmp_path))
    assert set(found) == {"room", "mvvm", "appium"}
    assert found["room"].cvs == {"syn-1", "syn-2"}
    assert found["room"].roles == {"mobile-developer": 2}
    assert "kotlin" not in found  # taksonomideki ad öneri değil


def test_report_sorted_by_cv_count(tmp_path: Path) -> None:
    found = t.collect(dataset(tmp_path))
    text = t.report(found, 3)
    assert "**3** ad" in text
    rows = [line for line in text.splitlines() if line.startswith("| ") and "|---" not in line]
    assert rows[1].startswith("| Room | 2 | mobile-developer (2) |")
    assert "| mobile-developer | 2 |" in text


def test_partial_match_is_shown(tmp_path: Path) -> None:
    found = {"sql injection": t.Candidate("SQL Injection", {"syn-1"})}
    t.mark_matches(found)
    if found["sql injection"].matched_as is None:  # taksonomi dosyası yoksa (CI'da scraper/ hep var)
        return
    assert "SQL" in found["sql injection"].matched_as


class _Skill:
    def __init__(self, name: str) -> None:
        self.canonical_name = name


class _Mention:
    def __init__(self, name: str, start: int, end: int) -> None:
        self.skill, self.start, self.end = _Skill(name), start, end


class _Matcher:
    """ "UI" ve "Docker" yazımlarını bulan sahte sözlük."""

    def mentions(self, text: str, lang: str) -> list[_Mention]:
        out = []
        for word, name in (("UI", "UI/UX Tasarım"), ("Docker", "Docker")):
            i = text.find(word)
            if i >= 0:
                out.append(_Mention(name, i, i + len(word)))
        return out


def test_synonym_issues_show_matched_form_and_misses(tmp_path: Path) -> None:
    root = dataset(tmp_path)
    (root / "cv_specs").mkdir()
    spec = {"language": "en", "header": {"name": "Gizli Ad"}, "main": ["Wrote UI tests.", "Docker images."]}
    (root / "cv_specs" / "syn-1.json").write_text(json.dumps(spec), encoding="utf-8")
    records: list[dict[str, object]] = [
        {
            "cv_id": "syn-1",
            "skills": [
                {"skill": "UI/UX Tasarım", "source": "v1", "verified": True},  # gold'da yok: yanlış pozitif
                {"skill": "Kotlin", "source": "both", "verified": True},
                {"skill": "Docker", "source": "llm", "verified": True},  # LLM'in: eş anlamlı sorunu değil
            ],
        }
    ]
    extra, missed = t.synonym_issues(root, records, _Matcher())
    assert [(i.skill, dict(i.forms)) for i in extra] == [("UI/UX Tasarım", {"UI": 1})]
    assert missed == []  # Kotlin bulundu; ?Room/?MVVM taksonomi dışı, sayılmaz
    text = t.synonym_report(extra, missed, "eval/results/x.jsonl")
    assert '| UI/UX Tasarım | 1 | "UI" |' in text and "Gizli Ad" not in text


def test_missed_taxonomy_skill_is_listed(tmp_path: Path) -> None:
    root = dataset(tmp_path)
    extra, missed = t.synonym_issues(root, [{"cv_id": "syn-1", "skills": []}], _Matcher())
    assert extra == [] and [(i.skill, i.cvs) for i in missed] == [("Kotlin", {"syn-1"})]
