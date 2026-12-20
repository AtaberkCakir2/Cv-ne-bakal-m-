"""Beta ölçümlerini hesaplar (T-082; docs/uat/beta-uat-plani.md §7 ve §8).

Kullanım (backend/ klasöründe):
    python scripts/beta_olcum.py --anket anket.csv --gozlem gozlem.csv
    python scripts/beta_olcum.py --analiz 2026-12-28 2027-01-10     (production veritabanı, DATABASE_URL)

- ``--anket``: anket formunun CSV dışa aktarımı. SUS maddeleri sütun adından bulunur: başlık ``S1``…``S10`` ya da
  plandaki madde metnini içeriyorsa. Cevaplar ``4`` veya ``4 = Katılıyorum`` biçiminde olabilir.
- ``--gozlem``: gözlemci kaydı formunun CSV'si (docs/uat/formlar.md, bölüm C). Görev sütunları "G1 … sonucu" ve
  "G1 … süresi" başlıklarından bulunur.
- ``--anket`` ile SUS dışındaki sorular da özetlenir: hep 1–5 cevaplı sütunlarda ortalama (plan §8 E1, E2; Ek 2
  Bölüm C), en çok 6 farklı cevabı olan sütunlarda dağılım (E3, "hangi özgeçmiş"). Zaman damgası, katılımcı kodu ve
  serbest metin gibi çok farklı cevaplı sütunlar atlanır.
- ``--grup METIN``: anket sonuçlarını başlığı bu metni içeren sütunun cevaplarına göre ayrıca verir (ör. Ek 2 A-5,
  "hangi özgeçmiş": kendi CV'si / örnek CV ayrı raporlanır).
- ``--analiz``: verilen tarihler arasında (bitiş günü dahil) oluşturulan analizlerde done / (done + failed).

CSV dosyaları kişisel veri içermemeli (anket anonim, gözlem kaydında sadece katılımcı kodu); betik dosyaya
hiçbir şey yazmaz, sadece özet sayıları ekrana basar.
"""

from __future__ import annotations

import argparse
import csv
import io
import math
import re
import statistics
import sys
from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from datetime import date, timedelta
from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from sqlalchemy.orm import Session

# Plandaki (§8) madde metinleri; form başlığı bu metni içeriyorsa o madde sayılır.
SUS_MADDELERI = (
    "Bu uygulamayı sık sık kullanmak isterim",
    "Uygulamayı gereksiz yere karmaşık buldum",
    "Uygulamanın kullanımı kolaydı",
    "teknik bilgisi olan birinin yardımına ihtiyaç duyarım",
    "işlevlerin birbiriyle iyi bütünleştiğini",
    "çok fazla tutarsızlık olduğunu",
    "Çoğu insanın bu uygulamayı çok çabuk öğreneceğini",
    "Uygulamayı kullanmayı çok zahmetli buldum",
    "kendimden emin hissettim",
    "birçok şey öğrenmem gerekti",
)

# Student t dağılımı, iki yönlü %95 (serbestlik derecesi 1–30); üstünde normal yaklaşım.
_T95 = (
    12.706, 4.303, 3.182, 2.776, 2.571, 2.447, 2.365, 2.306, 2.262, 2.228,
    2.201, 2.179, 2.160, 2.145, 2.131, 2.120, 2.110, 2.101, 2.093, 2.086,
    2.080, 2.074, 2.069, 2.064, 2.060, 2.056, 2.052, 2.048, 2.045, 2.042,
)  # fmt: skip

SONUCLAR = ("Yardımsız tamamlandı", "Yardımla tamamlandı", "Tamamlanamadı")


def _norm(s: str) -> str:
    # casefold "İ"yi "i̇" (i + nokta) yapar; önce düz "i"ye çevrilir ki "HANGİ" ile "hangi" eşleşsin.
    return " ".join(s.replace("İ", "i").casefold().split())


def sus_sutunlari(basliklar: Sequence[str]) -> list[str]:
    """Her SUS maddesi için CSV sütun adını sırayla döndürür; bulunamayan ya da birden çok eşleşen olursa hata."""
    sutunlar = []
    for i, metin in enumerate(SUS_MADDELERI, start=1):
        eslesen = [b for b in basliklar if _norm(b) == f"s{i}" or _norm(metin) in _norm(b)]
        if len(eslesen) != 1:
            raise ValueError(f"SUS {i}. madde için {len(eslesen)} sütun bulundu (beklenen 1): {metin!r}")
        sutunlar.append(eslesen[0])
    return sutunlar


def cevap(deger: str) -> int | None:
    """'4' veya '4 = Katılıyorum' → 4; boş ya da 1–5 dışı → None."""
    m = re.match(r"\s*([1-5])(?!\d)", deger or "")
    return int(m.group(1)) if m else None


def sus_puani(cevaplar: Sequence[int | None]) -> float | None:
    """Brooke (1996): tek maddelerde cevap − 1, çiftlerde 5 − cevap; toplam × 2,5. Boş madde varsa None."""
    if len(cevaplar) != 10 or any(c is None for c in cevaplar):
        return None
    toplam = sum((c - 1) if i % 2 == 0 else (5 - c) for i, c in enumerate(cevaplar) if c is not None)
    return toplam * 2.5


def kabul_edilebilirlik(puan: float) -> str:
    """Bangor, Kortum ve Miller (2008) aralıkları; sınır, beta planındaki hedefle (≥ 70) aynı."""
    if puan >= 70:
        return "kabul edilebilir"
    if puan >= 50:
        return "sınırda"
    return "kabul edilemez"


@dataclass(frozen=True)
class SusOzeti:
    n: int
    eksik: int
    ortalama: float | None
    alt: float | None
    ust: float | None


def sus_ozeti(puanlar: Iterable[float | None]) -> SusOzeti:
    """Ortalama ve %95 güven aralığı (t dağılımı); eksik maddeli anketler ortalamaya katılmaz (plan §8)."""
    hepsi = list(puanlar)
    gecerli = [p for p in hepsi if p is not None]
    eksik = len(hepsi) - len(gecerli)
    if not gecerli:
        return SusOzeti(0, eksik, None, None, None)
    ort = statistics.fmean(gecerli)
    if len(gecerli) < 2:
        return SusOzeti(1, eksik, ort, None, None)
    sd = statistics.stdev(gecerli)
    df = len(gecerli) - 1
    t = _T95[df - 1] if df <= len(_T95) else 1.96
    yari = t * sd / math.sqrt(len(gecerli))
    return SusOzeti(len(gecerli), eksik, ort, ort - yari, ort + yari)


@dataclass(frozen=True)
class GorevOzeti:
    gorev: str
    sayilar: dict[str, int]
    medyan_sn: float | None


def gorev_ozetleri(satirlar: Sequence[dict[str, str]]) -> list[GorevOzeti]:
    """G1…G6 için sonuç dağılımı ve medyan süre; G3 bekleme süresi ayrı satır olarak eklenir."""
    if not satirlar:
        return []
    basliklar = list(satirlar[0])
    ozetler = []
    for g in range(1, 7):
        sonuc_s = [b for b in basliklar if re.search(rf"\bG{g}\b.*sonu", b, re.I)]
        sure_s = [b for b in basliklar if re.search(rf"\bG{g}\b.*süre", b, re.I) and "bekleme" not in _norm(b)]
        if len(sonuc_s) != 1:
            raise ValueError(f"G{g} sonucu için {len(sonuc_s)} sütun bulundu (beklenen 1)")
        sayilar = dict.fromkeys(SONUCLAR, 0)
        for s in satirlar:
            deger = _norm(s[sonuc_s[0]])
            for ad in SONUCLAR:
                if deger == _norm(ad):
                    sayilar[ad] += 1
        ozetler.append(GorevOzeti(f"G{g}", sayilar, _medyan(satirlar, sure_s[0]) if len(sure_s) == 1 else None))
    bekleme = [b for b in basliklar if "bekleme" in _norm(b)]
    if len(bekleme) == 1:
        ozetler.append(GorevOzeti("G3 bekleme", {}, _medyan(satirlar, bekleme[0])))
    return ozetler


# Dağılımı verilecek sütunda en fazla bu kadar farklı cevap olabilir; fazlası (zaman damgası, kod, metin) atlanır.
_EN_COK_SECENEK = 6
# Serbest metin soruları (plan §8 E5, E6) hiç basılmaz: kişisel bilgi içerebilir, rapora elle ve temizlenerek alınır.
SERBEST_METIN = ("en çok zorlandığın", "eklenmesini istediğin")


@dataclass(frozen=True)
class EkSoruOzeti:
    soru: str
    n: int
    ortalama: float | None  # bütün cevaplar 1–5 ise
    dagilim: dict[
        str, int
    ]  # seçenek → sayı (çoktan aza); 1–5 sorularda da verilir (ör. "Sınıfın" 1–4 cevaplı olabilir)


def ozetlenecek_sutunlar(satirlar: Sequence[dict[str, str]], haric: Iterable[str]) -> list[str]:
    """Tüm anketlere bakarak özetlenecek sütunlar: hep 1–5 cevaplı ya da az ve tekrar eden seçenekli olanlar.

    Alt gruplarda aynı liste kullanılır; küçük bir grupta cevaplar tekrar etmiyor diye soru kaybolmaz.
    """
    if not satirlar:
        return []
    atla = set(haric)
    secilen = []
    for sutun in satirlar[0]:
        if sutun in atla or any(m in _norm(sutun) for m in SERBEST_METIN):
            continue
        dolu = [d for s in satirlar if (d := (s.get(sutun) or "").strip())]
        if not dolu:
            continue
        farkli = len(set(dolu))
        if all(cevap(d) is not None for d in dolu) or (farkli <= _EN_COK_SECENEK and farkli < len(dolu)):
            secilen.append(sutun)
    return secilen


def ek_soru_ozetleri(satirlar: Sequence[dict[str, str]], sutunlar: Iterable[str]) -> list[EkSoruOzeti]:
    """Verilen sütunların özeti: dağılım, bütün cevaplar 1–5 ise ortalama da."""
    ozetler = []
    for sutun in sutunlar:
        dolu = [d for s in satirlar if (d := (s.get(sutun) or "").strip())]
        sayilar: dict[str, int] = {}
        for d in dolu:
            sayilar[d] = sayilar.get(d, 0) + 1
        puanlar = [cevap(d) for d in dolu]
        ortalama = statistics.fmean(p for p in puanlar if p is not None) if dolu and None not in puanlar else None
        sirali = dict(sorted(sayilar.items(), key=lambda kv: (-kv[1], kv[0])))
        ozetler.append(EkSoruOzeti(sutun, len(dolu), ortalama, sirali))
    return ozetler


def grup_sutunu(basliklar: Sequence[str], metin: str) -> str:
    eslesen = [b for b in basliklar if _norm(metin) in _norm(b)]
    if len(eslesen) != 1:
        raise ValueError(f"--grup {metin!r} için {len(eslesen)} sütun bulundu (beklenen 1)")
    return eslesen[0]


def _anket_yazdir(satirlar: Sequence[dict[str, str]], sus: Sequence[str], ek: Sequence[str], girinti: str = "") -> None:
    ozet = sus_ozeti(sus_puani([cevap(s[c]) for c in sus]) for s in satirlar)
    print(f"{girinti}SUS: {ozet.n} geçerli anket ({ozet.eksik} eksik maddeli, ortalamaya katılmadı)")
    if ozet.ortalama is not None:
        aralik = f", %95 GA {ozet.alt:.1f}–{ozet.ust:.1f}" if ozet.alt is not None else ""
        print(f"{girinti}  ortalama {ozet.ortalama:.1f}{aralik} → {kabul_edilebilirlik(ozet.ortalama)} (hedef ≥ 70)")
    ekler = ek_soru_ozetleri(satirlar, ek)
    if ekler:
        print(f"{girinti}Diğer sorular:")
    for e in ekler:
        dagilim = ", ".join(f"{k} {v}" for k, v in e.dagilim.items()) or "cevap yok"
        ortalama = f"ortalama {e.ortalama:.2f} / 5 · " if e.ortalama is not None else ""
        print(f"{girinti}  {e.soru}: {ortalama}{dagilim} (n={e.n})")


def _medyan(satirlar: Sequence[dict[str, str]], sutun: str) -> float | None:
    degerler = []
    for s in satirlar:
        try:
            degerler.append(float(s[sutun].replace(",", ".")))
        except ValueError:
            continue
    return statistics.median(degerler) if degerler else None


def _oku(yol: Path) -> list[dict[str, str]]:
    # utf-8-sig: Google Forms / Excel dışa aktarımının başındaki BOM.
    # Türkçe Excel "CSV" kaydı ayraç olarak noktalı virgül kullanır; tanınmazsa tüm satır tek sütun olur ve sonuçlar
    # sessizce 0 çıkar. Ayraç başlık satırından seçilir.
    # Türkçe Excel'in "CSV (virgülle ayrılmış)" kaydı UTF-8 değil Windows-1254'tür; UTF-8 okunamazsa ona dönülür.
    try:
        metin = yol.read_text(encoding="utf-8-sig")
    except UnicodeDecodeError:
        metin = yol.read_text(encoding="cp1254")
    baslik = metin.split("\n", 1)[0]
    ayrac = ";" if baslik.count(";") > baslik.count(",") else ","
    return list(csv.DictReader(io.StringIO(metin, newline=""), delimiter=ayrac))


def analiz_sayilari(session: Session, baslangic: date, bitis: date) -> tuple[int, int]:
    """Tarih aralığında (bitiş günü dahil) oluşturulan done ve failed analiz sayısı.

    Tabloda duran analizler sayılır; silinmiş işaretli olanlar dahil, tablodan kalkanlar hariç.
    """
    from sqlalchemy import text

    sorgu = text(
        "SELECT status::text, count(*) FROM analyses "
        "WHERE created_at >= :bas AND created_at < :bit AND status IN ('done', 'failed') GROUP BY status"
    )
    satirlar = session.execute(sorgu, {"bas": baslangic, "bit": bitis + timedelta(days=1)}).all()
    sayilar: dict[str, int] = {durum: sayi for durum, sayi in satirlar}
    return int(sayilar.get("done", 0)), int(sayilar.get("failed", 0))


def analiz_basari_orani(baslangic: date, bitis: date) -> tuple[int, int]:
    """Production veritabanına (DATABASE_URL) bağlanıp analiz_sayilari'nı çalıştırır."""
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # backend/ (app paketi)
    from app.db.session import get_sessionmaker

    with get_sessionmaker()() as session:
        return analiz_sayilari(session, baslangic, bitis)


def _yuzde(pay: int, payda: int) -> str:
    return f"%{100 * pay / payda:.1f}" if payda else "-"


def main(argv: Sequence[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0] if __doc__ else None)
    ap.add_argument("--anket", type=Path, help="anket CSV'si (SUS)")
    ap.add_argument("--grup", metavar="METIN", help="anket sonuçlarını bu başlıklı sütunun cevaplarına göre de ver")
    ap.add_argument("--gozlem", type=Path, help="gözlemci kaydı CSV'si")
    ap.add_argument("--analiz", nargs=2, type=date.fromisoformat, metavar=("BASLANGIC", "BITIS"))
    args = ap.parse_args(argv)
    if not (args.anket or args.gozlem or args.analiz):
        ap.error("en az bir ölçüm seçin: --anket, --gozlem veya --analiz")

    if args.grup and not args.anket:
        ap.error("--grup sadece --anket ile kullanılır")

    if args.anket:
        satirlar = _oku(args.anket)
        basliklar = list(satirlar[0]) if satirlar else []
        try:
            sus = sus_sutunlari(basliklar)
            sutun = grup_sutunu(basliklar, args.grup) if args.grup else None
        except ValueError as e:
            ap.error(str(e))
        ek = ozetlenecek_sutunlar(satirlar, sus)
        _anket_yazdir(satirlar, sus, ek)
        if sutun is not None:
            gruplar: dict[str, list[dict[str, str]]] = {}
            for s in satirlar:
                gruplar.setdefault((s.get(sutun) or "").strip() or "(boş)", []).append(s)
            for ad, grup in sorted(gruplar.items()):
                print(f"\n[{sutun}: {ad}] {len(grup)} anket")
                _anket_yazdir(grup, sus, [c for c in ek if c != sutun], "  ")

    if args.gozlem:
        print("Görevler (yardımsız / yardımla / tamamlanamadı · medyan süre):")
        for g in gorev_ozetleri(_oku(args.gozlem)):
            sure = f"{g.medyan_sn:.0f} sn" if g.medyan_sn is not None else "-"
            if not g.sayilar:
                print(f"  {g.gorev}: medyan {sure}")
                continue
            n = sum(g.sayilar.values())
            yardimsiz = g.sayilar[SONUCLAR[0]]
            print(
                f"  {g.gorev}: {yardimsiz} / {g.sayilar[SONUCLAR[1]]} / {g.sayilar[SONUCLAR[2]]}"
                f" (yardımsız {_yuzde(yardimsiz, n)}, hedef ≥ %90) · {sure}"
            )

    if args.analiz:
        done, failed = analiz_basari_orani(*args.analiz)
        print(f"Analiz başarı oranı: {done} done, {failed} failed → {_yuzde(done, done + failed)} (hedef ≥ %95)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
