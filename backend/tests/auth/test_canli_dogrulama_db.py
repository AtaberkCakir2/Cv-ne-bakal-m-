"""Production doğrulama betiğinin (scripts/canli_dogrulama.py) IDOR, kötü dosya ve dışa aktarım kontrolleri, gerçek
PostgreSQL ile çalışan uygulamaya karşı. Betik, uygulama doğru davrandığında her şeyi UYGUN bulmalı."""

import importlib.util
import sys
import uuid
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session, sessionmaker

from tests.auth.test_analyses_results import add_analysis, role, sessions  # noqa: F401 (fikstürler)
from tests.auth.test_auth_flow import API, bearer, login, register

BETIK = Path(__file__).resolve().parents[2] / "scripts" / "canli_dogrulama.py"


@pytest.fixture(scope="module")
def c() -> Any:
    spec = importlib.util.spec_from_file_location("canli_dogrulama", BETIK)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    sys.modules["canli_dogrulama"] = module
    spec.loader.exec_module(module)
    return module


@pytest.fixture
def api(auth_app: FastAPI) -> Iterator[TestClient]:
    with TestClient(auth_app, base_url=f"http://testserver{API}", raise_server_exceptions=False) as client:
        yield client


def _hesap(api: TestClient, email: str) -> tuple[uuid.UUID, dict[str, str]]:
    # Yardımcılar yolu /api/v1 ile verir; bu istemcinin kökü zaten /api/v1.
    kok = TestClient(api.app, raise_server_exceptions=False)  # yaşam döngüsü api fikstüründe zaten açık
    user_id = register(kok, email=email)
    return uuid.UUID(user_id), bearer(login(kok, email=email)["access_token"])


def test_idor_kontrolleri_uygun(c: Any, api: TestClient, sessions: sessionmaker[Session], role: int) -> None:  # noqa: F811
    a_id, a = _hesap(api, "a@example.com")
    _, b = _hesap(api, "b@example.com")
    add_analysis(sessions, a_id, role)

    sonuc = c.idor(api, a, b)

    assert [s.durum for s in sonuc] == ["UYGUN"] * len(sonuc), sonuc
    assert len(sonuc) == 6


def test_ayni_hesap_ve_okuma_acigi(c: Any, api: TestClient, sessions: sessionmaker[Session], role: int) -> None:  # noqa: F811
    a_id, a = _hesap(api, "a@example.com")
    add_analysis(sessions, a_id, role)
    assert c.kimlik(api, a) == str(a_id)
    # B yerine A'nın kendisi: okuma 200 döner, betik yazma denemelerini yapmaz ve analiz yerinde kalır.
    sonuc = c.idor(api, a, a)
    assert sonuc[0].durum == "DEĞİL" and sonuc[1].ayrinti == "okuma açığı nedeniyle denenmedi"
    assert sonuc[-2].durum == "UYGUN"  # A'nın analizi yerinde duruyor


def test_idor_analizsiz_hesapta_atlanir(c: Any, api: TestClient) -> None:
    _, a = _hesap(api, "a@example.com")
    _, b = _hesap(api, "b@example.com")
    assert [s.durum for s in c.idor(api, a, b)] == ["ATLANDI"]


def test_kotu_dosyalar_ve_disa_aktarim_uygun(c: Any, api: TestClient, role: int) -> None:  # noqa: F811
    _, b = _hesap(api, "b@example.com")

    yukleme = c.yukleme(api, b)
    aktarim = c.disa_aktarim(api, b)

    assert [s.durum for s in yukleme] == ["UYGUN"] * 7, yukleme
    assert [s.durum for s in aktarim] == ["UYGUN"] * 4, aktarim
