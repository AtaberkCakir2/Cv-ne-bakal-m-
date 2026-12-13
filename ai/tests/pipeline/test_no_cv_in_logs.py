"""CLAUDE.md kural 5: ham CV metni log'a, standart çıktıya, hata mesajına veya geçici dosyaya düşmez.

Zincir her yolda (başarılı, LLM kapalı, LLM'in CV'yi geri yansıtan bozuk yanıtı, hata) DEBUG düzeyinde bütün
log kayıtları, stdout/stderr ve hata zinciri yakalanarak CV'den parçalar aranır. Kişisel veriler (ad, e-posta,
telefon) maskeli metinde de yoktur; deneyim cümlesi maskeli metinde vardır ama LLM'den başka hiçbir yere gitmez.
"""

from __future__ import annotations

import json
import logging
import tempfile
from pathlib import Path
from typing import Any

import pytest

from extraction.llm import LlmError
from pipeline import AnalysisError
from tests.pipeline.test_analyze import EMAIL, NAME, PHONE, FakeOllama, run

SECRETS = [EMAIL, PHONE, NAME, NAME.split()[-1], "sorgularını hızlandırdım", "uç noktaları geliştirdim"]


class EchoOllama(FakeOllama):
    """Şemaya uymayan, gelen mesajı (maskeli CV) aynen geri yansıtan model."""

    def factory(self, timeout: float) -> Any:
        def send(body: dict[str, Any]) -> dict[str, Any]:
            self.bodies.append(body)
            return {"message": {"content": "Elbette! " + body["messages"][1]["content"]}}

        return send


class RaisingOllama(FakeOllama):
    """Hata mesajında CV parçası taşıyan beklenmedik hata."""

    def factory(self, timeout: float) -> Any:
        def send(body: dict[str, Any]) -> dict[str, Any]:
            raise LlmError("INTERNAL") from ValueError(body["messages"][1]["content"])

        return send


def _temp_files() -> dict[Path, float]:
    root = Path(tempfile.gettempdir())
    out: dict[Path, float] = {}
    for entry in root.iterdir():
        try:
            if entry.is_file():
                out[entry] = entry.stat().st_mtime
        except OSError:
            continue
    return out


def _chain(exc: BaseException | None) -> str:
    parts = []
    while exc is not None:
        parts.append(f"{type(exc).__name__}: {exc!s} {exc!r}")
        exc = exc.__cause__ or exc.__context__
    return "\n".join(parts)


def _assert_clean(text: str, where: str) -> None:
    leaked = [s for s in SECRETS if s in text]
    assert not leaked, f"{where}: {leaked}"


@pytest.mark.parametrize(
    ("ollama", "error"),
    [
        (FakeOllama(), None),
        (FakeOllama(fail=True), None),
        (EchoOllama(), None),
        (RaisingOllama(), None),
        (FakeOllama(), "INTERNAL"),  # bilinmeyen pozisyon: maskelemeden sonra hata
    ],
    ids=["basarili", "llm-kapali", "llm-cv-yansitiyor", "llm-hatasi-cv-tasiyor", "hata"],
)
def test_cv_text_is_not_logged_printed_or_written(
    ollama: FakeOllama, error: str | None, caplog: pytest.LogCaptureFixture, capfd: pytest.CaptureFixture[str]
) -> None:
    caplog.set_level(logging.DEBUG)
    before = _temp_files()
    raised: BaseException | None = None
    try:
        out, _, _ = run(ollama=ollama, role_id=999 if error else 3)
        stats = json.dumps(out.stats, ensure_ascii=False, default=str)
        _assert_clean(stats, "istatistik")
    except AnalysisError as e:
        raised = e
        assert e.code == error
    assert (raised is None) == (error is None)

    logs = "\n".join(f"{r.name} {r.getMessage()} {r.exc_text or ''} {r.stack_info or ''}" for r in caplog.records)
    _assert_clean(logs, "log")
    printed = capfd.readouterr()
    _assert_clean(printed.out + printed.err, "stdout/stderr")
    _assert_clean(_chain(raised), "hata zinciri")

    for path, mtime in _temp_files().items():
        if before.get(path) == mtime:
            continue
        try:
            if path.stat().st_size > 5_000_000:
                continue
            content = path.read_bytes().decode("utf-8", errors="ignore")
        except OSError:  # başka bir programın dosyası: silinmiş veya kilitli
            continue
        _assert_clean(content, f"geçici dosya {path.name}")


def test_llm_echo_is_not_kept_in_result() -> None:
    """Model CV'yi geri yansıtsa da sonuçta sadece doğrulanmış yetkinlik ve kaynak kayıtları kalır."""
    out, _, _ = run(ollama=EchoOllama())
    _assert_clean(json.dumps(out.result, ensure_ascii=False), "sonuç")
    assert out.stats["extraction_llm_error"] == "INTERNAL"


def test_runtime_modules_do_not_print() -> None:
    root = Path(__file__).resolve().parents[2]
    for module in ("pipeline", "extraction", "pii", "parsing", "ocr", "recommendation", "matching"):
        for py in (root / module).rglob("*.py"):
            assert "print(" not in py.read_text(encoding="utf-8"), py
