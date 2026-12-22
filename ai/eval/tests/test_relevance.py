"""relevance.py: form üretimi (sözleşme örneğiyle) ve puanlama."""

from __future__ import annotations

import csv
import json
import math
import sys
from pathlib import Path

import pytest

EVAL_DIR = Path(__file__).resolve().parent.parent
REPO = EVAL_DIR.parent.parent
sys.path.insert(0, str(EVAL_DIR / "scripts"))

import relevance as rel  # noqa: E402

EXAMPLE = REPO / "contracts" / "examples" / "analysis_result.example.json"


def make_form(tmp_path: Path) -> Path:
    src = tmp_path / "syn-004.json"
    src.write_text(EXAMPLE.read_text(encoding="utf-8"), encoding="utf-8")
    out = tmp_path / "form.csv"
    assert rel.write_form([src], out) == 2  # örnekte 2 eksik yetkinlik, birer kaynak
    return out


def fill(form: Path, dest: Path, scores: list[str], notes: tuple[str, ...] = ()) -> Path:
    with form.open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f, delimiter=";"))
    for row, score, note in zip(rows, scores, list(notes) + [""] * len(rows), strict=False):
        row["puan"], row["not"] = score, note
    with dest.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=rel.FIELDS, delimiter=";")
        w.writeheader()
        w.writerows(rows)
    return dest


def test_form_has_one_row_per_resource_from_contract_example(tmp_path: Path) -> None:
    out = make_form(tmp_path)
    raw = out.read_bytes()
    assert raw.startswith(b"\xef\xbb\xbf")  # Excel Türkçe karakterleri doğru açsın
    rows = list(csv.DictReader(raw.decode("utf-8-sig").splitlines(), delimiter=";"))
    assert [r["eksik_yetkinlik"] for r in rows] == ["Docker", "PostgreSQL"]
    assert rows[0]["cv_id"] == "syn-004" and rows[0]["pozisyon"] == "Backend Developer"
    assert rows[0]["ilan_orani"] == "%75" and rows[0]["ucretsiz"] == "evet"
    assert rows[0]["cvdeki_yetkinlikler"] == "Python, SQL, Git"
    assert all(r["puan"] == "" for r in rows)


def test_form_rejects_unfinished_analysis(tmp_path: Path) -> None:
    data = json.loads(EXAMPLE.read_text(encoding="utf-8"))
    data["status"] = "failed"
    with pytest.raises(ValueError, match="tamamlanmamış"):
        rel.form_rows({"syn-004": data})


def test_score_means_targets_and_low_list(tmp_path: Path) -> None:
    form = make_form(tmp_path)
    sheets = [
        fill(form, tmp_path / "form-burak.csv", ["5", "3"], ("", "seviye yüksek")),
        fill(form, tmp_path / "form-ataberk.csv", ["4", "3"]),
        fill(form, tmp_path / "form-anil.csv", ["5", "2"]),
    ]
    out = rel.score(sheets)
    assert "Değerlendirici: 3 (burak, ataberk, anil) · öneri: 2 · puanlanan: 2 · CV: 1" in out
    # öneri ortalamaları 4,67 ve 2,67 → genel 3,67
    assert "| **3,67** | ≥ 4,0 |" in out
    assert "| Ortalaması ≥ 4 olan öneri | %50 | — |" in out
    assert "| burak | 2 | 4,00 |" in out
    assert "| 2 | syn-004 | PostgreSQL |" in out and "seviye yüksek" in out


def test_score_rejects_bad_value_and_mismatched_forms(tmp_path: Path) -> None:
    form = make_form(tmp_path)
    with pytest.raises(ValueError, match="1–5"):
        rel.read_sheet(fill(form, tmp_path / "form-x.csv", ["6", "3"]))
    a = fill(form, tmp_path / "form-a.csv", ["5", "3"])
    other = tmp_path / "other"
    other.mkdir()
    data = json.loads(EXAMPLE.read_text(encoding="utf-8"))
    data["missing_skills"][0]["resources"][0]["url"] = "https://example.com/baska"
    (other / "syn-004.json").write_text(json.dumps(data), encoding="utf-8")
    rel.write_form([other / "syn-004.json"], other / "form.csv")
    b = fill(other / "form.csv", tmp_path / "form-b.csv", ["5", "3"])
    with pytest.raises(ValueError, match="aynı değil"):
        rel.score([a, b])


def test_krippendorff_interval() -> None:
    assert rel.krippendorff_interval([[5, 5, 5], [1, 1, 1]]) == pytest.approx(1.0)
    assert rel.krippendorff_interval([[1, 5], [5, 1]]) < 0
    assert math.isnan(rel.krippendorff_interval([[3]]))


def test_selected_cvs_cover_ten_roles_and_both_languages() -> None:
    manifest = {r["cv_id"]: r for r in csv.DictReader((EVAL_DIR / "dataset" / "manifest.csv").open(encoding="utf-8"))}
    chosen = [manifest[c] for c in rel.SELECTED]
    assert len({r["target_role"] for r in chosen}) == 10
    assert sorted(r["language"] for r in chosen).count("tr") == 5
    assert all(r["scanned"] == "false" for r in chosen)


# --- topla (prova ortamından sonuç toplama) --------------------------------------------------------------------


def _fake_api(roles: dict[str, str]) -> tuple[object, list[object]]:
    """test_duman_testi'nin sahte API'si; /roles seçilen 10 pozisyonu döndürür."""
    import test_duman_testi as td  # noqa: PLC0415 (aynı klasördeki test yardımcısı)

    api = td.FakeApi()
    base = td.handler_for(api)
    slugs = sorted(set(roles.values()))

    class Handler(base):  # type: ignore[misc, valid-type]
        def do_GET(self) -> None:  # noqa: N802
            if self.path.removeprefix("/api/v1") == "/roles":
                body = [{"id": i, "slug": s, "name": s, "description": ""} for i, s in enumerate(slugs, 1)]
                self.reply(200, body)
                return
            super().do_GET()

    return api, [Handler]


def test_collect_writes_one_result_per_cv_and_deletes_every_account(tmp_path: Path) -> None:
    import threading  # noqa: PLC0415
    from http.server import ThreadingHTTPServer  # noqa: PLC0415

    roles = rel.selected_roles()
    api, (handler,) = _fake_api(roles)
    server = ThreadingHTTPServer(("127.0.0.1", 0), handler)  # type: ignore[arg-type]
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        base = f"http://127.0.0.1:{server.server_address[1]}"
        failures = rel.collect(base, tmp_path / "sonuclar", only=["syn-004", "syn-019"], sleep=lambda _: None)
    finally:
        server.shutdown()
    assert failures == 0
    written = sorted(p.name for p in (tmp_path / "sonuclar").iterdir())
    assert written == ["syn-004.json", "syn-019.json"]
    assert json.loads((tmp_path / "sonuclar" / "syn-004.json").read_text(encoding="utf-8"))["status"] == "done"
    assert api.users == {}  # type: ignore[attr-defined]  # her CV'nin geçici hesabı silindi


def test_collect_refuses_production(tmp_path: Path) -> None:
    with pytest.raises(SystemExit, match="Production"):
        rel.collect("https://api.cvnebakalim.com", tmp_path)


def test_selected_roles_come_from_manifest() -> None:
    roles = rel.selected_roles()
    assert list(roles) == list(rel.SELECTED)
    assert roles["syn-004"] == "backend-developer" and roles["syn-052"] == "game-developer"
