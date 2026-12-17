"""eval/scripts/log_ozeti.py (T-056, go-live #32): işçi logundan analiz süresi özeti."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

import log_ozeti  # noqa: E402


def stats(total: float, **extra: Any) -> dict[str, Any]:
    base: dict[str, Any] = {
        "pages": 1,
        "lang": "tr",
        "extract_s": 40.0,
        "extraction_llm_error": None,
        "extraction_llm_partial": False,
        "recommend_s": 30.0,
        "recommendation_llm_error": None,
        "recommendation_llm_partial": False,
        "total_s": total,
    }
    return {**base, **extra}


def json_line(s: dict[str, Any], time: str = "2026-12-16T18:30:00+00:00") -> str:
    # İşçinin JsonFormatter'ı: message, Python sözlüğünün repr'ı (pipeline.analyze log.info "%s").
    entry = {"time": time, "level": "INFO", "logger": "pipeline.analyze", "message": f"analiz tamam {s}"}
    return "worker-ai-1  | " + json.dumps(entry, ensure_ascii=False)


def test_parses_json_and_plain_lines() -> None:
    s = stats(95.5)
    assert log_ozeti.parse_line(json_line(s)) == ("2026-12-16T18:30:00+00:00", s)
    assert log_ozeti.parse_line(f"INFO pipeline.analyze analiz tamam {s}") == (None, s)
    assert log_ozeti.parse_line('{"message": "analysis started"}') == (None, None)


def test_broken_line_is_counted_not_fatal() -> None:
    summary = log_ozeti.read(["analiz tamam {bozuk", "analiz tamam {'pages': 1}", json_line(stats(10))])
    assert summary.skipped == 2
    assert len(summary.records) == 1


def test_since_filters_old_json_lines() -> None:
    lines = [json_line(stats(160), "2026-12-15T10:00:00+00:00"), json_line(stats(100), "2026-12-16T19:00:00+00:00")]
    summary = log_ozeti.read(lines, since="2026-12-16T18:00")
    assert [r["total_s"] for r in summary.records] == [100]


def test_report_has_p95_verdict_and_llm_rates() -> None:
    records = [stats(float(t)) for t in range(90, 110)]  # 20 analiz (91–109 ve 112), p95 = 19. değer = 109
    records[0] = stats(112, extraction_llm_partial=True, recommendation_llm_error="LLM_TIMEOUT")
    text = log_ozeti.report(log_ozeti.Summary(records))
    assert "Analiz: 20" in text
    assert "p95 **109,0 sn**" in text and "✓ hedefte" in text
    assert "| Çıkarım LLM'i: süre dolunca yarım yanıt kullanıldı | 1 (%5) |" in text
    assert "| Öneri LLM'i: LLM_TIMEOUT (kurallı yedek yol) | 1 (%5) |" in text
    assert "| Çıkarım LLM'i: tam yanıt | 19 (%95) |" in text


def test_slow_production_is_flagged() -> None:
    text = log_ozeti.report(log_ozeti.Summary([stats(158.0), stats(161.2)]))
    assert "✗ hedefin üstünde" in text
    assert "| 120 sn ve üstü | 2 (%100) |" in text


def test_empty_log() -> None:
    assert "bulunamadı" in log_ozeti.report(log_ozeti.Summary())


def test_cli_reads_files(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    log = tmp_path / "ai-log.txt"
    log.write_text("\n".join(json_line(stats(t)) for t in (50, 60, 70)) + "\n", encoding="utf-8")
    out = tmp_path / "ozet.md"
    assert log_ozeti.main([str(log), "--out", str(out)]) == 0
    assert "Analiz: 3" in out.read_text(encoding="utf-8")
    assert log_ozeti.main([str(log)]) == 0
    assert "| Toplam | 60,0 | 70,0 | 70,0 |" in capsys.readouterr().out


def test_windows_are_compared_when_num_ctx_changes() -> None:
    records = [stats(150, num_ctx=8192, extraction_llm_error="LLM_TIMEOUT"), stats(160, num_ctx=8192)]
    records += [stats(90, num_ctx=4096), stats(100, num_ctx=4096, extraction_llm_partial=True)]
    text = log_ozeti.report(log_ozeti.Summary(records))
    assert "| 4096 | 2 | 90,0 | 100,0 | 1 (%50) |" in text
    assert "| 8192 | 2 | 150,0 | 160,0 | 1 (%50) |" in text


def test_single_window_has_no_comparison_table() -> None:
    text = log_ozeti.report(log_ozeti.Summary([stats(90, num_ctx=8192), stats(95, num_ctx=8192)]))
    assert "Pencere" not in text
