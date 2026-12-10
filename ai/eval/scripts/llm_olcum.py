"""Analiz süresinin LLM ölçümü (T-056): golden CV'leri gerçek Ollama ile analiz eder, her LLM çağrısında Ollama'nın
verdiği token sayılarını ve süreleri özetler. Production PC'de p95 hedefini (CPU < 120 sn) ölçmek için.

Kullanım (ai/ içinden, Ollama açık ve llama3.1:8b indirilmiş olmalı):
    python eval/scripts/llm_olcum.py [--cpu] [--soguk] [--n 10]

--cpu: GPU varsa bile modeli CPU'da çalıştırır (num_gpu=0; production PC'yi taklit eder).
--soguk: başlamadan önce modeli bellekten boşaltır (ilk çağrıdaki yükleme süresi de ölçülür).
Veritabanı gerekmez: pozisyon talebi ve kaynaklar golden testin sahte verisidir (tests/e2e_pipeline/roles.json).
Çıktıda sadece sayılar vardır; CV metni ve model yanıtı yazılmaz (CV'ler zaten sentetik).
"""

from __future__ import annotations

import argparse
import json
import math
import os
import statistics
import sys
import time
import urllib.request
from pathlib import Path
from typing import Any

AI = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(AI))

from extraction import llm  # noqa: E402
from pipeline import AnalysisError, analyze_cv  # noqa: E402
from tests.e2e_pipeline.test_golden import CVS, DATASET, SLUGS, FixtureConn  # noqa: E402


def p95(values: list[float]) -> float:
    ordered = sorted(values)
    return ordered[max(0, math.ceil(0.95 * len(ordered)) - 1)]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--cpu", action="store_true")
    ap.add_argument("--soguk", action="store_true")
    ap.add_argument("--n", type=int, default=len(CVS))
    args = ap.parse_args()

    url = (os.environ.get("OLLAMA_URL") or llm.DEFAULT_URL).rstrip("/")
    model = os.environ.get("OLLAMA_MODEL") or llm.DEFAULT_MODEL
    if args.soguk:
        body = json.dumps({"model": model, "keep_alive": 0}).encode()
        urllib.request.urlopen(urllib.request.Request(url + "/api/generate", data=body), timeout=60).read()  # noqa: S310

    calls: list[dict[str, Any]] = []

    def factory(timeout: float) -> llm.Transport:
        send = llm.ollama_transport(timeout=timeout)

        def measured(body: dict[str, Any]) -> dict[str, Any]:
            if args.cpu:
                body = {**body, "options": {**body["options"], "num_gpu": 0}}
            started = time.monotonic()
            resp = send(body)
            calls.append(
                {
                    "çağrı": "çıkarım" if body.get("format") == llm.SCHEMA else "öneri",
                    "süre_sn": time.monotonic() - started,
                    "yükleme_sn": resp.get("load_duration", 0) / 1e9,
                    "girdi_token": resp.get("prompt_eval_count", 0),
                    "girdi_sn": resp.get("prompt_eval_duration", 0) / 1e9,
                    "çıktı_token": resp.get("eval_count", 0),
                    "çıktı_sn": resp.get("eval_duration", 0) / 1e9,
                }
            )
            return resp

        return measured

    totals = []
    for row in CVS[: args.n]:
        pdf = (DATASET / "synthetic" / f"{row['cv_id']}.pdf").read_bytes()
        started = time.monotonic()
        try:
            out = analyze_cv(
                pdf, role_id=SLUGS.index(row["target_role"]) + 1, conn=FixtureConn(), transport_factory=factory
            )
            note = f"llm hata: {out.stats.get('extraction_llm_error')}, {out.stats.get('recommendation_llm_error')}"
        except AnalysisError as e:
            note = e.code
        totals.append(time.monotonic() - started)
        print(f"{row['cv_id']}  {totals[-1]:6.1f} sn  {note}", flush=True)

    for kind in ("çıkarım", "öneri"):
        rows = [c for c in calls if c["çağrı"] == kind]
        if not rows:
            continue
        print(f"\n{kind}: {len(rows)} çağrı")
        for key in ("süre_sn", "yükleme_sn", "girdi_token", "girdi_sn", "çıktı_token", "çıktı_sn"):
            vals = [c[key] for c in rows]
            print(f"  {key:12s} ort {statistics.mean(vals):7.1f}  en çok {max(vals):7.1f}")
    print(f"\nanaliz: ort {statistics.mean(totals):.1f} sn, p95 {p95(totals):.1f} sn, en çok {max(totals):.1f} sn")


if __name__ == "__main__":
    main()
