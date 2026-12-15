"""Gold kontrolü için yardımcı liste (T-019, karar #43).

Kontrol eden kişi CV'yi baştan okur (README → Kontrol); bu liste sadece nereye özellikle bakılacağını gösterir:
modelin son ölçümde gold'dan farklı bulduğu yetkinlikleri ve CV'de geçtikleri satırları. Kontrolün yerine geçmez:
modelin de gold'un da kaçırdığı yetkinlik listede çıkmaz.

    python eval/scripts/kontrol_listesi.py syn-004 syn-016 --tag 2026-12-05-llama3.1-8b-v3-ocr

CV metni sentetik CV tanımından (`dataset/cv_specs`) okunur; başlıktaki ad ve iletişim satırları yazılmaz.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections.abc import Iterator
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

from _common import DEFAULT_DATASET, use_utf8_stdout  # noqa: E402
from evaluate import RESULTS, key, load_gold  # noqa: E402

MAX_LINES = 3
MAX_LINE = 160


def cv_lines(spec: dict[str, Any]) -> Iterator[str]:
    """CV tanımının metin satırları, bölüm adıyla (`Staj › ...`). Başlık (ad, iletişim) alınmaz."""
    for section in spec.get("sidebar", []) + spec.get("main", []):
        title = section.get("title", "")
        for text in section.get("text", []):
            yield f"{title} › {text}"
        for entry in section.get("items", []):
            head = " · ".join(x for x in (entry.get("heading"), entry.get("meta")) if x)
            if head:
                yield f"{title} › {head}"
            for text in entry.get("text", []) + entry.get("bullets", []):
                yield f"{title} › {head} › {text}" if head else f"{title} › {text}"
        for entry in section.get("list", []):
            yield f"{title} › {entry}"


def where(name: str, lines: list[str], matcher: Any = None) -> list[str]:
    """Adın (gold'daki ? işareti olmadan) geçtiği satırlar; kelime sınırıyla, büyük/küçük harf farkı yok sayılır.
    Adıyla geçmiyorsa taksonomideki eş anlamlılarıyla aranır (ör. "k8s" → Kubernetes)."""
    pattern = re.compile(rf"(?<![\w#+.]){re.escape(name.removeprefix('?').strip())}(?![\w#+])", re.IGNORECASE)
    hits = [line for line in lines if pattern.search(line)]
    if not hits and matcher is not None:
        hits = [line for line in lines if any(key(m.skill.canonical_name) == key(name) for m in matcher.mentions(line))]
    return [line if len(line) <= MAX_LINE else line[: MAX_LINE - 1] + "…" for line in hits][:MAX_LINES]


def _quote(found: list[str]) -> str:
    return "<br>".join(f"`{f.replace('`', '')}`" for f in found) if found else "— (adıyla geçmiyor)"


def sheet(
    cv_id: str, gold: dict[str, Any], pred: list[dict[str, Any]], spec: dict[str, Any], matcher: Any = None
) -> str:
    lines = list(cv_lines(spec))
    g = {key(s["skill"]): s for s in gold["skills"]}
    p = {key(s["skill"]): s for s in pred}
    only_model = sorted(p.keys() - g.keys())
    only_gold = sorted(g.keys() - p.keys())
    level = sorted(k for k in g.keys() & p.keys() if g[k]["level"] != p[k]["level"])
    meta = f"{spec['language']}, {spec['layout']}, {'taranmış' if spec['scanned'] else 'metinli'}, {spec['experience']}"
    out = [
        f"## {cv_id} ({meta})",
        "",
        f"PDF: `dataset/synthetic/{cv_id}.pdf` · gold: `dataset/gold/{cv_id}.json` ({len(g)} yetkinlik, hakem "
        f"{gold.get('adjudicator')})",
        "",
        f"**Model buldu, gold'da yok ({len(only_model)}):** gold'a eklenmeli mi? (kılavuz: CV'de açıkça geçiyor mu?)",
        "",
        "| Yetkinlik | CV'de geçtiği yer |",
        "|---|---|",
        *[f"| {p[k]['skill']} | {_quote(where(p[k]['skill'], lines, matcher))} |" for k in only_model],
        "",
        f"**Gold'da var, model bulmadı ({len(only_gold)}):** CV'de gerçekten var mı, yoksa gold'dan silinmeli mi?",
        "",
        "| Yetkinlik | CV'de geçtiği yer |",
        "|---|---|",
        *[f"| {g[k]['skill']} | {_quote(where(g[k]['skill'], lines, matcher))} |" for k in only_gold],
        "",
        f"**Seviyesi farklı ({len(level)}):** hangisi kılavuzdaki seviye tablosuna uyuyor?",
        "",
        "| Yetkinlik | Gold | Model | CV'de geçtiği yer |",
        "|---|---|---|---|",
        *[
            f"| {g[k]['skill']} | {g[k]['level']} | {p[k]['level']} | {_quote(where(g[k]['skill'], lines, matcher))} |"
            for k in level
        ],
        "",
    ]
    return "\n".join(out)


def main(argv: list[str] | None = None) -> int:
    use_utf8_stdout()
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("cv_ids", nargs="+")
    parser.add_argument("--tag", required=True, help="eval/results/<tag>.jsonl")
    parser.add_argument("--dataset", type=Path, default=DEFAULT_DATASET)
    parser.add_argument("--out", type=Path, help="yazılacak dosya; verilmezse ekrana")
    args = parser.parse_args(argv)
    records = {
        r["cv_id"]: r
        for r in (json.loads(x) for x in (RESULTS / f"{args.tag}.jsonl").read_text(encoding="utf-8").splitlines())
    }
    gold = load_gold(args.dataset)
    from extraction.taxonomy import default_matcher  # noqa: PLC0415 (ai/ PYTHONPATH'te olmalı)

    matcher = default_matcher()
    parts = [
        f"# Gold kontrol listesi (T-019)\n\nModel çıktısı: `eval/results/{args.tag}.jsonl`. Kontrol adımları: "
        "`ai/eval/README.md` → Kontrol. Liste sadece model ile gold'un ayrıldığı yerleri gösterir; CV'yi baştan oku.\n"
    ]
    for cv_id in args.cv_ids:
        spec = json.loads((args.dataset / "cv_specs" / f"{cv_id}.json").read_text(encoding="utf-8"))
        parts.append(sheet(cv_id, gold[cv_id], records[cv_id]["skills"], spec, matcher))
    text = "\n".join(parts)
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(text, encoding="utf-8")
        print(f"{len(args.cv_ids)} CV → {args.out}")
    else:
        print(text, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
