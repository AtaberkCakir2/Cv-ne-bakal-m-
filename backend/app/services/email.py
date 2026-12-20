"""E-posta gönderimi.

- `SmtpEmailSender`: SMTP_HOST verilmişse kullanılır (go-live #26). Sağlayıcıdan bağımsızdır; işlemsel e-posta
  servisinin SMTP bilgileriyle çalışır. Gönderim istekten ayrı, küçük bir iş parçacığı havuzunda yapılır: yavaş
  sağlayıcı API'yi kilitlemez ve "Şifremi unuttum" yanıt süresi hesabın var olup olmadığını belli etmez. Gönderim
  hatası isteği bozmaz, hata loglanır (alıcı adresi ve bağlantı loga yazılmaz); kullanıcı "Şifremi unuttum" ile yeni
  bağlantı isteyebilir. Aynı adrese dakikada 1, saatte 5 iletiden fazlası gönderilmez (kutu doldurma, kota).
- `OutboxEmailSender`: SMTP yoksa iletiler bellekte tutulur; testler ve test kullanıcısı betiği bağlantıları
  buradan okur. Sadece `local` ortamında bağlantı loga da yazılır (geliştirici tıklayabilsin diye); başka ortamda asla.
"""

import hashlib
import logging
import smtplib
import ssl
import threading
import time
from collections import deque
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from email.message import EmailMessage as MimeMessage
from email.utils import formatdate, make_msgid, parseaddr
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


# Alıcı başına sınır (aynı adrese): en az bu kadar saniye arayla ve bir saatte en fazla bu kadar ileti.
RECIPIENT_MIN_INTERVAL_S = 60.0
RECIPIENT_MAX_PER_HOUR = 5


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
        self._domain = parseaddr(settings.smtp_from)[1].rpartition("@")[2]
        self._timeout = settings.smtp_timeout_s
        self._executor = ThreadPoolExecutor(max_workers=2, thread_name_prefix="smtp")
        # Adresin SHA-256'sı → son gönderim zamanları (adres bellekte de düz tutulmaz).
        self._sent: dict[str, deque[float]] = {}
        self._lock = threading.Lock()

    def build(self, message: EmailMessage) -> MimeMessage:
        mime = MimeMessage()
        mime["From"] = self._sender
        mime["To"] = message.to
        mime["Subject"] = message.subject
        mime["Date"] = formatdate(localtime=False, usegmt=True)
        mime["Message-ID"] = make_msgid(domain=self._domain)
        # Düz metin, UTF-8; quoted-printable: 8BITMIME bildirmeyen sunucularda da bozulmaz. Bağlantı metnin içinde.
        mime.set_content(message.body, cte="quoted-printable")
        return mime

    def send(self, message: EmailMessage) -> None:
        """İletiyi kuyruğa atar ve hemen döner; gönderim arka planda (`send_now`)."""
        if not self._allow(message.to):
            logger.warning("E-posta gönderilmedi, alıcı sınırı aşıldı: %s", message.subject)
            return
        self._executor.submit(self.send_now, message)

    def send_now(self, message: EmailMessage) -> None:
        """Gönderir; hiçbir hatayı yukarı atmaz (arka planda çalışır, istek çoktan dönmüştür)."""
        try:
            mime = self.build(message)
            context = ssl.create_default_context()
            if self._security == "ssl":
                with smtplib.SMTP_SSL(self._host, self._port, timeout=self._timeout, context=context) as smtp:
                    self._deliver(smtp, mime)
            else:
                with smtplib.SMTP(self._host, self._port, timeout=self._timeout) as smtp:
                    smtp.starttls(context=context)
                    self._deliver(smtp, mime)
        except Exception as exc:  # noqa: BLE001 — arka plan işi; ne olursa olsun loglanıp bırakılır
            # Alıcı adresi ve bağlantı loga yazılmaz; konu, hata türü ve varsa SMTP kodu.
            code = getattr(exc, "smtp_code", None)
            logger.error(
                "E-posta gönderilemedi (%s): %s%s", message.subject, type(exc).__name__, f" {code}" if code else ""
            )
            return
        logger.info("E-posta gönderildi: %s", message.subject)

    def close(self) -> None:
        """Kuyruktaki iletileri gönderip havuzu kapatır (uygulama kapanırken)."""
        self._executor.shutdown(wait=True)

    def _allow(self, address: str) -> bool:
        key = hashlib.sha256(address.strip().lower().encode()).hexdigest()
        now = time.monotonic()
        with self._lock:
            times = self._sent.setdefault(key, deque())
            while times and now - times[0] > 3600:
                times.popleft()
            if (times and now - times[-1] < RECIPIENT_MIN_INTERVAL_S) or len(times) >= RECIPIENT_MAX_PER_HOUR:
                return False
            times.append(now)
            # Eski kayıtlar sınırsız birikmesin: bir saatten eski girişleri olan anahtarlar ara ara temizlenir.
            if len(self._sent) > 10_000:
                self._sent = {k: v for k, v in self._sent.items() if v and now - v[-1] <= 3600}
            return True

    def _deliver(self, smtp: smtplib.SMTP, mime: MimeMessage) -> None:
        if self._username and self._password:
            smtp.login(self._username, self._password)
        smtp.send_message(mime)
