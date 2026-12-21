"""eval/scripts/geri_bildirim.py (T-086). Sahte geri bildirim satırlarıyla; veritabanı gerekmez."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

import geri_bildirim  # noqa: E402


def row(rating: int, role: str = "backend-developer", comment: str | None = None, **extra: Any) -> str:
    base: dict[str, Any] = {
        "rating": rating,
        "comment": comment,
        "role": role,
        "model": "llama3.1:8b",
        "prompt_version": "v3",
        "match_score": 60.0,
        "error_code": None,
        "present": [{"skill": "Python", "level": "advanced", "confidence": 0.9}],
        "unverified": [],
        "missing": [{"skill": "Docker", "demand_ratio": 0.7, "priority": 1}],
        "recommendations": [
            {"skill": "Docker", "rank": 1, "title": "Docker 101", "url": "https://x", "provider": "youtube",
             "language": "tr", "level": "beginner"},
        ],
    }  # fmt: skip
    base.update(extra)
    return json.dumps(base, ensure_ascii=False)


def upper(text: str) -> str:
    return text.upper()


def test_parse_rejects_bad_rating() -> None:
    with pytest.raises(ValueError, match="satır 1"):
        geri_bildirim.parse([row(6)])


def test_report_summary_groups_and_signals() -> None:
    bad_resource = [{"skill": "Kubernetes", "rank": 1, "title": "Eski K8s videosu", "provider": "udemy"}]
    lines = [row(5), row(4), row(4, role="data-scientist")]
    lines += [row(1, comment="kaynak eski", recommendations=bad_resource, missing=[{"skill": "Kubernetes"}])] * 3
    lines.append(row(2, role="data-scientist", error_code="LLM_TIMEOUT", present=[], recommendations=[]))
    text = geri_bildirim.report(geri_bildirim.parse(lines), upper)
    assert "Geri bildirim: 7 · ortalama puan **2,57**" in text
    assert "hatayla biten analiz: 1" in text
    assert "| Adet | 3 | 1 | 0 | 2 | 1 |" in text
    assert "| data-scientist | 2 | 3,00 | 1 |" in text
    assert "| LLM_TIMEOUT | 1 | 2,00 | 1 |" in text
    # düşük puanla geçen kaynak en üstte, %100
    resources = text.split("| Önerilen kaynak |")[1]
    assert resources.splitlines()[2].startswith("| Eski K8s videosu | 3 | %100 |")
    # Docker 101 sadece 3 yüksek puanlı analizde: %0
    assert "| Docker 101 | 3 | %0 | 4,33 |" in resources


def test_low_rated_comments_are_masked_and_shortened() -> None:
    long = "a" * 500
    text = geri_bildirim.report(geri_bildirim.parse([row(1, comment="yanlış öneri"), row(2, comment=long)]), upper)
    assert "yorum: YANLIŞ ÖNERI" in text or "yorum: YANLIŞ ÖNERİ" in text
    assert "yanlış öneri" not in text
    assert "A" * geri_bildirim.MAX_COMMENT in text and "A" * (geri_bildirim.MAX_COMMENT + 1) not in text


def test_default_masker_hides_email_and_phone() -> None:
    pytest.importorskip("pii")
    masked = geri_bildirim._default_masker()("bana ornek@example.com veya 0532 123 45 67 adresinden yazın")
    assert "ornek@example.com" not in masked and "0532 123 45 67" not in masked


def test_empty_export() -> None:
    assert geri_bildirim.report([], upper) == "Geri bildirim yok.\n"


def test_cli_writes_report(tmp_path: Path) -> None:
    pytest.importorskip("pii")
    src = tmp_path / "feedback.jsonl"
    src.write_text("\n".join([row(5), row(1, comment="kötü")]) + "\n", encoding="utf-8")
    out = tmp_path / "veri" / "rapor.md"
    assert geri_bildirim.main([str(src), "--out", str(out)]) == 0
    assert out.read_text(encoding="utf-8").startswith("# Geri bildirim incelemesi (T-086)")


def test_fallback_analyses_are_grouped_separately() -> None:
    """`-yedek` (ai/pipeline prompt_version): LLM'in düştüğü analizler prompt ayarından ayrı görülür (T-086)."""
    full = "skill_extraction:v3,recommendation:v1"
    lines = [row(5, prompt_version=full), row(4, prompt_version=full)]
    lines += [row(1, prompt_version="skill_extraction:v3-yedek,recommendation:v1-yedek")] * 2
    lines.append(row(2, prompt_version="skill_extraction:v3,recommendation:v1-yedek"))
    text = geri_bildirim.report(geri_bildirim.parse(lines), upper)
    table = text.split("| LLM yolu |")[1]
    assert "| LLM | 2 | 4,50 | 0 |" in table
    assert "| yedek: skill_extraction, recommendation | 2 | 1,00 | 2 |" in table
    assert "| yedek: recommendation | 1 | 2,00 | 1 |" in table
