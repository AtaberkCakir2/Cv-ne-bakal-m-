"""Beta ölçüm betiği (T-082): SUS puanlama, güven aralığı, gözlem kaydı özeti. Veriler sahtedir."""

import importlib.util
import sys
from pathlib import Path
from typing import Any

import pytest

BETIK = Path(__file__).resolve().parents[1] / "scripts" / "beta_olcum.py"


@pytest.fixture(scope="module")
def b() -> Any:
    spec = importlib.util.spec_from_file_location("beta_olcum", BETIK)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    sys.modules["beta_olcum"] = module  # dataclass, modülü sys.modules'te arar
    spec.loader.exec_module(module)
    return module


def test_sus_puani_brooke(b: Any) -> None:
    assert b.sus_puani([5, 1] * 5) == 100.0
    assert b.sus_puani([1, 5] * 5) == 0.0
    assert b.sus_puani([3] * 10) == 50.0
    assert b.sus_puani([4, 2, 4, 2, 4, 2, 4, 2, 4, 2]) == 75.0


def test_eksik_madde_puanlanmaz(b: Any) -> None:
    assert b.sus_puani([3] * 9 + [None]) is None
    assert b.sus_puani([3] * 9) is None


@pytest.mark.parametrize(
    ("deger", "beklenen"),
    [("4", 4), (" 2 = Katılmıyorum", 2), ("", None), ("6", None), ("10", None), ("abc", None)],
)
def test_cevap(b: Any, deger: str, beklenen: int | None) -> None:
    assert b.cevap(deger) == beklenen


def test_sus_ozeti_guven_araligi(b: Any) -> None:
    ozet = b.sus_ozeti([70.0, 80.0, 90.0, None])
    assert (ozet.n, ozet.eksik) == (3, 1)
    assert ozet.ortalama == pytest.approx(80.0)
    # sd = 10, t(2) = 4.303 → yarı genişlik 4.303 * 10 / √3
    assert ozet.alt == pytest.approx(80 - 24.844, abs=0.01)
    assert ozet.ust == pytest.approx(80 + 24.844, abs=0.01)


def test_sus_ozeti_tek_ve_bos(b: Any) -> None:
    tek = b.sus_ozeti([72.5])
    assert (tek.n, tek.ortalama, tek.alt) == (1, 72.5, None)
    assert b.sus_ozeti([None]).ortalama is None


def test_kabul_edilebilirlik(b: Any) -> None:
    assert b.kabul_edilebilirlik(70) == "kabul edilebilir"
    assert b.kabul_edilebilirlik(69.9) == "sınırda"
    assert b.kabul_edilebilirlik(49.9) == "kabul edilemez"


def test_sus_sutunlari_metinden_ve_koddan(b: Any) -> None:
    metinli = [f"{i}. {m}." for i, m in enumerate(b.SUS_MADDELERI, start=1)]
    assert b.sus_sutunlari(["Zaman damgası", *metinli]) == metinli
    kodlu = [f"S{i}" for i in range(1, 11)]
    assert b.sus_sutunlari(kodlu) == kodlu
    with pytest.raises(ValueError, match="SUS 10"):
        b.sus_sutunlari(kodlu[:9])


def test_gorev_ozetleri(b: Any) -> None:
    satirlar = []
    for kod, sonuc, sure in [("K-01", "Yardımsız tamamlandı", "40"), ("K-02", "Yardımla tamamlandı", "60,5"),
                             ("K-03", "Tamamlanamadı", "")]:  # fmt: skip
        satir = {"Katılımcı kodu": kod}
        for g in range(1, 7):
            satir[f"G{g} sonucu"] = sonuc
            satir[f"G{g} süresi (sn)"] = sure
        satir["G3 analiz bekleme süresi (sn)"] = "90"
        satirlar.append(satir)
    ozetler = b.gorev_ozetleri(satirlar)
    assert [o.gorev for o in ozetler] == ["G1", "G2", "G3", "G4", "G5", "G6", "G3 bekleme"]
    assert ozetler[0].sayilar == {"Yardımsız tamamlandı": 1, "Yardımla tamamlandı": 1, "Tamamlanamadı": 1}
    assert ozetler[2].medyan_sn == pytest.approx(50.25)
    assert ozetler[-1].medyan_sn == 90


def test_main_anket_ciktisi(b: Any, tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    csv_yolu = tmp_path / "anket.csv"
    basliklar = ",".join(f"S{i}" for i in range(1, 11))
    csv_yolu.write_text(f"﻿{basliklar}\n{','.join(['4', '2'] * 5)}\n{','.join(['3'] * 9)},\n", encoding="utf-8")
    assert b.main(["--anket", str(csv_yolu)]) == 0
    cikti = capsys.readouterr().out
    assert "1 geçerli anket (1 eksik maddeli" in cikti
    assert "ortalama 75.0" in cikti


def test_main_noktali_virgullu_csv(b: Any, tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    # Türkçe Excel'in "CSV" kaydı; madde metinlerinde virgül de var, ayraç yine noktalı virgül seçilmeli.
    csv_yolu = tmp_path / "gozlem.csv"
    basliklar = ["Katılımcı kodu"] + [f"G{g} sonucu" for g in range(1, 7)] + ["G1 süresi, saniye"]
    satir = ["K-01"] + ["Yardımsız tamamlandı"] * 5 + ["Tamamlanamadı", "75"]
    csv_yolu.write_text(";".join(basliklar) + "\n" + ";".join(satir) + "\n", encoding="utf-8-sig")
    assert b.main(["--gozlem", str(csv_yolu)]) == 0
    cikti = capsys.readouterr().out
    assert "G1: 1 / 0 / 0" in cikti and "75 sn" in cikti
    assert "G6: 0 / 0 / 1" in cikti


def test_main_secimsiz_hata(b: Any) -> None:
    with pytest.raises(SystemExit):
        b.main([])


def test_ek_soru_ozetleri(b: Any) -> None:
    satirlar = [
        {
            "Zaman damgası": "10:00",
            "S1": "4",
            "E1": "4 = Katılıyorum",
            "E3": "Evet",
            "Sınıfın": "2",
            "E5 En çok zorlandığın": "Yok",
        },
        {"Zaman damgası": "11:00", "S1": "3", "E1": "5", "E3": "Belki", "Sınıfın": "4", "E5 En çok zorlandığın": "Yok"},
        {"Zaman damgası": "12:00", "S1": "2", "E1": "", "E3": "Evet", "Sınıfın": "4", "E5 En çok zorlandığın": "Yok"},
    ]
    sutunlar = b.ozetlenecek_sutunlar(satirlar, ["S1"])
    # zaman damgası her satırda farklı, serbest metin (E5) hiç basılmaz
    assert sutunlar == ["E1", "E3", "Sınıfın"]
    ozetler = {o.soru: o for o in b.ek_soru_ozetleri(satirlar, sutunlar)}
    assert ozetler["E1"].n == 2
    assert ozetler["E1"].ortalama == pytest.approx(4.5)
    assert ozetler["E3"].ortalama is None
    assert ozetler["E3"].dagilim == {"Evet": 2, "Belki": 1}
    # 1–4 cevaplı bir soru ölçek sanılsa bile dağılımı da verilir
    assert ozetler["Sınıfın"].dagilim == {"4": 2, "2": 1}


def test_kucuk_grupta_soru_kaybolmaz(b: Any) -> None:
    satirlar = [{"E3": "Evet"}, {"E3": "Evet"}, {"E3": "Hayır"}]
    sutunlar = b.ozetlenecek_sutunlar(satirlar, [])
    tek = b.ek_soru_ozetleri(satirlar[2:], sutunlar)
    assert tek[0].dagilim == {"Hayır": 1} and tek[0].n == 1


def test_norm_turkce_buyuk_i(b: Any) -> None:
    assert b.grup_sutunu(["E7. Hangi özgeçmişi kullandın?"], "HANGİ ÖZGEÇMİŞ") == "E7. Hangi özgeçmişi kullandın?"


def test_main_cp1254_csv(b: Any, tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    csv_yolu = tmp_path / "anket.csv"
    basliklar = [f"S{i}" for i in range(1, 11)] + ["E4 Hangi platformu kullandın?"]
    satirlar = [["4", "2"] * 5 + ["Web"], ["4", "2"] * 5 + ["Web"]]
    csv_yolu.write_bytes(("\n".join(";".join(s) for s in [basliklar, *satirlar]) + "\n").encode("cp1254"))
    assert b.main(["--anket", str(csv_yolu)]) == 0
    assert "E4 Hangi platformu kullandın?: Web 2 (n=2)" in capsys.readouterr().out


def test_main_grup_bulunamazsa_hata(b: Any, tmp_path: Path) -> None:
    csv_yolu = tmp_path / "anket.csv"
    csv_yolu.write_text(",".join(f"S{i}" for i in range(1, 11)) + "\n" + ",".join(["3"] * 10) + "\n", encoding="utf-8")
    with pytest.raises(SystemExit):
        b.main(["--anket", str(csv_yolu), "--grup", "hangi özgeçmiş"])


def test_main_anket_grup(b: Any, tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    csv_yolu = tmp_path / "anket.csv"
    basliklar = [f"S{i}" for i in range(1, 11)] + ["Hangi özgeçmişi kullandınız?", "E1"]
    satirlar = [
        ["4", "2"] * 5 + ["Kendi özgeçmişim", "4"],
        ["5", "1"] * 5 + ["Verilen örnek özgeçmiş", "2"],
        ["3"] * 10 + ["Kendi özgeçmişim", "5"],
    ]
    metin = "\n".join(",".join(s) for s in [basliklar, *satirlar]) + "\n"
    csv_yolu.write_text(metin, encoding="utf-8")
    assert b.main(["--anket", str(csv_yolu), "--grup", "hangi özgeçmiş"]) == 0
    cikti = capsys.readouterr().out
    assert "3 geçerli anket" in cikti
    assert "E1: ortalama 3.67 / 5 · 2 1, 4 1, 5 1 (n=3)" in cikti
    assert "Kendi özgeçmişim 2, Verilen örnek özgeçmiş 1 (n=3)" in cikti
    assert "[Hangi özgeçmişi kullandınız?: Kendi özgeçmişim] 2 anket" in cikti
    assert "    E1: ortalama 4.50 / 5 · 4 1, 5 1 (n=2)" in cikti
    assert "[Hangi özgeçmişi kullandınız?: Verilen örnek özgeçmiş] 1 anket" in cikti
    assert cikti.count("Hangi özgeçmişi kullandınız?:") == 3  # alt gruplarda grup sütunu tekrar özetlenmez


def test_grup_sadece_anketle(b: Any) -> None:
    with pytest.raises(SystemExit):
        b.main(["--grup", "x", "--analiz", "2026-12-28", "2027-01-10"])
