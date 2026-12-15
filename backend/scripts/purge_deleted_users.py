"""Saklama süresi dolan kayıtları siler (T-049; docs/go-live.md, "Rutin operasyonlar", günlük).

Hesap ve analiz silme anında kalıcıdır (#214); eski 30 gün kuralından kalan silinmiş satırlar da hemen silinir.

Ayrıca (T-065): süresi dolmuş oturum/bağlantı token'ları ve
180 günden eski işlem kayıtları (audit_logs).

Kullanım (backend/ klasöründe):
    python scripts/purge_deleted_users.py

Bağlı kayıtlar (oturumlar, onaylar, analizler) CASCADE ile silinir; audit_logs kayıtları kalır, kişi bağı kopar.
Zamanlama Celery beat'e (T-039) bağlanana kadar sunucuda günlük cron ile çalıştırılır.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # backend/ (app paketi)

from app.db.session import get_sessionmaker  # noqa: E402
from app.services.users import purge_deleted_users, purge_expired_records  # noqa: E402


def main() -> int:
    with get_sessionmaker()() as session:
        count = purge_deleted_users(session)
        tokens, logs = purge_expired_records(session)
    print(f"Kalıcı silinen hesap: {count} · süresi dolan token: {tokens} · eski işlem kaydı: {logs}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
