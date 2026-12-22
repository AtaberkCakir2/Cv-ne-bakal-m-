"""Öneri alakalılığı ölçümü (T-055): 3 değerlendirici, 1–5 ölçeği, hedef ortalama ≥ 4,0.

0. `topla`: seçilen 10 CV'yi prova ortamındaki API'ye yükler, sonuçları `<cv_id>.json` olarak yazar. Her CV için
   geçici bir hesap açılır (`alakalilik+<zaman>@example.com`; saatlik analiz sınırına takılmamak için) ve sonuç
   alınınca hesap, analiziyle birlikte silinir. `--base` zorunludur; production adresi reddedilir.

       python eval/scripts/relevance.py topla --base http://127.0.0.1:8001 --out eval/relevance/sonuclar

1. `form`: seçilen CV'lerin analiz sonuçlarından (GET /analyses/{id} yanıtı, `analysis_result.schema.json`)
   puanlama formu üretir. Her satır bir öneridir (eksik yetkinlik + kaynak). Form Excel'de açılır (`;` ayraçlı,
   UTF-8 BOM'lu CSV).

       python eval/scripts/relevance.py form eval/relevance/sonuclar/*.json --out eval/relevance/form.csv

2. Her değerlendirici formun bir kopyasında `puan` sütununu (1–5) doldurur: `form-burak.csv`, `form-ataberk.csv`,
   `form-anil.csv`. Değerlendiriciler birbirinin puanını görmez.

3. `score`: doldurulmuş formları birleştirip rapora konacak tabloyu yazar.

       python eval/scripts/relevance.py score eval/relevance/form-*.csv

Analiz sonuçlarında CV metni yoktur, sadece yetkinlik adları ve kaynak kayıtları; form da kişisel veri içermez.
"""

from __future__ import annotations

import argparse
import csv
import itertools
import json
import math
import secrets
import sys
import time
from collections import defaultdict
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from statistics import mean
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

import duman_testi  # noqa: E402
from _common import DEFAULT_DATASET, use_utf8_stdout  # noqa: E402

TARGET = 4.0
DELIMITER = ";"
# Değerlendirmeye girecek 10 CV: 10 farklı pozisyon, 5 Türkçe / 5 İngilizce, üç deneyim düzeyi, taranmış yok.
SELECTED = (
    "syn-004",
    "syn-019",
    "syn-022",
    "syn-027",
    "syn-032",
    "syn-034",
    "syn-041",
    "syn-043",
    "syn-046",
    "syn-052",
)
FIELDS = (
    "satir",
    "cv_id",
    "pozisyon",
    "cvdeki_yetkinlikler",
    "eksik_yetkinlik",
    "ilan_orani",
    "kaynak",
    "url",
    "saglayici",
    "dil",
    "seviye",
    "sure_dk",
    "ucretsiz",
    "gerekce",
    "puan",
    "not",
)


# Production'da kişisel olmayan bile olsa test hesabı açılmaz (go-live: üretimde test hesabı yok, 21.12.2026).
PRODUCTION_HOSTS = ("api.cvnebakalim.com", "app.cvnebakalim.com", "cvnebakalim.com")


# --- Toplama -------------------------------------------------------------------------------------------------------


def selected_roles(dataset: Path = DEFAULT_DATASET) -> dict[str, str]:
    """Seçilen CV'lerin hedef pozisyonu (`manifest.csv` → `target_role`)."""
    with (dataset / "manifest.csv").open(encoding="utf-8", newline="") as f:
        roles = {row["cv_id"]: row["target_role"] for row in csv.DictReader(f)}
    missing = [cv for cv in SELECTED if cv not in roles]
    if missing:
        raise SystemExit(f"manifest.csv'de yok: {', '.join(missing)}")
    return {cv: roles[cv] for cv in SELECTED}


def collect_one(
    base: str, cv_id: str, role: str, pdf: bytes, out: Path, *, sleep: Callable[[float], None], timeout_s: float
) -> tuple[bool, str]:
    """Tek CV: geçici hesap → yükle → sonucu yaz → hesabı sil. (başarılı mı, not) döner."""
    email = f"alakalilik+{time.strftime('%Y%m%d%H%M%S')}-{secrets.token_hex(3)}@example.com"
    run = duman_testi.Run(duman_testi.Client(base), role, pdf, email, sleep=sleep, timeout_s=timeout_s)
    found: dict[str, Any] = {}
    try:
        ok = (
            run.step("Pozisyon", lambda: str(found.setdefault("role", run.role_id())))
            and run.step("Kayıt", run.register)
            and run.step("Giriş", run.login)
            and run.step("Yükleme", lambda: run.upload(found["role"]))
            and run.step("Sonuç", lambda: duman_testi._summary(found.setdefault("result", run.result())))
        )
        if ok:
            (out / f"{cv_id}.json").write_text(
                json.dumps(found["result"], ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
            )
    finally:
        if run.registered and not run.deleted:
            run.step("Hesabı silme", run.delete_account)
    failed = [f"{name}: {note}" for name, good, _, note in run.results if not good]
    return (not failed, "; ".join(failed) or str(found.get("result", {}).get("match_score")))


def collect(
    base: str,
    out: Path,
    *,
    only: list[str] | None = None,
    sleep: Callable[[float], None] = time.sleep,
    timeout_s: float = duman_testi.ANALYSIS_TIMEOUT_S,
    dataset: Path = DEFAULT_DATASET,
) -> int:
    host = base.split("://", 1)[-1].split("/", 1)[0].split(":", 1)[0].lower()
    if host in PRODUCTION_HOSTS:
        raise SystemExit("Production'a karşı çalıştırılmaz: prova ortamının adresini verin (karar #40).")
    out.mkdir(parents=True, exist_ok=True)
    client = duman_testi.Client(base)
    ready = client.call("GET", "/health/ready")
    if ready.status != 200:
        raise SystemExit(f"API hazır değil ({base}, HTTP {ready.status}).")
    failures = 0
    for cv_id, role in selected_roles(dataset).items():
        if only and cv_id not in only:
            continue
        pdf = (dataset / "synthetic" / f"{cv_id}.pdf").read_bytes()
        start = time.monotonic()
        ok, note = collect_one(base, cv_id, role, pdf, out, sleep=sleep, timeout_s=timeout_s)
        failures += not ok
        print(f"{cv_id} {role}: {'✓' if ok else '✗'} {time.monotonic() - start:.0f} sn  {note}", flush=True)
    return failures


# --- Form ----------------------------------------------------------------------------------------------------------


def form_rows(results: dict[str, dict[str, Any]]) -> list[dict[str, str]]:
    rows: list[dict[str, str]] = []
    for cv_id in sorted(results):
        r = results[cv_id]
        if r.get("status") != "done":
            raise ValueError(f"{cv_id}: analiz tamamlanmamış (status={r.get('status')})")
        present = ", ".join(s["skill"] for s in r["present_skills"])
        for m in sorted(r["missing_skills"], key=lambda m: m["priority"]):
            for res in m["resources"]:
                rows.append(
                    {
                        "satir": str(len(rows) + 1),
                        "cv_id": cv_id,
                        "pozisyon": r["target_role"]["name"],
                        "cvdeki_yetkinlikler": present,
                        "eksik_yetkinlik": m["skill"],
                        "ilan_orani": f"%{round(m['demand_ratio'] * 100)}",
                        "kaynak": res["title"],
                        "url": res["url"],
                        "saglayici": res.get("provider") or "",
                        "dil": res.get("language") or "",
                        "seviye": res.get("level") or "",
                        "sure_dk": "" if res.get("duration_min") is None else str(res["duration_min"]),
                        "ucretsiz": {True: "evet", False: "hayır"}.get(res.get("is_free"), ""),
                        "gerekce": res.get("reason") or "",
                        "puan": "",
                        "not": "",
                    }
                )
    return rows


def write_form(paths: list[Path], out: Path) -> int:
    results = {p.stem: json.loads(p.read_text(encoding="utf-8")) for p in paths}
    missing = sorted(set(SELECTED) - results.keys())
    if missing:
        print(f"Uyarı: seçilen CV'lerden sonucu olmayanlar: {', '.join(missing)}", file=sys.stderr)
    rows = form_rows(results)
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS, delimiter=DELIMITER)
        w.writeheader()
        w.writerows(rows)
    return len(rows)


# --- Puanlama ------------------------------------------------------------------------------------------------------


@dataclass
class Sheet:
    rater: str
    rows: dict[str, dict[str, str]]  # satir → satır
    scores: dict[str, int]  # satir → puan


def read_sheet(path: Path) -> Sheet:
    text = path.read_text(encoding="utf-8-sig")
    delimiter = DELIMITER if text.splitlines()[0].count(DELIMITER) else ","
    rows = {r["satir"]: r for r in csv.DictReader(text.splitlines(), delimiter=delimiter)}
    scores: dict[str, int] = {}
    for key, r in rows.items():
        raw = (r.get("puan") or "").strip()
        if not raw:
            continue
        if raw not in {"1", "2", "3", "4", "5"}:
            raise ValueError(f"{path.name}, satır {key}: puan 1–5 arası tam sayı olmalı, '{raw}' yazılmış")
        scores[key] = int(raw)
    rater = path.stem.removeprefix("form-")
    return Sheet(rater, rows, scores)


def krippendorff_interval(units: list[list[int]]) -> float:
    """Aralık ölçekli Krippendorff alfa; en az 2 puanı olan birimler sayılır."""
    pairable = [u for u in units if len(u) >= 2]
    n = sum(len(u) for u in pairable)
    if n < 2:
        return math.nan
    d_o = sum(sum((a - b) ** 2 for a, b in itertools.permutations(u, 2)) / (len(u) - 1) for u in pairable) / n
    values = [v for u in pairable for v in u]
    d_e = sum((a - b) ** 2 for a, b in itertools.permutations(values, 2)) / (n * (n - 1))
    return math.nan if d_e == 0 else 1 - d_o / d_e


def _fmt(x: float, digits: int = 2) -> str:
    return "–" if math.isnan(x) else f"{x:.{digits}f}".replace(".", ",")


def score(paths: list[Path]) -> str:
    sheets = [read_sheet(p) for p in paths]
    base = sheets[0].rows
    for s in sheets[1:]:
        if s.rows.keys() != base.keys() or any(s.rows[k]["url"] != base[k]["url"] for k in base):
            raise ValueError(f"{s.rater}: form diğerleriyle aynı değil (satırlar veya kaynaklar farklı)")
    keys = sorted(base, key=int)
    per_row = {k: [s.scores[k] for s in sheets if k in s.scores] for k in keys}
    rated = {k: v for k, v in per_row.items() if v}
    means = {k: mean(v) for k, v in rated.items()}
    overall = mean(means.values()) if means else math.nan
    alpha = krippendorff_interval(list(rated.values()))

    lines = [
        f"Değerlendirici: {len(sheets)} ({', '.join(s.rater for s in sheets)}) · öneri: {len(keys)} · "
        f"puanlanan: {len(rated)} · CV: {len({base[k]['cv_id'] for k in keys})}",
        "",
        "| Ölçüt | Sonuç | Hedef |",
        "|---|---|---|",
        f"| Ortalama puan (önce öneri başına ortalama, sonra genel) | **{_fmt(overall)}** | ≥ {_fmt(TARGET, 1)} |",
        f"| Ortalaması ≥ 4 olan öneri | %{_fmt(100 * sum(m >= 4 for m in means.values()) / len(means), 0)} | — |"
        if means
        else "| Ortalaması ≥ 4 olan öneri | – | — |",
        f"| Değerlendiriciler arası uyum (Krippendorff α, aralık) | {_fmt(alpha)} | ≥ 0,67 kabul edilebilir |",
        "",
        "| Değerlendirici | Puanlanan | Ortalama |",
        "|---|---|---|",
    ]
    for s in sheets:
        lines.append(f"| {s.rater} | {len(s.scores)} | {_fmt(mean(s.scores.values()) if s.scores else math.nan)} |")

    for field, label in (("pozisyon", "Pozisyon"), ("dil", "Kaynak dili"), ("saglayici", "Sağlayıcı")):
        groups: dict[str, list[float]] = defaultdict(list)
        for k, m in means.items():
            groups[base[k][field] or "?"].append(m)
        lines += ["", f"| {label} | Öneri | Ortalama |", "|---|---|---|"]
        for g in sorted(groups):
            lines.append(f"| {g} | {len(groups[g])} | {_fmt(mean(groups[g]))} |")

    low = sorted(means, key=lambda k: (means[k], int(k)))[:10]
    lines += ["", "**En düşük puanlı öneriler:**", "", "| Satır | CV | Eksik | Kaynak | Ort. | Notlar |"]
    lines.append("|---|---|---|---|---|---|")
    for k in low:
        notes = " / ".join(n for s in sheets if (n := (s.rows[k].get("not") or "").strip()))
        r = base[k]
        lines.append(f"| {k} | {r['cv_id']} | {r['eksik_yetkinlik']} | {r['kaynak']} | {_fmt(means[k])} | {notes} |")
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    use_utf8_stdout()
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="cmd", required=True)
    t = sub.add_parser("topla", help="seçilen 10 CV'yi prova ortamında analiz edip <cv_id>.json yazar")
    t.add_argument("--base", required=True, help="prova ortamının API adresi (production reddedilir)")
    t.add_argument("--out", type=Path, default=Path(__file__).resolve().parent.parent / "relevance" / "sonuclar")
    t.add_argument("--cv", action="append", help="sadece bu CV (tekrar verilebilir), ör. --cv syn-004")
    t.add_argument("--timeout", type=float, default=duman_testi.ANALYSIS_TIMEOUT_S, help="CV başına bekleme (sn)")
    f = sub.add_parser("form", help="analiz sonuçlarından (<cv_id>.json) puanlama formu üretir")
    f.add_argument("results", nargs="+", type=Path)
    f.add_argument("--out", type=Path, required=True)
    s = sub.add_parser("score", help="doldurulmuş formlardan (form-<ad>.csv) tablo yazar")
    s.add_argument("sheets", nargs="+", type=Path)
    args = parser.parse_args(argv)
    if args.cmd == "topla":
        failures = collect(args.base, args.out, only=args.cv, timeout_s=args.timeout)
        print(f"\n{'hepsi alındı' if not failures else f'{failures} CV alınamadı'} → {args.out}")
        return 1 if failures else 0
    if args.cmd == "form":
        print(f"{write_form(args.results, args.out)} öneri → {args.out}")
    else:
        print(score(args.sheets), end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
