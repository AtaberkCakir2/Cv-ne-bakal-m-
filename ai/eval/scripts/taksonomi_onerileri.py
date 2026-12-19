"""Taksonomiye eklenmesi önerilen yetkinlikler (T-019 → T-017): gold'da `?` ile işaretli, listede olmayan adlar.

Etiketleme kılavuzuna göre listede olmayan yetkinlik `?Ad` olarak yazılır. Bu adlar hattın taksonomi içi
ölçümüne girmez ve uyum puanına katkı vermez (eşleştirme sadece taksonomideki yetkinlikleri ağırlıklandırır).
Betik gold etiketlerinden bu adları sayar, hangi pozisyonların CV'lerinde geçtiğini ve bugünkü sözlüğün (v1)
adı başka bir yetkinliğe eşleyip eşlemediğini gösterir. Çıktı, taksonomi sahibine (Ataberk) karar için verilir.

    python eval/scripts/taksonomi_onerileri.py --out eval/taksonomi-onerileri.md
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from _common import use_utf8_stdout  # noqa: E402

DATASET = Path(__file__).resolve().parents[1] / "dataset"


@dataclass
class Candidate:
    name: str
    cvs: set[str] = field(default_factory=set)
    roles: Counter[str] = field(default_factory=Counter)
    matched_as: str | None = None  # bugünkü sözlüğün bu adın içinde bulduğu yetkinlik(ler)


def collect(dataset: Path) -> dict[str, Candidate]:
    roles: dict[str, str] = {}
    with (dataset / "manifest.csv").open(encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            roles[row["cv_id"]] = row["target_role"]
    found: dict[str, Candidate] = {}
    for path in sorted((dataset / "gold").glob("*.json")):
        data = json.loads(path.read_text(encoding="utf-8"))
        cv_id = data.get("cv_id", path.stem)
        for item in data.get("skills", []):
            name = str(item.get("skill", ""))
            if not name.startswith("?"):
                continue
            clean = name[1:].strip()
            key = clean.casefold()
            cand = found.setdefault(key, Candidate(clean))
            if cv_id not in cand.cvs:
                cand.cvs.add(cv_id)
                cand.roles[roles.get(cv_id, "?")] += 1
    return found


def mark_matches(found: dict[str, Candidate]) -> None:
    """v1 sözlüğünün bu adın içinde bulduğu taksonomi yetkinlikleri (olası yanlış pozitif, ör. SQL Injection → SQL)."""
    try:
        from extraction.taxonomy import default_matcher
    except ImportError:  # pragma: no cover - ai paketi yoksa
        return
    try:
        matcher = default_matcher()
    except FileNotFoundError:
        return
    for cand in found.values():
        mentions = matcher.mentions(cand.name, "en") or matcher.mentions(cand.name, "tr")
        if mentions:
            cand.matched_as = ", ".join(sorted({m.skill.canonical_name for m in mentions}))


def report(found: dict[str, Candidate], total_cvs: int) -> str:
    items = sorted(found.values(), key=lambda c: (-len(c.cvs), c.name.casefold()))
    lines = [
        "# Taksonomiye eklenmesi önerilen yetkinlikler (T-019 → T-017)",
        "",
        "<!-- Üretildi: python ai/eval/scripts/taksonomi_onerileri.py --out ai/eval/taksonomi-onerileri.md -->",
        "",
        f"Gold etiketlerinde (50 sentetik CV, {total_cvs} dosya) listede olmayan `?` işaretli **{len(items)}** ad var.",
        "Bunlar uyum puanına girmiyor; taksonomi içi F1 (0,94) ile tüm F1 (0,90) arasındaki farkın kaynağı da bunlar.",
        "",
        "Karar Ataberk'te (taksonomi sahibi). Öneri: en az 2 CV'de geçen ve ilanlarda da aranan adlar eklensin.",
        "",
        '"v1\'in bulduğu" sütunu, bugünkü sözlüğün bu adın içinde bulduğu başka bir yetkinliktir (ör. "SQL Injection" '
        "→ SQL). Bunlar olası yanlış pozitiftir: CV'de sadece bu ad geçiyorsa v1 o yetkinliği de bulunmuş sayar. Ad "
        "taksonomiye eklenirse en uzun eşleşme kuralıyla bu da düzelir.",
        "Sentetik CV'ler belirli pozisyonlar için yazıldığından sayılar gerçek talebi göstermez; ilan verisiyle "
        "(`role_skill_stats`) karşılaştırılmalı.",
        "",
        "| Ad | CV | Pozisyonlar | v1'in bulduğu |",
        "|---|---|---|---|",
    ]
    for c in items:
        roles = ", ".join(f"{r} ({n})" if n > 1 else r for r, n in sorted(c.roles.items()))
        lines.append(f"| {c.name} | {len(c.cvs)} | {roles} | {c.matched_as or '—'} |")
    by_role: dict[str, int] = defaultdict(int)
    for c in items:
        for r in c.roles:
            by_role[r] += 1
    lines += ["", "## Pozisyona göre", "", "| Pozisyon | Listede olmayan farklı ad |", "|---|---|"]
    lines += [f"| {r} | {n} |" for r, n in sorted(by_role.items(), key=lambda x: (-x[1], x[0]))]
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    use_utf8_stdout()
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0] if __doc__ else None)
    ap.add_argument("--dataset", type=Path, default=DATASET)
    ap.add_argument("--out", type=Path, help="Markdown çıktı (yoksa ekrana)")
    args = ap.parse_args(argv)
    found = collect(args.dataset)
    mark_matches(found)
    text = report(found, len(list((args.dataset / "gold").glob("*.json"))))
    if args.out:
        args.out.write_text(text, encoding="utf-8")
    else:
        print(text, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
