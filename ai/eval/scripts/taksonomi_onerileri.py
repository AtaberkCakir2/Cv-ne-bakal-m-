"""Taksonomiye eklenmesi önerilen yetkinlikler (T-019 → T-017): gold'da `?` ile işaretli, listede olmayan adlar.

Etiketleme kılavuzuna göre listede olmayan yetkinlik `?Ad` olarak yazılır. Bu adlar hattın taksonomi içi
ölçümüne girmez ve uyum puanına katkı vermez (eşleştirme sadece taksonomideki yetkinlikleri ağırlıklandırır).
Betik gold etiketlerinden bu adları sayar, hangi pozisyonların CV'lerinde geçtiğini ve bugünkü sözlüğün (v1)
adı başka bir yetkinliğe eşleyip eşlemediğini gösterir. Çıktı, taksonomi sahibine (Ataberk) karar için verilir.

    python eval/scripts/taksonomi_onerileri.py --out eval/taksonomi-onerileri.md \
        --results eval/results/2026-12-17-sabit-tarih.jsonl

`--results` verilirse ikinci bölüm eklenir: taksonomideki yetkinliklerde eş anlamlı kaynaklı hatalar. Sözlüğün
(v1) bulup gold'da olmayan yetkinlikler, CV'de hangi yazımla eşleştikleriyle (ör. "UI tests" → UI/UX Tasarım);
ve gold'da olup hattın bulamadığı taksonomi yetkinlikleri (eş anlamlı eksiği adayı).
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


@dataclass
class SynonymIssue:
    skill: str
    cvs: set[str] = field(default_factory=set)
    forms: Counter[str] = field(default_factory=Counter)  # CV'de eşleşen yazım (yanlış pozitifte)


def spec_text(dataset: Path, cv_id: str) -> tuple[str, str]:
    """Sentetik CV tanımının metni (ad ve iletişim satırları hariç) ve dili."""
    spec = json.loads((dataset / "cv_specs" / f"{cv_id}.json").read_text(encoding="utf-8"))
    parts: list[str] = []

    def walk(x: object) -> None:
        if isinstance(x, str):
            parts.append(x)
        elif isinstance(x, list):
            for i in x:
                walk(i)
        elif isinstance(x, dict):
            for k, v in x.items():
                if k not in ("name", "contact"):
                    walk(v)

    walk({k: spec.get(k) for k in ("header", "main", "sidebar")})
    return "\n".join(parts), str(spec.get("language", "tr"))


def synonym_issues(
    dataset: Path, records: list[dict[str, object]], matcher: object
) -> tuple[list[SynonymIssue], list[SynonymIssue]]:
    """(sözlüğün fazla bulduğu, hattın kaçırdığı) taksonomi yetkinlikleri; `?` adlar hariç."""
    extra: dict[str, SynonymIssue] = {}
    missed: dict[str, SynonymIssue] = {}
    for rec in records:
        cv_id = str(rec["cv_id"])
        gold_path = dataset / "gold" / f"{cv_id}.json"
        if not gold_path.is_file():
            continue
        gold = {
            str(g["skill"]).casefold(): str(g["skill"])
            for g in json.loads(gold_path.read_text(encoding="utf-8")).get("skills", [])
            if not str(g["skill"]).startswith("?")
        }
        skills = rec.get("skills") or []
        assert isinstance(skills, list)
        pred = {str(p["skill"]).casefold(): p for p in skills if p.get("verified", True)}
        for key, name in gold.items():
            if key not in pred:
                missed.setdefault(key, SynonymIssue(name)).cvs.add(cv_id)
        wrong = {k: p for k, p in pred.items() if k not in gold and p.get("source") in ("v1", "both")}
        if not wrong:
            continue
        text, lang = spec_text(dataset, cv_id)
        for m in matcher.mentions(text, lang):  # type: ignore[attr-defined]
            key = m.skill.canonical_name.casefold()
            if key in wrong:
                issue = extra.setdefault(key, SynonymIssue(m.skill.canonical_name))
                if cv_id not in issue.cvs:
                    issue.cvs.add(cv_id)
                    issue.forms[text[m.start : m.end]] += 1

    def order(items: dict[str, SynonymIssue]) -> list[SynonymIssue]:
        return sorted(items.values(), key=lambda i: (-len(i.cvs), i.skill.casefold()))

    return order(extra), order(missed)


def synonym_report(extra: list[SynonymIssue], missed: list[SynonymIssue], source: str, top: int = 20) -> str:
    lines = [
        "",
        "## Eş anlamlı kaynaklı hatalar (taksonomideki yetkinlikler)",
        "",
        f"Kaynak: `{source}`. Sözlüğün (v1) bulduğu ama gold'da olmayan yetkinlikler ve CV'de eşleşen yazım. Yazım "
        'yetkinliği değil başka bir şeyi anlatıyorsa (ör. "UI tests", iş unvanındaki "DevOps") o eş anlamlı '
        "daraltılmalı veya bağlam şartı konmalı. Gold'un kendisi de hatalı olabilir (T-019 kontrolü sürüyor).",
        "",
        "| Yetkinlik | CV | Eşleşen yazım |",
        "|---|---|---|",
    ]
    for i in extra[:top]:
        forms = ", ".join(f'"{f}"' + (f" ({n})" if n > 1 else "") for f, n in i.forms.most_common())
        lines.append(f"| {i.skill} | {len(i.cvs)} | {forms or '—'} |")
    lines += [
        "",
        "Hattın kaçırdığı taksonomi yetkinlikleri (eş anlamlı eksiği adayı; CV'deki yazım elle bakılır, ör. "
        '"Node.js (Express)" → Express.js, "istatistiksel" → İstatistik, "app performance" → Performans '
        "Optimizasyonu):",
        "",
        "| Yetkinlik | CV | CV'ler |",
        "|---|---|---|",
    ]
    for i in missed[:top]:
        lines.append(f"| {i.skill} | {len(i.cvs)} | {', '.join(sorted(i.cvs))} |")
    return "\n".join(lines) + "\n"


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
    ap.add_argument("--results", type=Path, help="evaluate.py sonucu (.jsonl); eş anlamlı hataları bölümü için")
    args = ap.parse_args(argv)
    found = collect(args.dataset)
    mark_matches(found)
    text = report(found, len(list((args.dataset / "gold").glob("*.json"))))
    if args.results:
        from extraction.taxonomy import default_matcher

        records = [json.loads(line) for line in args.results.read_text(encoding="utf-8").splitlines() if line]
        extra, missed = synonym_issues(args.dataset, records, default_matcher())
        source = args.results.as_posix().split("ai/", 1)[-1]
        text += synonym_report(extra, missed, source)
    if args.out:
        args.out.write_text(text, encoding="utf-8")
    else:
        print(text, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
