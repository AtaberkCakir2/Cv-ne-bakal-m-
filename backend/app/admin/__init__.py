"""Yönetim paneli (T-063): SQLAdmin ile kaynak havuzu, ilan kaynakları, toplama çalışmaları ve istatistikler.

`/admin` altında açılır, sadece `role = admin` kullanıcılar girer (go-live #14). Production'da ayrıca Cloudflare
Access arkasındadır ve Access belgesi panelde de doğrulanır (app/admin/access.py, README.md). Kişisel veri
gösterilmez: kullanıcı, analiz ve CV tabloları panelde yok.
"""

import base64
from pathlib import Path

from fastapi import FastAPI
from sqladmin import Admin
from sqladmin.i18n import I18nConfig
from sqlalchemy.orm import Session, sessionmaker
from starlette.middleware import Middleware

from app.admin.access import AccessConfig, AccessGuard, config_from_env
from app.admin.audit import AdminAuditBackend
from app.admin.auth import AdminAuth
from app.admin.views import JobSourceAdmin, ResourceAdmin, ScrapeRunAdmin, StatsView
from app.core.config import Settings
from app.core.rate_limit import RateLimiter

BASE_URL = "/admin"
TEMPLATES = Path(__file__).parent / "templates"
# Sekme simgesi: tanıtım sayfasıyla aynı logo (infra/landing/favicon.svg kopyası). Ayrı dosya yolu ve rota gerekmesin
# diye sayfaya gömülür (~1 KB); panel api'nin katı CSP kuralından muaf (infra/guvenlik.md).
_LOGO = (Path(__file__).parent / "logo.svg").read_bytes()
FAVICON_URL = "data:image/svg+xml;base64," + base64.b64encode(_LOGO).decode()


def mount_admin(
    app: FastAPI,
    settings: Settings,
    maker: sessionmaker[Session],
    access: AccessConfig | None = None,
) -> Admin:
    """Paneli `app`'e bağlar. Veritabanına ilk istekte bağlanılır (engine tembel kurulur).

    `access` verilmezse Cloudflare Access ayarı ortam değişkenlerinden okunur (app/admin/access.py).
    """
    access = access or config_from_env()

    def limiter() -> RateLimiter | None:
        # Sınırlayıcı create_app'te app.state'e konur; panel ayrı bir alt uygulama olduğu için buradan okunur.
        found: RateLimiter | None = getattr(app.state, "rate_limiter", None)
        return found

    admin = Admin(
        app,
        session_maker=maker,
        base_url=BASE_URL,
        title="Cv'ne Bakalım! Yönetim",
        favicon_url=FAVICON_URL,
        # İlk sıradaki en dış katmandır: Access belgesi oturum ve giriş sayfasından önce kontrol edilir.
        middlewares=[Middleware(AccessGuard, config=access, required=settings.is_production)],
        templates_dir=str(TEMPLATES),
        authentication_backend=AdminAuth(settings, maker, limiter),
        audit_backend=AdminAuditBackend(maker),
        # Arayüz her zaman Türkçe: tarayıcı dili ve dil çerezi dikkate alınmaz.
        i18n_config=I18nConfig(default_locale="tr", language_cookie_name=None, language_header_name=None),
    )
    admin.add_view(StatsView)
    admin.add_view(ResourceAdmin)
    admin.add_view(JobSourceAdmin)
    admin.add_view(ScrapeRunAdmin)
    return admin
