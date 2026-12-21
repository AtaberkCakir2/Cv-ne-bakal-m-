"""Veri işçisinin Celery uygulaması (worker-data, docs/mimari.md): her gece 03:00 (İstanbul) toplama zinciri.

Analiz işçisinden (Burak, ai/) ayrı bir uygulama ve `data` kuyruğu: uzun toplama analiz kuyruğunu bekletmez.
Çalıştırma (beat aynı süreçte, tek eşzamanlılık):

    celery -A collector.tasks worker -B -Q data --concurrency 1 --loglevel INFO
"""

import logging
from collections.abc import Iterator
from contextlib import contextmanager
from datetime import UTC, datetime, timedelta
from threading import Event, Thread
from typing import Any
from zoneinfo import ZoneInfo

from app.core.config import get_settings
from app.core.logging import configure_logging
from app.db.models import Resource
from app.db.session import get_sessionmaker
from celery import Celery
from celery.schedules import crontab
from celery.signals import setup_logging, worker_ready
from redis import Redis
from redis.exceptions import LockError, RedisError
from redis.lock import Lock
from sqlalchemy import func, select

from collector import resources, taxonomy, youtube
from collector.http import PoliteClient
from collector.nightly import run_nightly
from collector.store import LastRun, close_interrupted, last_run

log = logging.getLogger(__name__)
# httpx her isteği INFO'da yazar (gecede yüzlerce satır); hatalar zaten nightly.py'de kaynak adıyla loglanır.
logging.getLogger("httpx").setLevel(logging.WARNING)

QUEUE = "data"
NIGHTLY_TASK = "collector.nightly"
RESOURCES_SEARCH_TASK = "collector.resources_search"
RESOURCES_CHECK_TASK = "collector.resources_check"
# HN 2 aylık başlıkta yeni yorumlar + 20 Himalayas isteği, 3-5 sn arayla: olağan gece < 1 saat.
SOFT_LIMIT_S = 3 * 3600
LOCK_KEY = "careerai:lock:nightly"
# Kilit kısa süreli alınır ve toplama sürerken yenilenir: işçi öldürülürse (deploy, PC kapanması) bırakılamayan kilit
# en geç LOCK_TTL_S sonra kendiliğinden düşer, süren toplamanınki ise düşmez. Yenileme üst üste 3 kez kaçabilir.
LOCK_TTL_S = 120
LOCK_RENEW_S = 30
# Kilit doluysa sahibinin yaşayıp yaşamadığı ancak beklenerek anlaşılır: bu sürede düşmediyse toplama gerçekten sürüyor.
LOCK_WAIT_S = LOCK_TTL_S + 10
TZ = ZoneInfo("Europe/Istanbul")
NIGHTLY_HOUR = 3
# Saatin hemen ardından açılan işçide beat zaten tetikler; telafi ikinci kez kuyruğa koymasın.
CATCH_UP_GRACE = timedelta(minutes=10)
# Link kontrolü haftalık (pazar 07:00). PC o saatte kapalıysa kaçar; son kontrol bundan eskiyse açılışta yapılır.
CHECK_EVERY = timedelta(days=7)

# Analiz işçisi aynı Redis'i kullanır ve 10 dk (visibility_timeout) onaylanmayan mesajı kuyruğa geri koyar. Varsayılan
# "unacked" anahtarı ortak olduğu için uzun bir işin arkasında bekleyen veri görevini de kaybolmuş sayıyordu:
# 20.12.2026'da 14 dk'lık link kontrolü her turda kendini yeniden kuyruğa koydu. Veri işçisinin kaydı bu yüzden ayrı.
# Süre, bekleyen görevin önündeki en uzun işten (SOFT_LIMIT_S + 600) uzun olmalı; yoksa işçi aynı şeyi kendine yapar.
BROKER_OPTIONS = {
    "unacked_key": "unacked.data",
    "unacked_index_key": "unacked_index.data",
    "unacked_mutex_key": "unacked_mutex.data",
    "visibility_timeout": SOFT_LIMIT_S + 3600,
}

app = Celery("careerai-data", broker=get_settings().redis_url)
app.conf.update(
    timezone="Europe/Istanbul",
    enable_utc=True,
    task_default_queue=QUEUE,
    worker_concurrency=1,
    worker_prefetch_multiplier=1,
    task_ignore_result=True,  # sonuç scrape_runs'ta; Redis'te tutulmaz
    broker_connection_retry_on_startup=True,
    broker_transport_options=BROKER_OPTIONS,
    beat_schedule={
        "gece-toplama": {
            "task": NIGHTLY_TASK,
            "schedule": crontab(hour=NIGHTLY_HOUR, minute=0),
            # İşçi kapalıyken kaçan gece ertesi akşama sarkmasın: 6 saat içinde alınmazsa düşer.
            "options": {"expires": 6 * 3600},
        },
        # Gece toplamasından sonra. Günlük kota 100 arama; hepsi bitince iş boş döner.
        "kaynak-arama": {
            "task": RESOURCES_SEARCH_TASK,
            "schedule": crontab(hour=6, minute=0),
            "options": {"expires": 6 * 3600},
        },
        "kaynak-kontrol": {
            "task": RESOURCES_CHECK_TASK,
            "schedule": crontab(hour=7, minute=0, day_of_week="sunday"),
            "options": {"expires": 12 * 3600},
        },
    },
)


@setup_logging.connect
def _json_logging(**_: Any) -> None:
    """Celery kendi düz metin logunu kurmasın: API ile aynı JSON + kişisel veri maskeleme (T-067).

    Bu sinyale bağlı bir fonksiyon varsa Celery log ayarına dokunmaz; worker ve beat logları kök logger'dan
    JsonFormatter ile stdout'a çıkar, Alloy oradan Loki'ye taşır.
    """
    configure_logging(get_settings().log_level)
    # configure_logging httpx'i zaten WARNING'e çeker; Celery'nin görev başına iki INFO satırı kalabilir.


def missed_nightly(last_started: datetime | None, now: datetime) -> bool:
    """Son planlı gece toplaması (03:00, İstanbul) kaçtı mı (R-18: PC o saatte kapalıydı).

    Son 03:00'ten sonra hiç toplama başlamadıysa kaçmıştır. Hiç toplama yoksa da (yeni kurulum) kaçmış sayılır.
    """
    slot = nightly_slot(now)
    if now - slot < CATCH_UP_GRACE:
        return False
    return not ran_since(last_started, slot)


def nightly_slot(now: datetime) -> datetime:
    """`now`'dan önceki son planlı gece toplaması zamanı (03:00, İstanbul)."""
    local = now.astimezone(TZ)
    slot = local.replace(hour=NIGHTLY_HOUR, minute=0, second=0, microsecond=0)
    return slot if local >= slot else slot - timedelta(days=1)


def ran_since(last_started: datetime | None, slot: datetime) -> bool:
    """`slot`'tan sonra toplama başlamış mı. Veritabanından saat dilimsiz gelirse UTC sayılır."""
    if last_started is None:
        return False
    if last_started.tzinfo is None:
        last_started = last_started.replace(tzinfo=UTC)
    return last_started >= slot


def _renew_lock(lock: Lock, stop: Event) -> None:
    while not stop.wait(LOCK_RENEW_S):
        try:
            lock.reacquire()
        except LockError:
            # PC uykuya geçip döndüyse süre dolmuştur. Toplama kesilmez: işçi tek eşzamanlı, ikincisi kuyrukta bekler.
            log.warning("Gece toplamasının kilidi düşmüş, toplama kilitsiz sürüyor")
            return
        except RedisError:
            log.warning("Gece toplamasının kilidi yenilenemedi, yeniden denenecek", exc_info=True)


@contextmanager
def _nightly_lock(wait_s: float) -> Iterator[bool]:
    """Gece kilidi; en çok `wait_s` beklenir, alınamazsa False verir. Blok sürdükçe arka planda yenilenir."""
    # thread_local=False: kilidi görev alır, yenileyen ayrı iş parçacığıdır; varsayılanda sahibini göremez.
    lock = Redis.from_url(get_settings().redis_url).lock(LOCK_KEY, timeout=LOCK_TTL_S, sleep=1, thread_local=False)
    if not lock.acquire(blocking_timeout=wait_s):
        yield False
        return
    stop = Event()
    renewer = Thread(target=_renew_lock, args=(lock, stop), name="gece-kilidi", daemon=True)
    renewer.start()
    try:
        yield True
    finally:
        stop.set()
        renewer.join()
        try:
            lock.release()
        except RedisError:
            # Toplama bitti; kilit bırakılamasa da süresi dolunca düşer, görev bu yüzden hatalı sayılmasın.
            log.warning("Gece toplamasının kilidi bırakılamadı", exc_info=True)


def _last_run() -> LastRun | None:
    with get_sessionmaker()() as session:
        return last_run(session)


def _close_interrupted_runs() -> None:
    """Kilit elimizdeyken çağrılır: o sırada `running` duran satırın sahibi artık yaşamıyordur."""
    with get_sessionmaker()() as session:
        closed = close_interrupted(session)
    if closed:
        log.warning("Yarıda kesilen toplama kayıtları başarısız olarak kapatıldı (scrape_runs: %s)", closed)


@worker_ready.connect
def _catch_up_missed_nightly(**_: Any) -> None:
    """İşçi açılınca kaçan gece toplamasını hemen kuyruğa koyar (T-075, R-18).

    Beat'e güvenilmez: zamanlama dosyası yoksa veya bozulduysa kaçan zamanı hiç tetiklemez. Dosya sağlamsa beat
    açılışta kaçan 03:00'ü kendisi de tetikler (22.11.2026, production): aynı gece iki görev kuyruğa girer. İkincisi
    `nightly()` içindeki dilim kontrolüyle atlanır. Veritabanına ulaşılamazsa işçi yine açılır, sadece uyarı yazılır.

    Önceki işçi toplama sürerken kapandıysa (16.12.2026, deploy) toplama yeniden kuyruğa konur. 03:00'ten hemen sonra
    açılsa da beklenmez: beat'in 03:00 görevi kesilen toplamayla birlikte gitti. Yarım kalan kayıt kilit boşsa burada,
    doluysa (ölü işçinin kilidi henüz düşmedi) `nightly()` kilidi alınca kapatılır.
    """
    try:
        with _nightly_lock(wait_s=0) as idle:
            if idle:
                _close_interrupted_runs()
        last = _last_run()
    except Exception:
        log.exception("Kaçan gece toplaması kontrol edilemedi")
        return
    started = last.started_at if last else None
    if last is not None and last.interrupted:
        log.warning("Son toplama yarıda kalmış (başlangıç: %s), yeniden kuyruğa kondu", started)
    elif missed_nightly(started, datetime.now(UTC)):
        log.warning("Gece toplaması kaçmış (son başlangıç: %s), şimdi başlatılıyor", started)
    else:
        return
    nightly.apply_async(expires=6 * 3600)


def missed_link_check(last_checked: datetime | None, now: datetime) -> bool:
    """Haftalık link kontrolü kaçtı mı: son kontrol 7 günden eski veya hiç yapılmamış (go-live #35).

    Pazar 07:00 beat'i PC kapalıyken hiç çalışmaz; production'da kontrol bu yüzden hiç yapılmamıştı.
    """
    if last_checked is None:
        return True
    if last_checked.tzinfo is None:
        last_checked = last_checked.replace(tzinfo=UTC)
    return now - last_checked > CHECK_EVERY + CATCH_UP_GRACE


@worker_ready.connect
def _catch_up_missed_link_check(**_: Any) -> None:
    """İşçi açılınca kaçan haftalık link kontrolünü kuyruğa koyar.

    Kuyruk tek eşzamanlı: aynı açılışta kaçan gece toplaması da varsa ondan sonra çalışır.
    """
    try:
        with get_sessionmaker()() as session:
            last = session.scalar(select(func.max(Resource.last_checked_at)))
    except Exception:
        log.exception("Kaçan link kontrolü kontrol edilemedi")
        return
    if missed_link_check(last, datetime.now(UTC)):
        log.warning("Haftalık link kontrolü kaçmış (son kontrol: %s), kuyruğa kondu", last)
        resources_check.apply_async(expires=12 * 3600)


@app.task(name=NIGHTLY_TASK, soft_time_limit=SOFT_LIMIT_S, time_limit=SOFT_LIMIT_S + 600)
def nightly(force: bool = False) -> dict[str, Any]:
    """Gece zinciri. Son 03:00'ten sonra zaten toplama yapıldıysa atlanır (beat + açılış telafisi aynı geceyi iki kez
    kuyruğa koyabilir; işçi tek eşzamanlı olduğu için kilit ikincisini durdurmaz). Elle yeniden toplamak için
    `force=True`: `celery -A collector.tasks call collector.nightly --queue data --kwargs '{"force": true}'`.

    Yarıda kesilen toplama yapılmış sayılmaz, baştan tekrarlanır (kayıtlı ilanlar yeniden eklenmez).
    """
    # İkinci bir işçi varsa iki toplama üst üste binmesin.
    with _nightly_lock(LOCK_WAIT_S) as acquired:
        if not acquired:
            log.warning("Gece toplaması zaten çalışıyor, atlandı")
            return {"skipped": True}
        _close_interrupted_runs()
        last = _last_run()
        if not force and last is not None and not last.interrupted:
            if ran_since(last.started_at, nightly_slot(datetime.now(UTC))):
                log.info("Bu geceki toplama zaten yapıldı (son başlangıç: %s), atlandı", last.started_at)
                return {"skipped": True}
        report = run_nightly(get_sessionmaker())
    log.info("Gece toplaması bitti\n%s", report.summary())
    if not report.ok:
        # İzleme (T-066) Celery'nin hata kaydından uyarı üretecek; kaynak düşmesi sessiz kalmasın.
        log.error("Gece toplamasında başarısız kaynak var")
    return {"inserted": report.inserted, "expired": report.expired, "stats_rows": report.stats_rows, "ok": report.ok}


@app.task(name=RESOURCES_SEARCH_TASK, soft_time_limit=1800, time_limit=2100)
def resources_search() -> dict[str, Any]:
    key = youtube.YoutubeSettings().youtube_api_key
    if not key:
        log.warning("YOUTUBE_API_KEY boş, kaynak araması atlandı")
        return {"skipped": True}
    with get_sessionmaker()() as session:
        r = resources.search_youtube(
            session, PoliteClient(delay_s=resources.YOUTUBE_DELAY_S, max_retries=0), key, taxonomy.load_skills()
        )
    log.info("Kaynak araması: %d arama, %d video, kalan %d", r.searches, r.added, r.remaining)
    return {"searches": r.searches, "added": r.added, "remaining": r.remaining, "quota_hit": r.quota_hit}


@app.task(name=RESOURCES_CHECK_TASK, soft_time_limit=SOFT_LIMIT_S, time_limit=SOFT_LIMIT_S + 600)
def resources_check() -> dict[str, Any]:
    key = youtube.YoutubeSettings().youtube_api_key
    with get_sessionmaker()() as session:
        r = resources.check_links(
            session,
            PoliteClient(delay_s=resources.CHECK_DELAY_S),
            PoliteClient(delay_s=resources.YOUTUBE_DELAY_S, max_retries=0),
            key,
        )
        rep = resources.report(session)
    log.info(
        "Link kontrolü: %d link, %d ölü, %d geri geldi; ölü oranı %%%.1f (hedef < %%%d)",
        r.checked,
        r.dead,
        r.revived,
        rep["dead_ratio"] * 100,
        resources.MAX_DEAD_RATIO_PCT,
    )
    return {
        "checked": r.checked,
        "dead": r.dead,
        "revived": r.revived,
        "dead_ratio": rep["dead_ratio"],
        "youtube_skipped": r.youtube_skipped,
    }
