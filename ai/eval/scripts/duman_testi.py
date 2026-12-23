"""Uçtan uca duman testi (T-096, go-live #25): kayıt → giriş → CV yükle → sonuç → kaynak → önbellek → analiz sil →
hesap sil.

Canlıya çıkış günü (18.01.2027) ve her deploy'dan sonra API'ye karşı çalıştırılır; web, masaüstü ve Android
denemelerinden önce arka ucun bütün akışı çalışıyor mu, bir komutla görülür. Sadece standart kütüphane kullanır.

    python eval/scripts/duman_testi.py --base https://api.cvnebakalim.com
    python eval/scripts/duman_testi.py --base http://127.0.0.1:8000 --role data-scientist \
        --pdf eval/dataset/synthetic/syn-008.pdf

- CV sentetiktir (karar #20); varsayılan `eval/dataset/synthetic/syn-004.pdf`.
- Hesap her çalıştırmada yeniden açılır (`duman+<zaman>@example.com`, şifre rastgele) ve sonunda silinir; adım
  yarıda kalsa da silme denenir. Şifre ve token ekrana yazılmaz.
- `--base` zorunludur: betik yanlışlıkla production'da hesap açmasın.
- Önbellek adımı (#294, T-056): aynı CV aynı pozisyon için tekrar yüklenir; sonuç kuyruğa girmeden `done` gelmeli ve
  ilk sonuçla aynı olmalı. İlan istatistiği boşsa backend önbelleği kullanmaz; o ortamda `--onbellek-yok`.
- Çıkış kodu 0: bütün adımlar geçti. 1: en az bir adım düştü (hangisi olduğu tabloda).
"""

from __future__ import annotations

import argparse
import json
import secrets
import sys
import time
import urllib.error
import urllib.request
import uuid
from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import DEFAULT_DATASET, use_utf8_stdout  # noqa: E402

DEFAULT_PDF = DEFAULT_DATASET / "synthetic" / "syn-004.pdf"
CONSENT_VERSION = "2026-12"  # karar #45; mobil ve web ile aynı
REQUIRED_CONSENTS = ("kvkk_aydinlatma", "kullanim_kosullari")
# Kuyrukta bekleme + işçinin 180 sn sınırı (production: analiz başına ~160 sn, #291 incelemesi).
ANALYSIS_TIMEOUT_S = 360
POLL_S = 3.0
USER_AGENT = "cvnebakalim-duman-testi/1.0"
HTTP_TIMEOUT_S = 30


class StepError(Exception):
    pass


@dataclass
class Response:
    status: int
    body: Any


@dataclass
class Client:
    base: str
    token: str | None = None
    timeout: float = HTTP_TIMEOUT_S

    def call(
        self, method: str, path: str, *, json_body: Any = None, data: bytes | None = None, content_type: str = ""
    ) -> Response:
        # Cloudflare, urllib'in varsayılan istemci adını 1010 ile reddediyor; betik kendini adıyla tanıtır (#361).
        headers = {"Accept": "application/json", "User-Agent": USER_AGENT}
        if json_body is not None:
            data = json.dumps(json_body).encode()
            content_type = "application/json"
        if content_type:
            headers["Content-Type"] = content_type
        if self.token:
            headers["Authorization"] = f"Bearer {self.token}"
        if not self.base.startswith(("http://", "https://")):
            raise StepError(f"adres http(s) olmalı: {self.base}")
        req = urllib.request.Request(  # noqa: S310 (şema yukarıda denetlendi)
            self.base.rstrip("/") + "/api/v1" + path, data=data, method=method, headers=headers
        )
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as resp:  # noqa: S310 (şema yukarıda denetlendi)
                return Response(resp.status, _json(resp.read()))
        except urllib.error.HTTPError as e:
            return Response(e.code, _json(e.read()))


def _json(raw: bytes) -> Any:
    try:
        return json.loads(raw) if raw else None
    except ValueError:
        return None


def multipart(fields: dict[str, str], file_field: str, filename: str, payload: bytes) -> tuple[bytes, str]:
    boundary = uuid.uuid4().hex
    parts = [
        f'--{boundary}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode() for k, v in fields.items()
    ]
    parts.append(
        f'--{boundary}\r\nContent-Disposition: form-data; name="{file_field}"; filename="{filename}"\r\n'
        "Content-Type: application/pdf\r\n\r\n".encode()
        + payload
        + b"\r\n"
    )
    parts.append(f"--{boundary}--\r\n".encode())
    return b"".join(parts), f"multipart/form-data; boundary={boundary}"


@dataclass
class Run:
    client: Client
    role: str
    pdf: bytes
    email: str
    password: str = field(default_factory=lambda: secrets.token_urlsafe(18))
    sleep: Callable[[float], None] = time.sleep
    timeout_s: float = ANALYSIS_TIMEOUT_S
    results: list[tuple[str, bool, float, str]] = field(default_factory=list)
    registered: bool = False
    deleted: bool = False
    analysis_id: str | None = None
    check_cache: bool = True

    def step(self, name: str, fn: Callable[[], str]) -> bool:
        start = time.monotonic()
        try:
            note, ok = fn(), True
        except StepError as e:
            note, ok = str(e), False
        except (urllib.error.URLError, TimeoutError, OSError) as e:
            note, ok = f"bağlantı hatası: {e}", False
        self.results.append((name, ok, time.monotonic() - start, note))
        return ok

    def expect(self, resp: Response, *codes: int) -> Any:
        if resp.status not in codes:
            code = resp.body.get("error", {}).get("code") if isinstance(resp.body, dict) else None
            raise StepError(f"HTTP {resp.status}" + (f" ({code})" if code else "") + f", beklenen {codes}")
        return resp.body

    # --- adımlar ---------------------------------------------------------------------------------------------------

    def ready(self) -> str:
        body = self.expect(self.client.call("GET", "/health/ready"), 200)
        if not isinstance(body, dict) or body.get("status") != "ready":
            raise StepError(f"hazır değil: {body}")
        return "ready"

    def role_id(self) -> int:
        roles = self.expect(self.client.call("GET", "/roles"), 200)
        for r in roles or []:
            if r.get("slug") == self.role:
                return int(r["id"])
        raise StepError(f"pozisyon yok: {self.role}")

    def register(self) -> str:
        consents = [{"consent_type": c, "version": CONSENT_VERSION} for c in REQUIRED_CONSENTS]
        body = {"email": self.email, "password": self.password, "full_name": "Duman Testi", "consents": consents}
        self.expect(self.client.call("POST", "/auth/register", json_body=body), 201)
        self.registered = True
        return self.email

    def login(self) -> str:
        body = self.expect(
            self.client.call("POST", "/auth/login", json_body={"email": self.email, "password": self.password}), 200
        )
        self.client.token = body["access_token"]
        return "token alındı"

    def upload(self, role_id: int) -> str:
        data, ctype = multipart({"target_role_id": str(role_id)}, "file", "duman-testi.pdf", self.pdf)
        body = self.expect(self.client.call("POST", "/analyses", data=data, content_type=ctype), 202)
        self.analysis_id = body["analysis_id"]
        return f"{body.get('status')}"

    def result(self) -> dict[str, Any]:
        deadline = time.monotonic() + self.timeout_s
        while True:
            body = self.expect(self.client.call("GET", f"/analyses/{self.analysis_id}"), 200)
            if body.get("status") == "done":
                return dict(body)
            if body.get("status") == "failed":
                code = (body.get("error") or {}).get("code")
                raise StepError(f"analiz başarısız: {code}")
            if time.monotonic() >= deadline:
                raise StepError(f"{self.timeout_s:.0f} sn içinde bitmedi (durum: {body.get('status')})")
            self.sleep(POLL_S)

    def cached(self, role_id: int, first: dict[str, Any]) -> str:
        """Aynı CV + pozisyon: backend sonucu kopyalar (POST yanıtı `done`), kopya ilk sonuçla aynıdır."""
        data, ctype = multipart({"target_role_id": str(role_id)}, "file", "duman-testi.pdf", self.pdf)
        body = self.expect(self.client.call("POST", "/analyses", data=data, content_type=ctype), 202)
        copy_id = body["analysis_id"]
        try:
            if body.get("status") != "done":
                raise StepError(f"önbellek kullanılmadı (durum: {body.get('status')}); ilan istatistiği boş olabilir")
            copy = self.expect(self.client.call("GET", f"/analyses/{copy_id}"), 200)
            if _fingerprint(copy) != _fingerprint(first):
                raise StepError("kopya ilk sonuçtan farklı")
            return "kuyruğa girmeden done, sonuç aynı"
        finally:
            # Kopya veya kuyruğa giren ikinci analiz hesapta kalmasın.
            self.client.call("DELETE", f"/analyses/{copy_id}")

    def delete_analysis(self) -> str:
        self.expect(self.client.call("DELETE", f"/analyses/{self.analysis_id}"), 204)
        self.expect(self.client.call("GET", f"/analyses/{self.analysis_id}"), 404)
        return "silindi, GET 404"

    def delete_account(self) -> str:
        self.expect(self.client.call("DELETE", "/users/me", json_body={"password": self.password}), 204)
        self.deleted = True
        self.client.token = None
        resp = self.client.call("POST", "/auth/login", json_body={"email": self.email, "password": self.password})
        self.expect(resp, 401)
        return "silindi, giriş 401"

    def run(self) -> bool:
        found: dict[str, Any] = {}
        try:
            if not self.step("API hazır (/health/ready)", self.ready):
                return False
            if not self.step("Pozisyon listesi", lambda: f"id {found.setdefault('role', self.role_id())}"):
                return False
            if not self.step("Kayıt", self.register) or not self.step("Giriş", self.login):
                return False
            if not self.step("CV yükleme", lambda: self.upload(found["role"])):
                return False
            if not self.step("Sonuç", lambda: _summary(found.setdefault("result", self.result()))):
                return False
            self.step("Kaynak önerisi", lambda: _resources(found["result"]))
            if self.check_cache:
                self.step("Sonuç önbelleği", lambda: self.cached(found["role"], found["result"]))
            self.step("Analizi silme", self.delete_analysis)
            return all(ok for _, ok, _, _ in self.results)
        finally:
            if self.registered and not self.deleted:
                self.step("Hesabı silme", self.delete_account)

    def ok(self) -> bool:
        return bool(self.results) and all(ok for _, ok, _, _ in self.results) and (self.deleted or not self.registered)


def _summary(result: dict[str, Any]) -> str:
    present, missing = result.get("present_skills") or [], result.get("missing_skills") or []
    if not present:
        raise StepError("bulunan yetkinlik yok")
    score = result.get("match_score")
    return f"uyum {score}, bulunan {len(present)}, eksik {len(missing)}"


def _fingerprint(result: dict[str, Any]) -> tuple[Any, ...]:
    """Sonucun kopyada aynı kalması gereken kısmı (kimlik ve tarih alanları hariç)."""
    present = sorted(p.get("skill", "") for p in result.get("present_skills") or [])
    missing = [
        (m.get("skill"), [r.get("resource_id", r.get("url")) for r in m.get("resources") or []])
        for m in result.get("missing_skills") or []
    ]
    return result.get("match_score"), tuple(present), tuple(str(m) for m in missing)


def _resources(result: dict[str, Any]) -> str:
    links = [r for m in result.get("missing_skills") or [] for r in m.get("resources") or []]
    if not links:
        raise StepError("eksik yetkinliklerde kaynak yok")
    bad = [r for r in links if not str(r.get("url", "")).startswith("https://")]
    if bad:
        raise StepError(f"https olmayan bağlantı: {len(bad)}")
    return f"{len(links)} kaynak"


def report(run: Run) -> str:
    lines = ["| Adım | Sonuç | Süre (sn) | Not |", "|---|---|---|---|"]
    lines += [f"| {n} | {'✓' if ok else '✗'} | {d:.1f} | {note} |" for n, ok, d, note in run.results]
    return "\n".join(lines)


def main(argv: list[str] | None = None, *, sleep: Callable[[float], None] = time.sleep) -> int:
    use_utf8_stdout()
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0] if __doc__ else None)
    p.add_argument("--base", required=True, help="API kök adresi, ör. https://api.cvnebakalim.com")
    p.add_argument("--role", default="backend-developer", help="hedef pozisyon slug'ı")
    p.add_argument("--pdf", type=Path, default=DEFAULT_PDF, help="sentetik CV (PDF)")
    p.add_argument("--email", help="hesap e-postası (varsayılan: duman+<zaman>@example.com)")
    p.add_argument(
        "--onbellek-yok",
        dest="check_cache",
        action="store_false",
        help="sonuç önbelleği adımını atla (ilan istatistiği boş ortam)",
    )
    p.add_argument("--timeout", type=float, default=ANALYSIS_TIMEOUT_S, help="analiz için en fazla bekleme (sn)")
    args = p.parse_args(argv)
    email = args.email or f"duman+{time.strftime('%Y%m%d%H%M%S')}-{secrets.token_hex(3)}@example.com"
    run = Run(
        Client(args.base),
        args.role,
        args.pdf.read_bytes(),
        email,
        sleep=sleep,
        timeout_s=args.timeout,
        check_cache=args.check_cache,
    )
    run.run()
    print(report(run))
    ok = run.ok()
    print("\nSONUÇ: " + ("geçti" if ok else "DÜŞTÜ"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
