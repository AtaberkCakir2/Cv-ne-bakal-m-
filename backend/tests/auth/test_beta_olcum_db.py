"""Beta ölçüm betiğinin analiz başarı oranı sorgusu (T-082), gerçek PostgreSQL ile."""

import importlib.util
import sys
from collections.abc import Iterator
from datetime import UTC, date, datetime
from pathlib import Path
from typing import Any

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session, sessionmaker

from app.db.enums import AnalysisErrorCode, AnalysisStatus
from tests.auth.test_analyses_results import add_analysis, role, sessions, user

__all__ = ["role", "sessions"]  # fikstürler bu modülde de kullanılsın

BETIK = Path(__file__).resolve().parents[2] / "scripts" / "beta_olcum.py"


@pytest.fixture(scope="module")
def b() -> Any:
    spec = importlib.util.spec_from_file_location("beta_olcum", BETIK)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    sys.modules["beta_olcum"] = module
    spec.loader.exec_module(module)
    return module


@pytest.fixture
def client(auth_app: FastAPI) -> Iterator[TestClient]:
    with TestClient(auth_app, raise_server_exceptions=False) as c:
        yield c


def test_analiz_sayilari(b: Any, client: TestClient, sessions: sessionmaker[Session], role: int) -> None:
    me, _ = user(client, "beta-olcum@example.com")
    gun = datetime(2026, 12, 30, 23, 59, tzinfo=UTC)
    add_analysis(sessions, me, role, AnalysisStatus.DONE, created_at=gun)
    add_analysis(sessions, me, role, AnalysisStatus.DONE, created_at=datetime(2026, 12, 28, tzinfo=UTC))
    add_analysis(sessions, me, role, AnalysisStatus.FAILED, created_at=gun, error_code=AnalysisErrorCode.INTERNAL)
    add_analysis(sessions, me, role, AnalysisStatus.QUEUED, created_at=gun)  # sayılmaz
    add_analysis(sessions, me, role, AnalysisStatus.DONE, created_at=datetime(2026, 12, 31, tzinfo=UTC))  # aralık dışı
    with sessions() as session:
        assert b.analiz_sayilari(session, date(2026, 12, 28), date(2026, 12, 30)) == (2, 1)
