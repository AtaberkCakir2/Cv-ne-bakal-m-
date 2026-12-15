"""Production doğrulama betiği (scripts/canli_dogrulama.py, go-live #9-#12, #38): veritabanı gerektirmeyen kısımlar."""

import importlib.util
import sys
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import httpx
import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.services.cv_validation import CvRejected, validate_cv

BETIK = Path(__file__).resolve().parents[1] / "scripts" / "canli_dogrulama.py"


@pytest.fixture(scope="module")
def c() -> Any:
    spec = importlib.util.spec_from_file_location("canli_dogrulama", BETIK)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    sys.modules["canli_dogrulama"] = module  # dataclass, modülü sys.modules'te arar
    spec.loader.exec_module(module)
    return module


@pytest.fixture
def api(app: FastAPI) -> Iterator[TestClient]:
    # TestClient bir httpx.Client: betiğin kontrolleri gerçek uygulamaya karşı çalışır.
    with TestClient(app, base_url="http://testserver/api/v1", raise_server_exceptions=False) as client:
        yield client


def test_kotu_dosya_seti_dogrulamada_beklenen_kodla_reddedilir(c: Any) -> None:
    for ad, _dosya, tur, icerik, kodlar, hata_kodu in c.kotu_dosyalar():
        with pytest.raises(CvRejected) as hata:
            validate_cv(icerik, tur)
        assert hata.value.status in kodlar, ad
        assert hata.value.code == hata_kodu, ad


def test_hata_kodu_tutmazsa_degil(c: Any) -> None:
    # Olmayan rol de 422 verir; durum kodu tutsa bile hata kodu tutmazsa geçmemeli.
    rol_yok = httpx.Response(422, json={"status": 422, "code": "UNKNOWN_ROLE"})
    assert c.beklenen_hata("#10", "x", rol_yok, (422,), "PDF_UNREADABLE").durum == "DEĞİL"
    dogru = httpx.Response(422, json={"status": 422, "code": "PDF_UNREADABLE"})
    assert c.beklenen_hata("#10", "x", dogru, (422,), "PDF_UNREADABLE").durum == "UYGUN"
    assert c.beklenen_hata("#10", "x", httpx.Response(422, text="html"), (422,), "PDF_UNREADABLE").durum == "DEĞİL"


def test_alti_sayfalik_ve_sifreli_pdf_gercekten_oyle(c: Any) -> None:
    import io

    from pypdf import PdfReader

    assert len(PdfReader(io.BytesIO(c.pdf(6))).pages) == 6
    assert PdfReader(io.BytesIO(c.pdf(1, sifre="x"))).is_encrypted
    # Tek sayfalık şifresiz PDF kabul edilir: set yanlışlıkla her şeyi reddetmiyor.
    assert validate_cv(c.pdf(1), "application/pdf").pages == 1


def test_guvenlik_basliklari(c: Any) -> None:
    tam = httpx.Response(
        200,
        headers={
            "Content-Security-Policy": "default-src 'none'",
            "X-Frame-Options": "DENY",
            "Strict-Transport-Security": "max-age=31536000",
            "X-Content-Type-Options": "nosniff",
        },
    )
    assert [s.durum for s in c.guvenlik_basliklari(tam, "/health")] == ["UYGUN"] * 4
    eksik = c.guvenlik_basliklari(httpx.Response(200, headers={"X-Frame-Options": "ALLOWALL"}), "/health")
    assert [s.durum for s in eksik] == ["DEĞİL"] * 4
    assert "beklenmeyen" in eksik[1].ayrinti


def test_cors_gercek_uygulamada(c: Any, api: TestClient) -> None:
    sonuc = c.cors(api, ["app://careerai", "https://app.cvnebakalim.com"])
    durum = {s.ad: s.durum for s in sonuc}
    assert durum["CORS izinli: app://careerai"] == "UYGUN"
    # Test ayarlarında web adresi yok: betik bunu eksik olarak bildirir (production'daki #12 durumu).
    assert durum["CORS izinli: https://app.cvnebakalim.com"] == "DEĞİL"
    assert durum["CORS izinsiz origin reddediliyor"] == "UYGUN"


def test_tokensiz_istekler_401(c: Any, api: TestClient) -> None:
    assert [s.durum for s in c.tokensiz(api)] == ["UYGUN"] * 3


def _sahte(yanitlar: list[httpx.Response]) -> httpx.Client:
    sira = iter(yanitlar)
    return httpx.Client(base_url="http://x", transport=httpx.MockTransport(lambda _istek: next(sira)))


def test_giris_siniri(c: Any) -> None:
    problem = {"Content-Type": "application/problem+json"}
    sinirli = [httpx.Response(401)] * 3 + [httpx.Response(429, headers={"Retry-After": "42", **problem})]
    s = c.giris_siniri(_sahte(sinirli))
    assert s.durum == "UYGUN"
    assert "4. denemede" in s.ayrinti and "42" in s.ayrinti

    assert c.giris_siniri(_sahte([httpx.Response(401), httpx.Response(429, headers=problem)])).durum == "DEĞİL"
    # Cloudflare gibi önde duran bir katmanın 429'u uygulamanın sınırını kanıtlamaz.
    cf = httpx.Response(429, headers={"Retry-After": "10", "Content-Type": "text/html"})
    assert c.giris_siniri(_sahte([cf])).durum == "DEĞİL"
    assert c.giris_siniri(_sahte([httpx.Response(401)] * 5), deneme=5).durum == "DEĞİL"
    assert c.giris_siniri(_sahte([httpx.Response(500)])).durum == "DEĞİL"


def test_api_kapaliysa_durur(c: Any) -> None:
    with pytest.raises(SystemExit, match="530"):
        c.calistir(_sahte([httpx.Response(530)]), [], sinir=False)


def test_hesapsiz_calisma_atlar_ve_ozet_basar(
    c: Any, api: TestClient, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    for ad in ("CANLI_A_EMAIL", "CANLI_A_PASSWORD", "CANLI_B_EMAIL", "CANLI_B_PASSWORD"):
        monkeypatch.delenv(ad, raising=False)
    sonuc = c.calistir(api, ["app://careerai"], sinir=False)
    atlananlar = {s.madde for s in sonuc if s.durum == "ATLANDI"}
    assert atlananlar == {"#9", "#10", "#11", "#38"}
    c.yazdir(sonuc)
    assert "Atlandı 4" in capsys.readouterr().out
