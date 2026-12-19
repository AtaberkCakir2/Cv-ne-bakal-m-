"""eval/scripts/duman_testi.py (T-096). Bellekte çalışan sahte bir API'ye karşı; ağ ve veritabanı gerekmez."""

from __future__ import annotations

import json
import sys
import threading
from collections.abc import Iterator
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

import duman_testi  # noqa: E402

PDF = b"%PDF-1.4 sahte"
RESULT: dict[str, Any] = {
    "status": "done",
    "match_score": 62.5,
    "present_skills": [{"skill": "Python", "level": "advanced", "confidence": 0.9, "verified": True}],
    "missing_skills": [
        {"skill": "Docker", "demand_ratio": 0.7, "priority": 1, "resources": [{"url": "https://example.com/docker"}]}
    ],
}


class FakeApi:
    def __init__(self, final_status: str = "done", ready: bool = True, cache: bool = True) -> None:
        self.final_status, self.ready, self.cache = final_status, ready, cache
        self.users: dict[str, str] = {}
        self.analyses: dict[str, int] = {}  # id → kalan "processing" yoklaması
        self.uploads: list[bytes] = []


def handler_for(api: FakeApi) -> type[BaseHTTPRequestHandler]:
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *_: Any) -> None:
            pass

        def reply(self, code: int, body: Any = None) -> None:
            raw = json.dumps(body).encode() if body is not None else b""
            self.send_response(code)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)

        def body(self) -> bytes:
            return self.rfile.read(int(self.headers.get("Content-Length") or 0))

        def authed(self) -> bool:
            return self.headers.get("Authorization", "").startswith("Bearer tok-")

        def do_GET(self) -> None:  # noqa: N802
            path = self.path.removeprefix("/api/v1")
            if path == "/health/ready":
                return self.reply(200, {"status": "ready" if api.ready else "degraded"})
            if path == "/roles":
                return self.reply(200, [{"id": 7, "slug": "backend-developer", "name": "Backend", "description": ""}])
            if path.startswith("/analyses/") and self.authed():
                aid = path.rsplit("/", 1)[1]
                if aid not in api.analyses:
                    return self.reply(404, {"error": {"code": "NOT_FOUND"}})
                if api.analyses[aid] > 0:
                    api.analyses[aid] -= 1
                    return self.reply(200, {"status": "processing"})
                if api.final_status == "failed":
                    return self.reply(200, {"status": "failed", "error": {"code": "NO_TEXT_FOUND"}})
                return self.reply(200, RESULT)
            self.reply(401)

        def do_POST(self) -> None:  # noqa: N802
            path, raw = self.path.removeprefix("/api/v1"), self.body()
            if path == "/auth/register":
                data = json.loads(raw)
                kinds = {c["consent_type"] for c in data["consents"]}
                if {"kvkk_aydinlatma", "kullanim_kosullari"} - kinds:
                    return self.reply(422)
                api.users[data["email"]] = data["password"]
                return self.reply(201, {"id": 1})
            if path == "/auth/login":
                data = json.loads(raw)
                if api.users.get(data["email"]) == data["password"]:
                    return self.reply(200, {"access_token": "tok-1", "refresh_token": "r", "expires_in": 900})
                return self.reply(401, {"error": {"code": "INVALID_CREDENTIALS"}})
            if path == "/analyses" and self.authed():
                api.uploads.append(raw)
                aid = f"a{len(api.uploads)}"
                # #294: aynı CV + pozisyonun bitmiş sonucu varsa kuyruğa girmeden kopyalanır.
                hit = api.cache and len(api.uploads) > 1 and api.analyses.get("a1") == 0
                api.analyses[aid] = 0 if hit else 2
                return self.reply(202, {"analysis_id": aid, "status": "done" if hit else "queued"})
            self.reply(401)

        def do_DELETE(self) -> None:  # noqa: N802
            path, raw = self.path.removeprefix("/api/v1"), self.body()
            if path.startswith("/analyses/") and self.authed():
                api.analyses.pop(path.rsplit("/", 1)[1], None)
                return self.reply(204)
            if path == "/users/me" and self.authed():
                password = json.loads(raw)["password"]
                email = next(e for e, p in api.users.items() if p == password)
                del api.users[email]
                return self.reply(204)
            self.reply(401)

    return Handler


@pytest.fixture
def serve(tmp_path: Path) -> Iterator[Any]:
    servers: list[ThreadingHTTPServer] = []

    def start(api: FakeApi) -> list[str]:
        server = ThreadingHTTPServer(("127.0.0.1", 0), handler_for(api))
        servers.append(server)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        pdf = tmp_path / "cv.pdf"
        pdf.write_bytes(PDF)
        return ["--base", f"http://127.0.0.1:{server.server_address[1]}", "--pdf", str(pdf)]

    yield start
    for s in servers:
        s.shutdown()


def test_full_flow_passes_and_deletes_account(serve: Any, capsys: pytest.CaptureFixture[str]) -> None:
    api = FakeApi()
    assert duman_testi.main(serve(api), sleep=lambda _: None) == 0
    out = capsys.readouterr().out
    assert "SONUÇ: geçti" in out and "✗" not in out
    assert api.users == {} and api.analyses == {}  # hesap ve analiz silindi
    assert PDF in api.uploads[0] and b'name="target_role_id"\r\n\r\n7' in api.uploads[0]


def test_password_and_token_are_not_printed(serve: Any, capsys: pytest.CaptureFixture[str]) -> None:
    api = FakeApi()
    passwords: list[str] = []
    original = duman_testi.Run.register

    def spy(self: duman_testi.Run) -> str:
        passwords.append(self.password)
        return original(self)

    duman_testi.Run.register = spy  # type: ignore[method-assign]
    try:
        duman_testi.main(serve(api), sleep=lambda _: None)
    finally:
        duman_testi.Run.register = original  # type: ignore[method-assign]
    out = capsys.readouterr().out
    assert passwords and passwords[0] not in out and "tok-1" not in out


def test_failed_analysis_fails_but_still_deletes_account(serve: Any, capsys: pytest.CaptureFixture[str]) -> None:
    api = FakeApi(final_status="failed")
    assert duman_testi.main(serve(api), sleep=lambda _: None) == 1
    out = capsys.readouterr().out
    assert "NO_TEXT_FOUND" in out and "SONUÇ: DÜŞTÜ" in out
    assert api.users == {}


def test_api_not_ready_stops_before_creating_account(serve: Any, capsys: pytest.CaptureFixture[str]) -> None:
    api = FakeApi(ready=False)
    assert duman_testi.main(serve(api), sleep=lambda _: None) == 1
    assert api.users == {} and "Kayıt" not in capsys.readouterr().out


def test_base_is_required() -> None:
    with pytest.raises(SystemExit):
        duman_testi.main([])


def test_cache_step_uploads_again_and_deletes_the_copy(serve: Any, capsys: pytest.CaptureFixture[str]) -> None:
    api = FakeApi()
    assert duman_testi.main(serve(api), sleep=lambda _: None) == 0
    out = capsys.readouterr().out
    assert "| Sonuç önbelleği | ✓ |" in out and "kuyruğa girmeden done" in out
    assert len(api.uploads) == 2 and api.analyses == {}  # kopya da silindi


def test_cache_miss_fails_the_step_and_cleans_up(serve: Any, capsys: pytest.CaptureFixture[str]) -> None:
    api = FakeApi(cache=False)
    assert duman_testi.main(serve(api), sleep=lambda _: None) == 1
    out = capsys.readouterr().out
    assert "| Sonuç önbelleği | ✗ |" in out and "önbellek kullanılmadı (durum: queued)" in out
    assert api.users == {} and api.analyses == {}  # kuyruğa giren ikinci analiz ve hesap silindi


def test_cache_step_can_be_skipped(serve: Any, capsys: pytest.CaptureFixture[str]) -> None:
    api = FakeApi(cache=False)
    assert duman_testi.main([*serve(api), "--onbellek-yok"], sleep=lambda _: None) == 0
    assert "Sonuç önbelleği" not in capsys.readouterr().out and len(api.uploads) == 1
