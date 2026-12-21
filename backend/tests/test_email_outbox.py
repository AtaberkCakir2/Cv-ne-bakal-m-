import logging
import smtplib
import ssl
import threading
import time
from email.message import EmailMessage as MimeMessage

import pytest
from pydantic import ValidationError

from app.core.config import Settings
from app.main import build_email_sender
from app.services.email import OUTBOX_LIMIT, EmailMessage, OutboxEmailSender, SmtpEmailSender


def message(number: int) -> EmailMessage:
    return EmailMessage(to="a@example.com", subject="Konu", body="Metin", link=f"https://x.test/?token={number}")


def test_outbox_keeps_only_the_latest_messages() -> None:
    sender = OutboxEmailSender()
    for number in range(OUTBOX_LIMIT + 5):
        sender.send(message(number))
    assert len(sender.outbox) == OUTBOX_LIMIT
    assert sender.outbox[0] == message(5)
    assert sender.outbox[-1] == message(OUTBOX_LIMIT + 4)


# --- SMTP (go-live #26)


class FakeSmtp:
    """smtplib.SMTP / SMTP_SSL yerine: ağa çıkmadan çağrıları kaydeder."""

    instances: list["FakeSmtp"] = []

    def __init__(self, host: str, port: int, timeout: float, context: object = None) -> None:
        self.host, self.port, self.timeout = host, port, timeout
        self.calls: list[str] = []
        self.sent: list[MimeMessage] = []
        FakeSmtp.instances.append(self)

    def __enter__(self) -> "FakeSmtp":
        return self

    def __exit__(self, *exc: object) -> None:
        self.calls.append("quit")

    def starttls(self, context: ssl.SSLContext | None = None) -> None:
        assert context is not None and context.check_hostname and context.verify_mode == ssl.CERT_REQUIRED
        self.calls.append("starttls")

    def login(self, user: str, password: str) -> None:
        self.calls.append(f"login:{user}:{password}")

    def send_message(self, msg: MimeMessage) -> None:
        msg.as_bytes()  # gerçek gönderimdeki gibi metne dökülsün: kodlama hataları testte görünsün
        self.calls.append("send")
        self.sent.append(msg)


@pytest.fixture
def fake_smtp(monkeypatch: pytest.MonkeyPatch) -> type[FakeSmtp]:
    FakeSmtp.instances = []
    monkeypatch.setattr(smtplib, "SMTP", FakeSmtp)
    monkeypatch.setattr(smtplib, "SMTP_SSL", FakeSmtp)
    return FakeSmtp


def smtp_settings(**extra: object) -> Settings:
    # Kabukta/CI'da SMTP_* tanımlı olsa da sonuç değişmesin: bütün SMTP alanları açıkça verilir.
    values: dict[str, object] = {
        "environment": "test",
        "smtp_host": "smtp.saglayici.test",
        "smtp_port": 587,
        "smtp_security": "starttls",
        "smtp_username": "kullanici",
        "smtp_password": "gizli",
        "smtp_from": "Cv'ne Bakalım! <noreply@saglayici.test>",
    }
    values.update(extra)
    return Settings(_env_file=None, **values)  # type: ignore[arg-type]


def no_smtp_settings(**extra: object) -> Settings:
    return Settings(_env_file=None, smtp_host=None, **extra)  # type: ignore[arg-type]


def test_smtp_starttls_login_and_message(fake_smtp: type[FakeSmtp]) -> None:
    sender = SmtpEmailSender(smtp_settings())
    sender.send_now(
        EmailMessage(to="a@example.com", subject="Cv'ne Bakalım! · Şifre sıfırlama", body="Bağlantı: x", link="x")
    )
    smtp = fake_smtp.instances[0]
    assert (smtp.host, smtp.port, smtp.timeout) == ("smtp.saglayici.test", 587, 10.0)
    assert smtp.calls == ["starttls", "login:kullanici:gizli", "send", "quit"]
    msg = smtp.sent[0]
    assert msg["To"] == "a@example.com"
    assert msg["From"] == "Cv'ne Bakalım! <noreply@saglayici.test>"
    assert msg["Subject"] == "Cv'ne Bakalım! · Şifre sıfırlama"
    assert msg["Date"]
    assert msg["Message-ID"].endswith("@saglayici.test>")
    assert msg["Content-Transfer-Encoding"] == "quoted-printable"
    assert msg.get_content().strip() == "Bağlantı: x"


def test_smtp_ssl_without_login_and_plain_from(fake_smtp: type[FakeSmtp]) -> None:
    settings = smtp_settings(
        smtp_security="ssl", smtp_port=465, smtp_username=None, smtp_password=None, smtp_from="noreply@alan.test"
    )
    SmtpEmailSender(settings).send_now(message(1))
    assert fake_smtp.instances[0].port == 465
    assert fake_smtp.instances[0].calls == ["send", "quit"]
    assert fake_smtp.instances[0].sent[0]["Message-ID"].endswith("@alan.test>")


def test_send_queues_and_returns_immediately(monkeypatch: pytest.MonkeyPatch) -> None:
    # Sağlayıcı yavaşken istek beklemez: send() kuyruğa atar, gönderim arka planda.
    gate = threading.Event()
    delivered: list[str] = []

    class SlowSmtp(FakeSmtp):
        def send_message(self, msg: MimeMessage) -> None:
            gate.wait(5)
            delivered.append(str(msg["Subject"]))

    monkeypatch.setattr(smtplib, "SMTP", SlowSmtp)
    sender = SmtpEmailSender(smtp_settings())
    started = time.monotonic()
    sender.send(message(1))
    assert time.monotonic() - started < 0.5
    assert delivered == []
    gate.set()
    sender.close()  # kuyruktakiler gönderilip havuz kapanır
    assert delivered == ["Konu"]


@pytest.mark.parametrize(
    "error",
    [
        ConnectionRefusedError("bağlanılamadı"),
        smtplib.SMTPAuthenticationError(535, b"kimlik"),
        smtplib.SMTPRecipientsRefused({}),
        UnicodeEncodeError("ascii", "ş", 0, 1, "ascii dışı"),
    ],
)
def test_smtp_failure_is_logged_without_address(
    monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture, error: Exception
) -> None:
    class FailingSmtp(FakeSmtp):
        def login(self, user: str, password: str) -> None:
            raise error

    monkeypatch.setattr(smtplib, "SMTP", FailingSmtp)
    with caplog.at_level(logging.ERROR):
        SmtpEmailSender(smtp_settings()).send_now(message(1))  # istisna yukarı çıkmaz
    assert type(error).__name__ in caplog.text
    assert "a@example.com" not in caplog.text and "token=" not in caplog.text


def test_bad_header_does_not_raise(fake_smtp: type[FakeSmtp], caplog: pytest.LogCaptureFixture) -> None:
    with caplog.at_level(logging.ERROR):
        bad = EmailMessage(to="a@example.com", subject="Konu\r\nBcc: x@example.com", body="Metin", link="x")
        SmtpEmailSender(smtp_settings()).send_now(bad)
    assert fake_smtp.instances == []
    assert "gönderilemedi" in caplog.text


def test_recipient_limit(fake_smtp: type[FakeSmtp], caplog: pytest.LogCaptureFixture) -> None:
    sender = SmtpEmailSender(smtp_settings())
    with caplog.at_level(logging.WARNING):
        sender.send(message(1))
        sender.send(message(2))  # aynı adrese 60 sn içinde ikinci ileti gitmez
        sender.send(EmailMessage(to="b@example.com", subject="Konu", body="Metin", link="y"))
    sender.close()
    assert sorted(str(i.sent[0]["To"]) for i in fake_smtp.instances) == ["a@example.com", "b@example.com"]
    assert "alıcı sınırı" in caplog.text


@pytest.mark.parametrize(
    ("extra", "hata"),
    [
        ({"smtp_from": None}, "SMTP_FROM"),
        ({"smtp_from": "adres-yok"}, "SMTP_FROM"),
        ({"smtp_password": None}, "birlikte"),
        ({"environment": "staging", "jwt_secret": "x" * 40, "frontend_url": "http://app.test"}, "FRONTEND_URL"),
    ],
)
def test_smtp_settings_are_validated(extra: dict[str, object], hata: str) -> None:
    with pytest.raises(ValidationError, match=hata):
        smtp_settings(**extra)


def test_build_email_sender_picks_smtp_only_when_configured(caplog: pytest.LogCaptureFixture) -> None:
    assert isinstance(build_email_sender(smtp_settings()), SmtpEmailSender)
    assert isinstance(build_email_sender(no_smtp_settings(environment="test")), OutboxEmailSender)
    with caplog.at_level(logging.WARNING):
        sender = build_email_sender(no_smtp_settings(environment="staging", jwt_secret="x" * 40))
    assert isinstance(sender, OutboxEmailSender)
    assert "SMTP_HOST ayarlanmamış" in caplog.text
