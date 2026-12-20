import logging
import smtplib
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

    def starttls(self, context: object = None) -> None:
        self.calls.append("starttls")

    def login(self, user: str, password: str) -> None:
        self.calls.append(f"login:{user}:{password}")

    def send_message(self, msg: MimeMessage) -> None:
        self.calls.append("send")
        self.sent.append(msg)


@pytest.fixture
def fake_smtp(monkeypatch: pytest.MonkeyPatch) -> type[FakeSmtp]:
    FakeSmtp.instances = []
    monkeypatch.setattr(smtplib, "SMTP", FakeSmtp)
    monkeypatch.setattr(smtplib, "SMTP_SSL", FakeSmtp)
    return FakeSmtp


def smtp_settings(**extra: object) -> Settings:
    values: dict[str, object] = {
        "environment": "test",
        "smtp_host": "smtp.saglayici.test",
        "smtp_username": "kullanici",
        "smtp_password": "gizli",
        "smtp_from": "Cv'ne Bakalım! <noreply@saglayici.test>",
    }
    values.update(extra)
    return Settings(_env_file=None, **values)  # type: ignore[arg-type]


def test_smtp_starttls_login_and_message(fake_smtp: type[FakeSmtp]) -> None:
    sender = SmtpEmailSender(smtp_settings())
    sender.send(
        EmailMessage(to="a@example.com", subject="Cv'ne Bakalım! · Şifre sıfırlama", body="Bağlantı: x", link="x")
    )
    smtp = fake_smtp.instances[0]
    assert (smtp.host, smtp.port, smtp.timeout) == ("smtp.saglayici.test", 587, 10.0)
    assert smtp.calls == ["starttls", "login:kullanici:gizli", "send", "quit"]
    msg = smtp.sent[0]
    assert msg["To"] == "a@example.com"
    assert msg["From"] == "Cv'ne Bakalım! <noreply@saglayici.test>"
    assert msg["Subject"] == "Cv'ne Bakalım! · Şifre sıfırlama"
    assert msg["Message-ID"].endswith("@saglayici.test>")
    assert msg.get_content().strip() == "Bağlantı: x"


def test_smtp_ssl_without_login(fake_smtp: type[FakeSmtp]) -> None:
    sender = SmtpEmailSender(smtp_settings(smtp_security="ssl", smtp_port=465, smtp_username=None, smtp_password=None))
    sender.send(message(1))
    assert fake_smtp.instances[0].port == 465
    assert fake_smtp.instances[0].calls == ["send", "quit"]


def test_smtp_failure_is_logged_without_address(
    monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture
) -> None:
    def refuse(*args: object, **kwargs: object) -> None:
        raise ConnectionRefusedError("bağlanılamadı")

    monkeypatch.setattr(smtplib, "SMTP", refuse)
    with caplog.at_level(logging.ERROR):
        SmtpEmailSender(smtp_settings()).send(message(1))  # istisna yukarı çıkmaz
    assert "ConnectionRefusedError" in caplog.text
    assert "a@example.com" not in caplog.text and "token=" not in caplog.text


def test_smtp_from_required() -> None:
    with pytest.raises(ValidationError):
        smtp_settings(smtp_from=None)


def test_build_email_sender_picks_smtp_only_when_configured(caplog: pytest.LogCaptureFixture) -> None:
    assert isinstance(build_email_sender(smtp_settings()), SmtpEmailSender)
    assert isinstance(build_email_sender(Settings(_env_file=None, environment="test")), OutboxEmailSender)
    with caplog.at_level(logging.WARNING):
        sender = build_email_sender(Settings(_env_file=None, environment="staging", jwt_secret="x" * 40))
    assert isinstance(sender, OutboxEmailSender)
    assert "SMTP_HOST ayarlanmamış" in caplog.text
