"""Production analiz süresi özeti (T-056, go-live #32): işçi loglarındaki "analiz tamam" satırlarından p50/p95.

Analiz zinciri (`pipeline.analyze_cv`) her başarılı analizden sonra süre ve LLM durumunu loglar; CV metni, ad veya
kimlik içermez (sadece sayılar, dil ve hata kodları). Bu betik o satırları okuyup go-live #32 için gereken tabloyu
üretir: toplam süre p50/p95 (hedef p95 < 120 sn), adım süreleri, LLM zaman aşımı ve yarım yanıt oranları; logda
birden çok pencere (`num_ctx`, `OLLAMA_NUM_CTX` denemesi) varsa her biri ayrı satırda.

    docker compose -f infra/pc/compose.yml logs --no-color --since 24h worker-ai > ai-log.txt
    python eval/scripts/log_ozeti.py ai-log.txt
    python eval/scripts/log_ozeti.py ai-log.txt --since 2026-12-16T18:00 --out ozet.md

Satır biçimi: işçinin JSON logu (`{"time": ..., "message": "analiz tamam {...}"}`) ya da düz metin; başında
`docker compose` öneki (`worker-ai-1  | `) olabilir. Okunamayan satırlar sayılır ve atlanır.
"""

from __future__ import annotations

import argparse
import ast
import json
import math
import sys
from collections.abc import Iterable
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

from _common import use_utf8_stdout  # noqa: E402

MARKER = "analiz tamam "
TARGET_P95_S = 120.0  # go-live #32


@dataclass
class Summary:
    records: list[dict[str, Any]] = field(default_factory=list)
    skipped: int = 0  # işaretli ama okunamayan satır


def percentile(values: Iterable[float], q: float) -> float:
    """En yakın sıra (nearest-rank), evaluate.py ile aynı: p95 gerçekten ölçülmüş bir değerdir."""
    xs = sorted(values)
    if not xs:
        return math.nan
    return xs[max(0, math.ceil(q / 100 * len(xs)) - 1)]


def parse_line(line: str) -> tuple[str | None, dict[str, Any] | None]:
    """(zaman, istatistik) döndürür; satırda "analiz tamam" yoksa (None, None).

    İşaret var ama sözlük okunamıyorsa `ValueError`."""
    if MARKER not in line:
        return None, None
    time: str | None = None
    message = line
    start = line.find("{")
    if start >= 0 and not line[start:].startswith("{'"):
        try:
            entry = json.loads(line[start:])
        except ValueError:
            entry = None
        if isinstance(entry, dict) and isinstance(entry.get("message"), str):
            message = entry["message"]
            time = entry.get("time") if isinstance(entry.get("time"), str) else None
    raw = message[message.index(MARKER) + len(MARKER) :].strip()
    try:
        stats = ast.literal_eval(raw)
    except (ValueError, SyntaxError):
        raise ValueError("okunamayan analiz satırı") from None
    if not isinstance(stats, dict) or not isinstance(stats.get("total_s"), int | float):
        raise ValueError("total_s yok")
    return time, stats


def read(lines: Iterable[str], since: str | None = None) -> Summary:
    out = Summary()
    for line in lines:
        try:
            time, stats = parse_line(line)
        except ValueError:
            out.skipped += 1
            continue
        if stats is None:
            continue
        if since and time and time < since:
            continue
        out.records.append(stats)
    return out


def _fmt(x: float, digits: int = 1) -> str:
    return "—" if math.isnan(x) else f"{x:.{digits}f}".replace(".", ",")


def _share(n: int, total: int) -> str:
    return f"{n} (%{round(100 * n / total)})" if total else "0"


def _times(records: list[dict[str, Any]], key: str) -> list[float]:
    return [float(r[key]) for r in records if isinstance(r.get(key), int | float)]


def report(summary: Summary) -> str:
    rs = summary.records
    n = len(rs)
    lines = ["# Production analiz süresi (log özeti)", ""]
    if not n:
        lines.append('Logda "analiz tamam" satırı bulunamadı.')
        if summary.skipped:
            lines.append(f"Okunamayan satır: {summary.skipped}.")
        return "\n".join(lines) + "\n"

    total = _times(rs, "total_s")
    p95 = percentile(total, 95)
    verdict = "✓ hedefte" if p95 < TARGET_P95_S else "✗ hedefin üstünde"
    lines += [
        f"Analiz: {n}. Toplam süre p95 **{_fmt(p95)} sn** (hedef < {TARGET_P95_S:.0f} sn, go-live #32): {verdict}.",
        "",
        "| Adım | p50 (sn) | p95 (sn) | En çok (sn) |",
        "|---|---|---|---|",
    ]
    for label, key in (("Toplam", "total_s"), ("Yetkinlik çıkarımı", "extract_s"), ("Kaynak önerisi", "recommend_s")):
        vals = _times(rs, key)
        lines.append(
            f"| {label} | {_fmt(percentile(vals, 50))} | {_fmt(percentile(vals, 95))} | "
            f"{_fmt(max(vals) if vals else math.nan)} |"
        )
    ocr = _times(rs, "ocr_s")
    if ocr:
        lines.append(
            f"| OCR (taranmış CV) | {_fmt(percentile(ocr, 50))} | {_fmt(percentile(ocr, 95))} | {_fmt(max(ocr))} |"
        )

    over = sum(t >= TARGET_P95_S for t in total)
    lines += [
        "",
        "| Durum | Analiz |",
        "|---|---|",
        f"| {TARGET_P95_S:.0f} sn ve üstü | {_share(over, n)} |",
    ]
    for step, label in (("extraction", "Çıkarım LLM'i"), ("recommendation", "Öneri LLM'i")):
        partial = sum(bool(r.get(f"{step}_llm_partial")) for r in rs)
        errors: dict[str, int] = {}
        for r in rs:
            code = r.get(f"{step}_llm_error")
            if code:
                errors[str(code)] = errors.get(str(code), 0) + 1
        full = n - partial - sum(errors.values())
        lines.append(f"| {label}: tam yanıt | {_share(full, n)} |")
        lines.append(f"| {label}: süre dolunca yarım yanıt kullanıldı | {_share(partial, n)} |")
        for code, count in sorted(errors.items()):
            lines.append(f"| {label}: {code} (kurallı yedek yol) | {_share(count, n)} |")
    windows = sorted({r["num_ctx"] for r in rs if isinstance(r.get("num_ctx"), int)})
    if len(windows) > 1:  # OLLAMA_NUM_CTX denemesi: pencereler ayrı karşılaştırılır
        lines += [
            "",
            "| Pencere (`num_ctx`) | Analiz | p50 (sn) | p95 (sn) | Yarım/zaman aşımı çıkarım |",
            "|---|---|---|---|---|",
        ]
        for w in windows:
            group = [r for r in rs if r.get("num_ctx") == w]
            vals = _times(group, "total_s")
            cut = sum(bool(r.get("extraction_llm_partial") or r.get("extraction_llm_error")) for r in group)
            lines.append(
                f"| {w} | {len(group)} | {_fmt(percentile(vals, 50))} | {_fmt(percentile(vals, 95))} | "
                f"{_share(cut, len(group))} |"
            )
    lines += ["", "LLM hata kodları: `LLM_TIMEOUT` süre doldu, `INTERNAL` yanıt okunamadı ya da Ollama'ya ulaşılamadı."]
    if summary.skipped:
        lines.append(f'Okunamayan "analiz tamam" satırı: {summary.skipped}.')
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    use_utf8_stdout()
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0] if __doc__ else None)
    ap.add_argument("logs", nargs="*", type=Path, help="log dosyaları (yoksa standart girdi)")
    ap.add_argument("--since", help="ISO zaman; JSON logda bundan önceki analizler atlanır (ör. 2026-12-16T18:00)")
    ap.add_argument("--out", type=Path, help="Markdown çıktı dosyası (yoksa ekrana)")
    args = ap.parse_args(argv)

    if args.logs:
        lines: list[str] = []
        for path in args.logs:
            lines += path.read_text(encoding="utf-8", errors="replace").splitlines()
    else:
        lines = sys.stdin.read().splitlines()
    text = report(read(lines, args.since))
    if args.out:
        args.out.write_text(text, encoding="utf-8")
    else:
        print(text, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
