"""evaluate.py'nin Ollama gerektirmeyen kısımları: puanlama, yüzdelik ve rapor."""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import pytest

EVAL_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(EVAL_DIR / "scripts"))

import evaluate as e  # noqa: E402


def s(name: str, level: str = "unknown", verified: bool = True) -> dict[str, object]:
    return {"skill": name, "level": level, "years": None, "verified": verified}


def test_key_ignores_case_spaces_and_out_of_taxonomy_mark() -> None:
    assert e.key("?Room") == e.key("room") == e.key(" ROOM ")
    assert e.key("Spring  Boot") == "spring boot"


def test_score_cv_counts_and_levels() -> None:
    pred = [s("Python", "advanced"), s("Docker", "beginner"), s("Room", verified=False), s("Go")]
    gold = [s("Python", "intermediate"), s("Docker", "beginner"), s("?Room"), s("SQL")]
    r = e.score_cv(pred, gold)
    assert (r.counts.tp, r.counts.fp, r.counts.fn) == (3, 1, 1)
    assert r.fp_names == ["Go"] and r.fn_names == ["SQL"]
    assert r.level_pairs == [("beginner", "beginner"), ("intermediate", "advanced"), ("unknown", "unknown")]


def test_score_cv_in_taxonomy_drops_unverified_and_question_marked() -> None:
    pred = [s("Python"), s("Room", verified=False)]
    gold = [s("Python"), s("?Room"), s("SQL")]
    r = e.score_cv(pred, gold, in_taxonomy=True)
    assert (r.counts.tp, r.counts.fp, r.counts.fn) == (1, 0, 1)


def test_counts_metrics_and_empty() -> None:
    c = e.Counts(tp=8, fp=2, fn=2)
    assert c.precision == pytest.approx(0.8) and c.recall == pytest.approx(0.8) and c.f1 == pytest.approx(0.8)
    assert e.Counts().f1 == 0.0


def test_percentile_nearest_rank() -> None:
    xs = list(range(1, 21))  # 1..20
    assert e.percentile(xs, 50) == 10
    assert e.percentile(xs, 95) == 19
    assert e.percentile([7.0], 95) == 7.0
    assert math.isnan(e.percentile([], 50))


def test_level_accuracy_skips_unknown_gold() -> None:
    acc, n = e.level_accuracy([("beginner", "beginner"), ("advanced", "intermediate"), ("unknown", "advanced")])
    assert (acc, n) == (0.5, 2)
    assert math.isnan(e.level_accuracy([("unknown", "unknown")])[0])


def test_report_end_to_end(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    dataset = tmp_path / "dataset"
    (dataset / "gold").mkdir(parents=True)
    (dataset / "manifest.csv").write_text(
        "cv_id,source,language,layout,scanned,pages,target_role,experience,double,consent_id\n"
        "syn-004,synthetic,tr,single_column,false,1,x,new_grad,false,\n"
        "syn-005,synthetic,tr,multi_column,true,1,x,intern,false,\n",
        encoding="utf-8",
    )
    for cv, skills in {"syn-004": [s("Python", "advanced"), s("SQL")], "syn-005": [s("Java")]}.items():
        (dataset / "gold" / f"{cv}.json").write_text(
            json.dumps({"cv_id": cv, "adjudicator": "claude", "skills": skills}), encoding="utf-8"
        )
    results = tmp_path / "results"
    results.mkdir()
    monkeypatch.setattr(e, "RESULTS", results)
    records = [
        {
            "cv_id": "syn-004",
            "status": "ok",
            "parse_s": 0.1,
            "mask_s": 0.2,
            "extract_s": 9.0,
            "total_s": 9.3,
            "skills": [s("Python", "advanced"), s("Go")],
        },
        {"cv_id": "syn-005", "status": "needs_ocr", "parse_s": 0.1, "skills": []},
    ]
    (results / "t.jsonl").write_text("\n".join(json.dumps(r) for r in records) + "\n", encoding="utf-8")

    out = e.report(dataset, "t")
    assert "| Tüm CV'ler (1 okunamayan = boş) | 2 | 0,50 | 0,33 | **0,40** | 1 | 1 | 2 |" in out
    assert "| Metinli PDF'ler | 1 | 0,50 | 0,50 | **0,50** | 1 | 1 | 1 |" in out
    assert "| Toplam (1–3) | 9,3 | 9,3 | 9,3 |" in out
    assert "%100" in out  # Python: advanced = advanced
    assert "SQL (1)" in out and "Go (1)" in out


def test_report_counts_ocr_cvs_separately(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    dataset = tmp_path / "dataset"
    (dataset / "gold").mkdir(parents=True)
    (dataset / "manifest.csv").write_text(
        "cv_id,source,language,layout,scanned,pages,target_role,experience,double,consent_id\n"
        "syn-004,synthetic,tr,single_column,false,1,x,new_grad,false,\n"
        "syn-005,synthetic,tr,multi_column,true,1,x,intern,false,\n",
        encoding="utf-8",
    )
    for cv, skills in {"syn-004": [s("Python")], "syn-005": [s("Java"), s("SQL")]}.items():
        (dataset / "gold" / f"{cv}.json").write_text(
            json.dumps({"cv_id": cv, "adjudicator": "claude", "skills": skills}), encoding="utf-8"
        )
    monkeypatch.setattr(e, "RESULTS", tmp_path)
    timing = {"parse_s": 0.1, "mask_s": 0.2, "extract_s": 5.0}
    records = [
        {"cv_id": "syn-004", "status": "ok", "ocr": False, "total_s": 5.3, **timing, "skills": [s("Python")]},
        {"cv_id": "syn-005", "status": "ok", "ocr": True, "total_s": 12.0, **timing, "skills": [s("Java")]},
    ]
    (tmp_path / "t.jsonl").write_text("\n".join(json.dumps(r) for r in records) + "\n", encoding="utf-8")

    out = e.report(dataset, "t")
    assert "| Tüm CV'ler | 2 | 1,00 | 0,67 | **0,80** | 2 | 0 | 1 |" in out
    assert "| Metinli PDF'ler | 1 | 1,00 | 1,00 | **1,00** | 1 | 0 | 0 |" in out
    assert "| Taranmış PDF'ler (OCR) | 1 | 1,00 | 0,50 | **0,67** | 1 | 0 | 1 |" in out
    assert "| Toplam, taranmış (OCR dahil) | 12,0 | 12,0 | 12,0 |" in out


def test_ongoing_job_is_measured_at_gold_date(monkeypatch: pytest.MonkeyPatch) -> None:
    """ "Halen" süren iş gold'un etiket gününe göre sayılır; sonuç takvimle kaymaz (Ocak 2024 – halen: 35 ay)."""
    from datetime import date

    import extraction.llm as llm

    seen: list[date | None] = []

    def fake_extract(text: str, lang: str, **kw: object) -> object:
        seen.append(kw.get("today"))  # type: ignore[arg-type]
        raise RuntimeError("dur")

    monkeypatch.setattr(llm, "extract_skills_v2", fake_extract)
    pdf = (EVAL_DIR / "dataset" / "synthetic" / "syn-004.pdf").read_bytes()
    for today in (None, date(2027, 1, 18)):
        with pytest.raises(RuntimeError):
            e.analyze(pdf, model=None, today=today)
    assert seen == [e.GOLD_DATE, date(2027, 1, 18)]
    assert e.GOLD_DATE == date(2026, 11, 29)
