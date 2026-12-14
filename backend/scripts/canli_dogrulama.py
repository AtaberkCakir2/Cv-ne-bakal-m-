"""Production API'sinde go-live güvenlik maddelerini tek komutla dener (docs/go-live.md #9, #10, #11, #12, #38).

Kullanım (backend/ klasöründe, production API açıkken):
    python scripts/canli_dogrulama.py
    python scripts/canli_dogrulama.py --api https://api.cvnebakalim.com/api/v1 --sinir-atla

İki ayrı **test** hesabı gerekir (uygulamadan kayıt olunur; gerçek kişiye ait olmamalı). Bilgiler ortam
değişkenlerinden okunur, betik bunları hiçbir yere yazmaz ve ekrana basmaz:
    CANLI_A_EMAIL, CANLI_A_PASSWORD   — en az bir analizi olan hesap (IDOR denemesinin hedefi)
    CANLI_B_EMAIL, CANLI_B_PASSWORD   — "saldırgan" hesap

Ne yapar (veri değiştirmez; yalnızca normal denetim kaydı ve başarısız giriş izleri bırakır):
- #12: /health ve yetkili bir uçta güvenlik başlıkları; izinli ve izinsiz origin'lerle CORS ön isteği.
- #9: B hesabı, A'nın analizini okumayı, silmeyi ve ona geri bildirim vermeyi dener (hepsi 404 olmalı); A'nın
  analizi sonra hâlâ yerinde olmalı. Tokensız istekler 401 olmalı.
- #10: B hesabıyla kötü dosya seti yüklenir: PDF olmayan dosya, PDF uzantılı metin, bozuk PDF, şifreli PDF,
  6 sayfalık PDF, 5 MB'tan biraz büyük ve 6 MB'lık dosya. Hepsi doğru durum kodu ve hata koduyla reddedilmeli;
  reddedilen yükleme saatlik hakkı yemez (#127).
- #38: B hesabının veri dışa aktarımı (indirme başlıkları, şifre özeti sızmıyor). Hesap silme denenmez.
- #11: en sonda, giriş ucuna yanlış şifreyle art arda istek; 429 ve Retry-After gelmeli. Bu IP 1 dakika giriş
  yapamaz; ``--sinir-atla`` ile atlanır. ÖNCE sunucuda FORWARDED_ALLOW_IPS'in doğru olduğundan emin olun: yanlışsa
  bütün kullanıcılar tek IP gibi sayılır ve bu deneme herkesi 1 dakika girişten keser.

A ve B aynı hesap olamaz (betik kontrol eder). B, A'nın analizini okuyabiliyorsa geri bildirim ve silme denenmez.

Sonuç: her kontrol için UYGUN / DEĞİL / ATLANDI. DEĞİL varsa çıkış kodu 1.
"""

from __future__ import annotations

import argparse
import io
import os
import sys
import uuid
from collections.abc import Callable, Sequence
from dataclasses import dataclass

import httpx
from pypdf import PdfWriter

VARSAYILAN_API = "https://api.cvnebakalim.com/api/v1"
IZINLI_ORIGINLER = ("app://careerai", "https://app.cvnebakalim.com")
IZINSIZ_ORIGIN = "https://kotu-site.example"
SINIR_DENEME = 25  # giriş sınırı dakikada 10; önceki denemelerin sayacı sıfırlanmış olabilir
BES_MB = 5 * 1024 * 1024


@dataclass(frozen=True)
class Sonuc:
    madde: str
    ad: str
    durum: str  # UYGUN, DEĞİL, ATLANDI
    ayrinti: str = ""


def uygun(madde: str, ad: str, ayrinti: str = "") -> Sonuc:
    return Sonuc(madde, ad, "UYGUN", ayrinti)


def degil(madde: str, ad: str, ayrinti: str) -> Sonuc:
    return Sonuc(madde, ad, "DEĞİL", ayrinti)


def atlandi(madde: str, ad: str, ayrinti: str) -> Sonuc:
    return Sonuc(madde, ad, "ATLANDI", ayrinti)


def beklenen(madde: str, ad: str, yanit: httpx.Response, kodlar: Sequence[int]) -> Sonuc:
    if yanit.status_code in kodlar:
        return uygun(madde, ad, str(yanit.status_code))
    return degil(madde, ad, f"{yanit.status_code} döndü, beklenen {'/'.join(map(str, kodlar))}")


def beklenen_hata(madde: str, ad: str, yanit: httpx.Response, kodlar: Sequence[int], hata_kodu: str) -> Sonuc:
    """Durum kodu tek başına yetmez: başka bir sebeple (ör. olmayan rol) gelen 422 de geçerdi."""
    sonuc = beklenen(madde, ad, yanit, kodlar)
    if sonuc.durum != "UYGUN":
        return sonuc
    try:
        gelen = yanit.json().get("code")
    except ValueError:
        gelen = None
    if gelen != hata_kodu:
        return degil(madde, ad, f"{yanit.status_code} ama hata kodu {gelen!r}, beklenen {hata_kodu}")
    return uygun(madde, ad, f"{yanit.status_code} {gelen}")


# --- Kötü dosya seti (#10) -------------------------------------------------------------------------------------


def pdf(sayfa: int = 1, sifre: str | None = None) -> bytes:
    yazici = PdfWriter()
    for _ in range(sayfa):
        yazici.add_blank_page(width=595, height=842)
    if sifre:
        yazici.encrypt(user_password=sifre, owner_password=sifre)
    tampon = io.BytesIO()
    yazici.write(tampon)
    return tampon.getvalue()


def kotu_dosyalar() -> list[tuple[str, str, str, bytes, tuple[int, ...], str]]:
    """(ad, dosya adı, içerik türü, içerik, kabul edilen durum kodları, yanıttaki hata kodu)."""
    return [
        ("PDF olmayan tür (text/plain)", "cv.txt", "text/plain", b"merhaba", (415,), "PDF_UNREADABLE"),
        ("PDF uzantılı metin (imza yok)", "cv.pdf", "application/pdf", b"bu bir pdf degil", (415,), "PDF_UNREADABLE"),
        ("Bozuk PDF", "cv.pdf", "application/pdf", b"%PDF-1.7\n" + b"\x00bozuk" * 50, (422,), "PDF_UNREADABLE"),
        ("Şifreli PDF", "cv.pdf", "application/pdf", pdf(1, sifre="gizli-sifre"), (422,), "PDF_UNREADABLE"),
        ("6 sayfalık PDF", "cv.pdf", "application/pdf", pdf(6), (422,), "PDF_TOO_LARGE"),
        # İstek sınırının (5 MB + 64 KB) altında: dosya doğrulaması reddeder.
        (
            "5 MB'tan biraz büyük",
            "cv.pdf",
            "application/pdf",
            b"%PDF-1.7\n" + b"0" * (BES_MB + 1024),
            (413,),
            "PDF_TOO_LARGE",
        ),
        # İstek sınırının üstünde: gövde okunmadan Content-Length'e bakılarak reddedilir (UploadSizeLimitMiddleware).
        ("6 MB", "cv.pdf", "application/pdf", b"%PDF-1.7\n" + b"0" * (6 * 1024 * 1024), (413,), "PDF_TOO_LARGE"),
    ]


# --- Kontroller ------------------------------------------------------------------------------------------------


def guvenlik_basliklari(yanit: httpx.Response, nerede: str) -> list[Sonuc]:
    h = yanit.headers
    madde = "#12"
    sonuc = []
    beklenenler: list[tuple[str, Callable[[str], bool]]] = [
        ("Content-Security-Policy", lambda d: bool(d)),
        ("X-Frame-Options", lambda d: d.upper() in {"DENY", "SAMEORIGIN"}),
        ("Strict-Transport-Security", lambda d: "max-age=" in d.lower()),
        ("X-Content-Type-Options", lambda d: d.lower() == "nosniff"),
    ]
    for ad, dogru in beklenenler:
        deger = h.get(ad)
        if deger is not None and dogru(deger):
            sonuc.append(uygun(madde, f"{ad} ({nerede})", deger[:60]))
        else:
            sonuc.append(degil(madde, f"{ad} ({nerede})", "yok" if deger is None else f"beklenmeyen: {deger[:60]}"))
    return sonuc


def cors(istemci: httpx.Client, izinli: Sequence[str]) -> list[Sonuc]:
    def on_istek(origin: str) -> httpx.Response:
        return istemci.options(
            "/analyses",
            headers={
                "Origin": origin,
                "Access-Control-Request-Method": "POST",
                "Access-Control-Request-Headers": "authorization",
            },
        )

    sonuc = []
    for origin in izinli:
        izin = on_istek(origin).headers.get("access-control-allow-origin")
        if izin == origin:
            sonuc.append(uygun("#12", f"CORS izinli: {origin}"))
        else:
            sonuc.append(degil("#12", f"CORS izinli: {origin}", f"Access-Control-Allow-Origin: {izin or 'yok'}"))
    izin = on_istek(IZINSIZ_ORIGIN).headers.get("access-control-allow-origin")
    if izin in (None, ""):
        sonuc.append(uygun("#12", "CORS izinsiz origin reddediliyor"))
    else:
        sonuc.append(degil("#12", "CORS izinsiz origin reddediliyor", f"Access-Control-Allow-Origin: {izin}"))
    return sonuc


def tokensiz(istemci: httpx.Client) -> list[Sonuc]:
    return [
        beklenen("#9", "Tokensız GET /analyses", istemci.get("/analyses"), (401,)),
        beklenen("#9", "Tokensız GET /users/me", istemci.get("/users/me"), (401,)),
        beklenen("#9", "Bozuk token", istemci.get("/users/me", headers={"Authorization": "Bearer bozuk"}), (401,)),
    ]


def idor(istemci: httpx.Client, a: dict[str, str], b: dict[str, str]) -> list[Sonuc]:
    liste = istemci.get("/analyses", headers=a, params={"limit": 1})
    if liste.status_code != 200:
        return [degil("#9", "A hesabının analiz listesi", f"{liste.status_code} döndü")]
    ogeler = liste.json().get("items", [])
    if not ogeler:
        return [atlandi("#9", "IDOR (başkasının analizi)", "A hesabında analiz yok; uygulamadan bir CV yükleyin")]
    hedef = ogeler[0]["analysis_id"]
    yol = f"/analyses/{hedef}"
    okuma = beklenen("#9", "B, A'nın analizini okuyamıyor", istemci.get(yol, headers=b), (404,))
    sonuc = [okuma]
    if okuma.durum != "UYGUN":
        # Gerçek bir açık var: A'nın verisini değiştirmemek için yazma denemeleri yapılmaz.
        sonuc.append(degil("#9", "Geri bildirim / silme denemesi", "okuma açığı nedeniyle denenmedi"))
    else:
        sonuc += [
            beklenen(
                "#9",
                "B, A'nın analizine geri bildirim veremiyor",
                istemci.post(f"{yol}/feedback", headers=b, json={"rating": 1}),
                (404,),
            ),
            beklenen("#9", "B, A'nın analizini silemiyor", istemci.delete(yol, headers=b), (404,)),
        ]
    b_liste = istemci.get("/analyses", headers=b, params={"limit": 100})
    if b_liste.status_code != 200:
        sonuc.append(degil("#9", "B'nin listesinde A'nın analizi yok", f"B'nin listesi {b_liste.status_code} döndü"))
    elif hedef in {o.get("analysis_id") for o in b_liste.json().get("items", [])}:
        sonuc.append(degil("#9", "B'nin listesinde A'nın analizi yok", "A'nın analizi B'nin listesinde"))
    else:
        sonuc.append(uygun("#9", "B'nin listesinde A'nın analizi yok"))
    sonuc.append(beklenen("#9", "A'nın analizi yerinde duruyor", istemci.get(yol, headers=a), (200,)))
    sonuc.append(beklenen("#9", "Olmayan analiz 404", istemci.get(f"/analyses/{uuid.uuid4()}", headers=b), (404,)))
    return sonuc


def yukleme(istemci: httpx.Client, b: dict[str, str]) -> list[Sonuc]:
    roller = istemci.get("/roles")
    if roller.status_code != 200 or not roller.json():
        return [atlandi("#10", "Kötü dosya seti", f"hedef pozisyon listesi alınamadı ({roller.status_code})")]
    rol = str(roller.json()[0]["id"])  # gerçek bir rol: 422 dosyadan gelmeli, olmayan rolden değil
    sonuc = []
    for ad, dosya_adi, tur, icerik, kodlar, hata_kodu in kotu_dosyalar():
        try:
            yanit = istemci.post(
                "/analyses",
                headers=b,
                files={"file": (dosya_adi, icerik, tur)},
                data={"target_role_id": rol},
            )
        except httpx.HTTPError as exc:  # proxy büyük gövdeyi erken kesmiş olabilir: ret mi, arıza mı belli değil
            sonuc.append(atlandi("#10", ad, f"belirsiz, bağlantı hatası: {type(exc).__name__}; elle deneyin"))
            continue
        if yanit.status_code == 202:
            analiz = yanit.json().get("analysis_id")
            silindi = analiz is not None and istemci.delete(f"/analyses/{analiz}", headers=b).status_code == 204
            ek = "analiz silindi" if silindi else "bu analizi uygulamadan silin"
            sonuc.append(degil("#10", ad, f"KABUL EDİLDİ (202); {ek}"))
        elif yanit.status_code in (502, 503, 504):
            sonuc.append(atlandi("#10", ad, f"belirsiz, {yanit.status_code} (proxy/sunucu); elle deneyin"))
        else:
            sonuc.append(beklenen_hata("#10", ad, yanit, kodlar, hata_kodu))
    return sonuc


def disa_aktarim(istemci: httpx.Client, b: dict[str, str]) -> list[Sonuc]:
    yanit = istemci.get("/users/me/export", headers=b)
    if yanit.status_code != 200:
        return [degil("#38", "Veri dışa aktarımı", f"{yanit.status_code} döndü")]
    sonuc = [uygun("#38", "Veri dışa aktarımı", "200")]
    if "attachment" in yanit.headers.get("content-disposition", ""):
        sonuc.append(uygun("#38", "Dışa aktarım indirme olarak geliyor"))
    else:
        sonuc.append(degil("#38", "Dışa aktarım indirme olarak geliyor", "Content-Disposition: attachment yok"))
    if "no-store" in yanit.headers.get("cache-control", ""):
        sonuc.append(uygun("#38", "Dışa aktarım önbelleğe alınmıyor"))
    else:
        sonuc.append(degil("#38", "Dışa aktarım önbelleğe alınmıyor", "Cache-Control: no-store yok"))
    # Etkinlik kaydında "password_reset" gibi olay adları olabilir; aranan şifre alanı ve özetin kendisi.
    if any(iz in yanit.text for iz in ("password_hash", "$argon2", "$2b$")):
        sonuc.append(degil("#38", "Dışa aktarımda şifre bilgisi yok", "şifre ya da özeti geçiyor"))
    else:
        sonuc.append(uygun("#38", "Dışa aktarımda şifre bilgisi yok"))
    return sonuc


def giris_siniri(istemci: httpx.Client, deneme: int = SINIR_DENEME) -> Sonuc:
    sahte = {"email": f"sinir-{uuid.uuid4().hex[:8]}@example.com", "password": "yanlis-sifre-123"}
    for i in range(1, deneme + 1):
        yanit = istemci.post("/auth/login", json=sahte)
        if yanit.status_code == 429:
            bekle = yanit.headers.get("retry-after")
            if "problem+json" not in yanit.headers.get("content-type", ""):
                return degil("#11", "Giriş sınırı (429)", "429 uygulamadan değil (ör. Cloudflare) geldi")
            if bekle:
                return uygun("#11", "Giriş sınırı (429)", f"{i}. denemede, Retry-After {bekle} sn")
            return degil("#11", "Giriş sınırı (429)", f"{i}. denemede 429 ama Retry-After yok")
        if yanit.status_code != 401:
            return degil("#11", "Giriş sınırı (429)", f"{i}. denemede beklenmeyen {yanit.status_code}")
    return degil("#11", "Giriş sınırı (429)", f"{deneme} denemede 429 gelmedi")


# --- Akış ------------------------------------------------------------------------------------------------------


def giris(istemci: httpx.Client, onek: str) -> dict[str, str] | None:
    email = os.environ.get(f"{onek}_EMAIL", "").strip()
    sifre = os.environ.get(f"{onek}_PASSWORD", "")
    if not email or not sifre:
        return None
    yanit = istemci.post("/auth/login", json={"email": email, "password": sifre})
    if yanit.status_code == 429:
        raise SystemExit(f"{onek} girişi sınıra takıldı (429); {yanit.headers.get('retry-after', '60')} sn bekleyin.")
    if yanit.status_code != 200:
        raise SystemExit(f"{onek} hesabıyla giriş yapılamadı ({yanit.status_code}).")
    return {"Authorization": f"Bearer {yanit.json()['access_token']}"}


def kimlik(istemci: httpx.Client, baslik: dict[str, str]) -> object:
    yanit = istemci.get("/users/me", headers=baslik)
    if yanit.status_code != 200:
        raise SystemExit(f"/users/me {yanit.status_code} döndü.")
    return yanit.json().get("id")


def calistir(istemci: httpx.Client, izinli: Sequence[str], sinir: bool) -> list[Sonuc]:
    saglik = istemci.get("/health")
    if saglik.status_code != 200:
        raise SystemExit(f"API'ye ulaşılamıyor: /health {saglik.status_code} döndü.")
    a = giris(istemci, "CANLI_A")
    b = giris(istemci, "CANLI_B")
    if a and b and kimlik(istemci, a) == kimlik(istemci, b):
        raise SystemExit("CANLI_A ve CANLI_B aynı hesap; iki ayrı test hesabı gerekir.")

    sonuc = guvenlik_basliklari(saglik, "/health")
    if b:
        sonuc += guvenlik_basliklari(istemci.get("/users/me", headers=b), "/users/me")
    sonuc += cors(istemci, izinli)
    sonuc += tokensiz(istemci)
    if a and b:
        sonuc += idor(istemci, a, b)
    else:
        sonuc.append(atlandi("#9", "IDOR (başkasının analizi)", "CANLI_A_* ve CANLI_B_* ayarlanmadı"))
    if b:
        sonuc += yukleme(istemci, b)
        sonuc += disa_aktarim(istemci, b)
    else:
        sonuc.append(atlandi("#10", "Kötü dosya seti", "CANLI_B_* ayarlanmadı"))
        sonuc.append(atlandi("#38", "Veri dışa aktarımı", "CANLI_B_* ayarlanmadı"))
    sonuc.append(giris_siniri(istemci) if sinir else atlandi("#11", "Giriş sınırı (429)", "--sinir-atla"))
    return sonuc


def yazdir(sonuclar: Sequence[Sonuc]) -> None:
    for s in sonuclar:
        ek = f" — {s.ayrinti}" if s.ayrinti else ""
        print(f"{s.durum:8} {s.madde:4} {s.ad}{ek}")
    sayac = {d: sum(s.durum == d for s in sonuclar) for d in ("UYGUN", "DEĞİL", "ATLANDI")}
    print(f"\nUygun {sayac['UYGUN']} · Değil {sayac['DEĞİL']} · Atlandı {sayac['ATLANDI']}")


def main(argv: Sequence[str] | None = None) -> int:
    ayr = argparse.ArgumentParser(description=__doc__.splitlines()[0] if __doc__ else None)
    ayr.add_argument("--api", default=VARSAYILAN_API, help=f"API kökü (varsayılan {VARSAYILAN_API})")
    ayr.add_argument("--origin", action="append", help="İzinli olması gereken origin (tekrarlanabilir)")
    ayr.add_argument("--sinir-atla", action="store_true", help="Giriş sınırı (429) denemesini atla")
    arg = ayr.parse_args(argv)
    with httpx.Client(base_url=arg.api.rstrip("/"), timeout=30.0) as istemci:
        sonuclar = calistir(istemci, arg.origin or IZINLI_ORIGINLER, not arg.sinir_atla)
    yazdir(sonuclar)
    return 1 if any(s.durum == "DEĞİL" for s in sonuclar) else 0


if __name__ == "__main__":
    sys.exit(main())
