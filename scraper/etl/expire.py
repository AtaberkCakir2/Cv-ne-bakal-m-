"""Süresi dolan ilanların pasife alınması (scraper/kaynak-uygunluk.md kural 9).

Yayın tarihi `MAX_AGE_MONTHS` aydan eski aktif ilan her gece pasife alınır (Ataberk'in kararı, 08.12.2026). Yayın
tarihi bilinmeyen ilanda veritabanına eklendiği gün sayılır. İlan silinmez ve yeniden aktif yapılmaz; pasif ilan
embedding, eşleştirme ve talep istatistiğine girmez. `role_skill_stats` zaten son 6 ayı sayar; bu sınır eşleştirmede
kullanılan ilan havuzunun sınırıdır.
"""

import calendar
from datetime import date

from app.db.models import JobPosting
from sqlalchemy import Date, cast, func, update
from sqlalchemy.orm import Session

MAX_AGE_MONTHS = 10


def months_before(day: date, months: int) -> date:
    """`day`'den `months` ay önceki gün; o ayda o gün yoksa ayın son günü (31.12 − 10 ay = 29/28.02)."""
    year, month0 = divmod(day.year * 12 + day.month - 1 - months, 12)
    month = month0 + 1
    return date(year, month, min(day.day, calendar.monthrange(year, month)[1]))


def deactivate_expired(session: Session, today: date | None = None, months: int = MAX_AGE_MONTHS) -> int:
    """Sınırı geçen aktif ilanları pasife alır, kaç ilan kapandığını döner."""
    cutoff = months_before(today or date.today(), months)
    published = func.coalesce(JobPosting.posted_at, cast(JobPosting.created_at, Date))
    closed = session.scalars(
        update(JobPosting)
        .where(JobPosting.is_active, published < cutoff)
        .values(is_active=False)
        .returning(JobPosting.id)
    ).all()
    session.commit()
    return len(closed)
