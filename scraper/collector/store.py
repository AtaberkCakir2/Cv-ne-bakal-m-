"""İlanları job_postings'e yazar; her çalışma scrape_runs'a kaydedilir.

Tekrar kayıt iki yoldan engellenir: aynı kaynakta aynı external_id ve farklı kaynaklarda aynı metin
(content_hash). İkisi de veritabanındaki unique kısıtlarla; çakışan satır sessizce atlanıp `duplicates` sayılır.
"""

from collections.abc import Iterable, Iterator
from dataclasses import dataclass
from datetime import UTC, datetime
from decimal import Decimal
from itertools import islice

from app.db.enums import LangCode, ScrapeStatus, SourceType
from app.db.models import JobPosting, JobSource, ScrapeRun
from sqlalchemy import func, select, update
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.exc import StatementError
from sqlalchemy.orm import Session

from collector.posting import Posting, SourceInfo

BATCH_SIZE = 200
MAX_ERROR_LOG = 2000
# Yarıda kesilen çalışmanın error_log'u. last_run() kesilen toplamayı bundan tanır; metin değişirse eski satırlar
# normal hata sayılır.
INTERRUPTED = "Yarıda kesildi: işçi toplama sürerken kapandı"


@dataclass
class RunResult:
    fetched: int = 0
    inserted: int = 0
    duplicates: int = 0


def ensure_source(session: Session, info: SourceInfo) -> JobSource:
    """Kaynak satırını oluşturur veya günceller. Buraya gelen her kaynak uygunluk tablosunda ✅ (tos_checked)."""
    source = session.scalar(select(JobSource).where(JobSource.name == info.name))
    if source is None:
        source = JobSource(name=info.name)
        session.add(source)
    source.type = SourceType(info.type)
    source.base_url = info.base_url
    source.rate_limit_sec = Decimal(str(info.rate_limit_sec))
    source.tos_checked = True
    source.is_active = True
    session.flush()
    return source


def error_summary(exc: Exception) -> str:
    """scrape_runs.error_log için kısa özet. İlan metni (kişisel veri içerebilir) asla yazılmaz.

    SQLAlchemy hatalarının metni SQL'i ve parametreleri (ilan metni dahil) içerir; onlarda sadece hata türleri yazılır.
    """
    if isinstance(exc, StatementError):
        return f"{type(exc).__name__}: {type(exc.orig).__name__}"[:MAX_ERROR_LOG]
    return f"{type(exc).__name__}: {exc}"[:MAX_ERROR_LOG]


def _batches(postings: Iterable[Posting]) -> Iterator[list[Posting]]:
    it = iter(postings)
    while batch := list(islice(it, BATCH_SIZE)):
        yield batch


def save_postings(
    session: Session,
    source_id: int,
    postings: Iterable[Posting],
    *,
    active: bool = True,
    result: RunResult | None = None,
) -> RunResult:
    # Sonuç yerinde güncellenir: kaynak yarıda hata verirse çağıran, o ana kadar yazılanları bilir.
    result = result if result is not None else RunResult()
    for batch in _batches(postings):
        rows = [
            {
                "source_id": source_id,
                "external_id": p.external_id,
                "url": p.url,
                "title_raw": p.title_raw,
                "company": p.company,
                "location": p.location,
                "description_clean": p.description_clean,
                "language": LangCode(p.language),
                "posted_at": p.posted_at,
                "content_hash": p.content_hash,
                "is_active": active,
            }
            for p in batch
        ]
        inserted = session.scalars(insert(JobPosting).values(rows).on_conflict_do_nothing().returning(JobPosting.id))
        count = len(inserted.all())
        result.fetched += len(batch)
        result.inserted += count
        result.duplicates += len(batch) - count
        session.commit()  # uzun toplamada yarıda kesilirse eldeki partiler kaybolmasın
    return result


def run_import(session: Session, info: SourceInfo, postings: Iterable[Posting], *, active: bool = True) -> RunResult:
    """Bir kaynağın içe aktarımı; başarısız olsa da scrape_runs'a kaydedilir."""
    source = ensure_source(session, info)
    run = ScrapeRun(source_id=source.id, started_at=datetime.now(UTC), status=ScrapeStatus.RUNNING)
    session.add(run)
    session.commit()
    result = RunResult()
    try:
        save_postings(session, source.id, postings, active=active, result=result)
        run.status = ScrapeStatus.SUCCESS
    except Exception as exc:
        session.rollback()
        # Önceki partiler commit'lendi: bir kısmı yazıldıysa partial, hiç yazılmadıysa failed.
        run.status = ScrapeStatus.PARTIAL if result.fetched else ScrapeStatus.FAILED
        run.errors = 1
        run.error_log = error_summary(exc)
        raise
    finally:
        run.fetched, run.inserted, run.duplicates = result.fetched, result.inserted, result.duplicates
        run.finished_at = datetime.now(UTC)
        session.add(run)
        session.commit()
    return result


@dataclass(frozen=True)
class LastRun:
    started_at: datetime
    interrupted: bool  # işçi bu çalışma sürerken kapandı: gece zinciri tamamlanmadı


def last_run(session: Session) -> LastRun | None:
    """En son başlayan çalışma. Kaynaklar sırayla toplandığı için gecenin yarıda kesildiğini son satır gösterir:
    kesilmeden önce biten kaynakların satırları `success` kalır, onlara bakıp gece tamamlandı denemez.
    """
    row = session.execute(
        select(ScrapeRun.started_at, ScrapeRun.status, ScrapeRun.error_log)
        .order_by(ScrapeRun.started_at.desc(), ScrapeRun.id.desc())
        .limit(1)
    ).first()
    if row is None:
        return None
    closed = row.status == ScrapeStatus.FAILED and row.error_log == INTERRUPTED
    return LastRun(row.started_at, closed or row.status == ScrapeStatus.RUNNING)


def close_interrupted(session: Session) -> list[int]:
    """`running` kalmış satırları başarısız olarak kapatır, id'lerini döner.

    Süreç öldürülünce run_import'un `finally`'si çalışmaz ve satır sonsuza kadar `running` kalır. Sadece gece kilidi
    alınmışken çağrılır (collector/tasks.py): yoksa süren toplamanın satırı da kapanır.
    """
    closed = session.scalars(
        update(ScrapeRun)
        .where(ScrapeRun.status == ScrapeStatus.RUNNING)
        .values(status=ScrapeStatus.FAILED, finished_at=datetime.now(UTC), errors=1, error_log=INTERRUPTED)
        .returning(ScrapeRun.id)
    ).all()
    session.commit()
    return sorted(closed)


def source_counts(session: Session) -> list[tuple[str, int, int]]:
    """Kaynak başına (ad, aktif ilan, toplam ilan)."""
    rows = session.execute(
        select(
            JobSource.name,
            func.count(JobPosting.id).filter(JobPosting.is_active),
            func.count(JobPosting.id),
        )
        .join(JobPosting, JobPosting.source_id == JobSource.id, isouter=True)
        .group_by(JobSource.name)
        .order_by(JobSource.name)
    ).all()
    return [(name, active, total) for name, active, total in rows]
