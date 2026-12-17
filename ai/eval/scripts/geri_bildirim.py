"""Kullanıcı geri bildirimlerini inceleme (T-086): düşük puanlı analizler neyi ortak paylaşıyor?

Girdi, production veritabanından `ai/eval/feedback/export.sql` ile alınan JSON satırlarıdır (her satır bir geri
bildirim + analizin yetkinlikleri ve önerileri; CV metni, kullanıcı veya analiz kimliği yoktur). Çıktı Markdown
rapordur: puan dağılımı, pozisyon ve prompt sürümü kırılımı, düşük puanlı analizlerde sık geçen eksik yetkinlik /
kaynak / sağlayıcı, düşük puanlı analizlerin özeti ve yorumları.

    python eval/scripts/geri_bildirim.py eval/feedback/veri/feedback.jsonl --out eval/feedback/veri/rapor.md

Yorumlar serbest metindir ve kişisel veri içerebilir: rapora yazılmadan önce maskelenir (pii.mask_posting: ad,
e-posta, telefon, TCKN, IBAN). Girdi ve rapor yine de commit'lenmez (`eval/feedback/veri/` .gitignore'da).
"""

from __future__ import annotations

import argparse
import json
import sys
from collections import Counter, defaultdict
from collections.abc import Callable, Iterable
from dataclasses import dataclass
from pathlib import Path
from statistics import mean
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

from _common import use_utf8_stdout  # noqa: E402

LOW = 2  # ≤ 2: düşük puan
HIGH = 4  # ≥ 4: yüksek puan
MIN_COUNT = 3  # sinyal tablolarında en az bu kadar analizde geçen
TOP = 10
MAX_COMMENT = 300


@dataclass
class Item:
    rating: int
    comment: str
    role: str
    prompt: str
    error: str | None
    match_score: float | None
    present: list[dict[str, Any]]
    unverified: list[dict[str, Any]]
    missing: list[dict[str, Any]]
    recommendations: list[dict[str, Any]]


def parse(lines: Iterable[str]) -> list[Item]:
    items = []
    for n, line in enumerate(lines, 1):
        if not line.strip():
            continue
        r = json.loads(line)
        rating = r.get("rating")
        if rating not in (1, 2, 3, 4, 5):
            raise ValueError(f"satır {n}: rating 1–5 olmalı ({rating!r})")
        items.append(
            Item(
                rating=rating,
                comment=(r.get("comment") or "").strip(),
                role=r.get("role") or "?",
                prompt=f"{r.get('model') or '?'} / {r.get('prompt_version') or '?'}",
                error=r.get("error_code"),
                match_score=None if r.get("match_score") is None else float(r["match_score"]),
                present=r.get("present") or [],
                unverified=r.get("unverified") or [],
                missing=r.get("missing") or [],
                recommendations=r.get("recommendations") or [],
            )
        )
    return items


def _fmt(x: float | None, digits: int = 2) -> str:
    return "–" if x is None else f"{x:.{digits}f}".replace(".", ",")


def _mean(xs: Iterable[float]) -> float | None:
    xs = list(xs)
    return mean(xs) if xs else None


def _group_table(items: list[Item], label: str, key: Callable[[Item], str]) -> list[str]:
    groups: dict[str, list[int]] = defaultdict(list)
    for it in items:
        groups[key(it)].append(it.rating)
    lines = [f"| {label} | Geri bildirim | Ortalama | ≤ {LOW} |", "|---|---|---|---|"]
    for g, rs in sorted(groups.items(), key=lambda kv: (_mean(kv[1]) or 0, kv[0])):
        lines.append(f"| {g} | {len(rs)} | {_fmt(_mean(rs))} | {sum(r <= LOW for r in rs)} |")
    return lines


def _signal_table(items: list[Item], label: str, values: Callable[[Item], set[str]]) -> list[str]:
    """Bir değerin geçtiği analizlerde düşük puan oranı; genel orandan yüksek olanlar önce."""
    low_total = sum(it.rating <= LOW for it in items)
    base = low_total / len(items) if items else 0.0
    seen: Counter[str] = Counter()
    low: Counter[str] = Counter()
    ratings: dict[str, list[int]] = defaultdict(list)
    for it in items:
        for v in values(it):
            seen[v] += 1
            low[v] += it.rating <= LOW
            ratings[v].append(it.rating)
    rows = [(v, seen[v], low[v] / seen[v], _mean(ratings[v])) for v in seen if seen[v] >= MIN_COUNT]
    rows.sort(key=lambda r: (-r[2], -r[1], r[0]))
    lines = [
        f"| {label} | Analiz | Düşük puan oranı (genel %{round(100 * base)}) | Ort. puan |",
        "|---|---|---|---|",
    ]
    lines += [f"| {v} | {n} | %{round(100 * rate)} | {_fmt(avg)} |" for v, n, rate, avg in rows[:TOP]]
    if not rows:
        lines.append(f"| (en az {MIN_COUNT} analizde geçen yok) | | | |")
    return lines


def _summary(it: Item) -> str:
    missing = ", ".join(m["skill"] for m in sorted(it.missing, key=lambda m: m.get("priority") or 99)[:5])
    resources = "; ".join(
        f"{r.get('title', '?')} ({r.get('provider') or '?'}, {r.get('language') or '?'})"
        for r in it.recommendations[:4]
    )
    return (
        f"uyum {_fmt(it.match_score, 0)} · bulunan {len(it.present)} (+{len(it.unverified)} doğrulanmamış) · "
        f"eksik: {missing or '—'} · kaynaklar: {resources or '—'}"
    )


def report(items: list[Item], masker: Callable[[str], str]) -> str:
    if not items:
        return "Geri bildirim yok.\n"
    ratings = [it.rating for it in items]
    dist = Counter(ratings)
    ok = [it for it in items if it.error is None]
    low = [it for it in ok if it.rating <= LOW]
    high = [it for it in ok if it.rating >= HIGH]
    out = [
        "# Geri bildirim incelemesi (T-086)",
        "",
        f"Geri bildirim: {len(items)} · ortalama puan **{_fmt(_mean(ratings))}** · ≤ {LOW}: "
        f"{sum(r <= LOW for r in ratings)} · ≥ {HIGH}: {sum(r >= HIGH for r in ratings)} · hatayla biten analiz: "
        f"{len(items) - len(ok)}",
        "",
        "| Puan | " + " | ".join(str(p) for p in range(1, 6)) + " |",
        "|---|" + "---|" * 5,
        "| Adet | " + " | ".join(str(dist[p]) for p in range(1, 6)) + " |",
        "",
        "## Kırılımlar",
        "",
        *_group_table(items, "Pozisyon", lambda it: it.role),
        "",
        *_group_table(items, "Model / prompt", lambda it: it.prompt),
        "",
        # `-yedek`: o adımın LLM'i sonuç üretemedi (ai/pipeline prompt_version). Yedek sonuçların puanı düşükse sebep
        # prompt değil, LLM'in düşmesi veya süre: önce işçi logu ve süre bütçesine bakılır (T-056).
        *_group_table(items, "LLM yolu", _llm_path),
        "",
        *_group_table(items, "Hata kodu", lambda it: it.error or "(başarılı)"),
        "",
        "## Düşük ve yüksek puanlı analizler (başarılı olanlar)",
        "",
        f"| Ölçüt | ≤ {LOW} ({len(low)}) | ≥ {HIGH} ({len(high)}) |",
        "|---|---|---|",
        f"| Ort. uyum puanı | {_fmt(_mean(i.match_score for i in low if i.match_score is not None), 1)} | "
        f"{_fmt(_mean(i.match_score for i in high if i.match_score is not None), 1)} |",
        f"| Ort. bulunan yetkinlik | {_fmt(_mean(len(i.present) for i in low), 1)} | "
        f"{_fmt(_mean(len(i.present) for i in high), 1)} |",
        f"| Ort. doğrulanmamış yetkinlik | {_fmt(_mean(len(i.unverified) for i in low), 1)} | "
        f"{_fmt(_mean(len(i.unverified) for i in high), 1)} |",
        f"| Ort. eksik yetkinlik | {_fmt(_mean(len(i.missing) for i in low), 1)} | "
        f"{_fmt(_mean(len(i.missing) for i in high), 1)} |",
        f"| Ort. öneri | {_fmt(_mean(len(i.recommendations) for i in low), 1)} | "
        f"{_fmt(_mean(len(i.recommendations) for i in high), 1)} |",
        "",
        "## Düşük puanla birlikte sık geçenler",
        "",
        "Bir değerin geçtiği analizlerde düşük puan oranı genel orandan belirgin yüksekse önce ona bakılır (eşik veya "
        "prompt ayarı adayı). Az analizde oran yanıltıcıdır: sayıya da bakın.",
        "",
        *_signal_table(ok, "Eksik yetkinlik", lambda it: {m["skill"] for m in it.missing}),
        "",
        *_signal_table(ok, "Önerilen kaynak", lambda it: {r.get("title", "?") for r in it.recommendations}),
        "",
        *_signal_table(ok, "Kaynak sağlayıcısı", lambda it: {r.get("provider") or "?" for r in it.recommendations}),
        "",
        *_signal_table(ok, "Bulunan yetkinlik", lambda it: {p["skill"] for p in it.present}),
        "",
        f"## Düşük puanlı analizler (≤ {LOW})",
        "",
        "Yorumlar maskelenmiştir; yine de bu raporu commit'lemeyin.",
        "",
    ]
    for n, it in enumerate(sorted((i for i in items if i.rating <= LOW), key=lambda i: (i.rating, i.role)), 1):
        comment = masker(it.comment)[:MAX_COMMENT].replace("\n", " ") if it.comment else "—"
        out.append(f"{n}. **{it.rating}** · {it.role} · {it.prompt}{' · hata ' + it.error if it.error else ''}")
        out.append(f"   - {_summary(it)}")
        out.append(f"   - yorum: {comment}")
    return "\n".join(out) + "\n"


def _llm_path(it: Item) -> str:
    """Analiz LLM'le mi, yedek yolla mı (v1 sözlük / kurallı öneri) üretildi; `prompt_version`'daki `-yedek`ten."""
    steps = [part.split(":", 1)[0] for part in it.prompt.split(" / ", 1)[-1].split(",") if part.endswith("-yedek")]
    return "yedek: " + ", ".join(steps) if steps else "LLM"


def _default_masker() -> Callable[[str], str]:
    from pii import mask_posting  # noqa: PLC0415 (ai/ PYTHONPATH'te olmalı)

    return lambda text: mask_posting(text, "tr")


def main(argv: list[str] | None = None) -> int:
    use_utf8_stdout()
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("export", type=Path, help="export.sql çıktısı (JSON satırları)")
    parser.add_argument("--out", type=Path, help="yazılacak Markdown; verilmezse ekrana")
    args = parser.parse_args(argv)
    items = parse(args.export.read_text(encoding="utf-8").splitlines())
    text = report(items, _default_masker())
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(text, encoding="utf-8")
        print(f"{len(items)} geri bildirim → {args.out}")
    else:
        print(text, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
