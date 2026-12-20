"""E-posta gönderimi.

- `SmtpEmailSender`: SMTP_HOST verilmişse kullanılır (go-live #26). Sağlayıcıdan bağımsızdır; işlemsel e-posta
  servisinin SMTP bilgileriyle çalışır. Gönderim hatası isteği bozmaz: kayıt ve şifre sıfırlama isteği yine başarılı
  döner, hata loglanır (alıcı adresi loga yazılmaz). Kullanıcı "Şifremi unuttum" ile yeni bağlantı isteyebilir.
- `OutboxEmailSender`: SMTP yoksa iletiler bellekte tutulur; testler ve test kullanıcısı betiği bağlantıları
  buradan okur. Sadece `local` ortamında bağlantı loga da yazılır (geliştirici tıklayabilsin diye); başka ortamda asla.
"""

import logging
import smtplib
import ssl
from collections import deque
from dataclasses import dataclass
from email.message import EmailMessage as MimeMessage
from email.utils import make_msgid
from typing import TYPE_CHECKING, Protocol

if TYPE_CHECKING:
    from app.core.config import Settings

logger = logging.getLogger(__name__)

# İletiler tek kullanımlık bağlantı taşır ve API sürekli çalışır: bellekte sınırsız birikmesin.
OUTBOX_LIMIT = 100


@dataclass(frozen=True)
class EmailMessage:
    to: str
    subject: str
    body: str
    link: str


class EmailSender(Protocol):
    def send(self, message: EmailMessage) -> None: ...


class OutboxEmailSender:
    def __init__(self, *, log_links: bool = False) -> None:
        self.outbox: deque[EmailMessage] = deque(maxlen=OUTBOX_LIMIT)
        self._log_links = log_links

    def send(self, message: EmailMessage) -> None:
        self.outbox.append(message)
        if self._log_links:
            # Alıcı adresi log maskeleme filtresinden geçer; bağlantı sadece local ortamda yazılır.
            logger.info("E-posta (outbox, sadece local): %s → %s", message.subject, message.link)
        else:
            logger.info("E-posta outbox'a eklendi: %s", message.subject)


class SmtpEmailSender:
    def __init__(self, settings: "Settings") -> None:
        if not settings.smtp_host or not settings.smtp_from:
            raise ValueError("SMTP_HOST ve SMTP_FROM gerekli")
        self._host = settings.smtp_host
        self._port = settings.smtp_port
        self._security = settings.smtp_security
        self._username = settings.smtp_username
        self._password = settings.smtp_password.get_secret_value() if settings.smtp_password else None
        self._sender = settings.smtp_from
        self._timeout = settings.smtp_timeout_s

    def build(self, message: EmailMessage) -> MimeMessage:
        mime = MimeMessage()
        mime["From"] = self._sender
        mime["To"] = message.to
        mime["Subject"] = message.subject
        mime["Message-ID"] = make_msgid(domain=self._sender.rsplit("@", 1)[-1].strip(" >"))
        mime.set_content(message.body)  # düz metin, UTF-8; bağlantı metnin içinde
        return mime

    def send(self, message: EmailMessage) -> None:
        mime = self.build(message)
        context = ssl.create_default_context()
        try:
            if self._security == "ssl":
                with smtplib.SMTP_SSL(self._host, self._port, timeout=self._timeout, context=context) as smtp:
                    self._deliver(smtp, mime)
            else:
                with smtplib.SMTP(self._host, self._port, timeout=self._timeout) as smtp:
                    smtp.starttls(context=context)
                    self._deliver(smtp, mime)
        except (OSError, smtplib.SMTPException) as exc:
            # Alıcı adresi ve bağlantı loga yazılmaz; sadece konu ve hata türü.
            logger.error("E-posta gönderilemedi (%s): %s", message.subject, type(exc).__name__)
            return
        logger.info("E-posta gönderildi: %s", message.subject)

    def _deliver(self, smtp: smtplib.SMTP, mime: MimeMessage) -> None:
        if self._username and self._password:
            smtp.login(self._username, self._password)
        smtp.send_message(mime)
