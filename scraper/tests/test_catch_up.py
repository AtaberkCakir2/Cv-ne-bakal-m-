"""Kaçan gece toplamasının ve haftalık link kontrolünün açılışta telafisi (T-075, R-18, go-live #35)."""

import threading
import time
from collections.abc import Callable
from datetime import UTC, datetime, timedelta
from functools import partial
from typing import Any
from zoneinfo import ZoneInfo

import pytest
from redis.lock import Lock

from collector import tasks
from collector.store import LastRun

IST = ZoneInfo("Europe/Istanbul")


def ist(day: int, hour: int, minute: int = 0) -> datetime:
    return datetime(2026, 11, day, hour, minute, tzinfo=IST)


@pytest.mark.parametrize(
    ("last", "now", "missed"),
    [
        # Dün 03:00'te çalıştı, bugün 03:00'te PC kapalıydı, 09:00'da açıldı → kaçmış.
        (ist(14, 3, 1), ist(15, 9), True),
        # Bugün 03:00'te çalıştı → kaçmamış.
        (ist(15, 3, 1), ist(15, 9), False),
        # Gece 02:00, bugünün 03:00'ü henüz gelmedi; dünkü yapılmış → kaçmamış.
        (ist(14, 3, 1), ist(15, 2), False),
        # Gece 02:00, dünkü de yapılmamış → kaçmış.
        (ist(13, 3, 1), ist(15, 2), True),
        # 03:05'te açıldı: beat tetikleyecek, ikinci kez kuyruğa konmaz.
        (ist(14, 3, 1), ist(15, 3, 5), False),
        # Hiç toplama yok (yeni kurulum) → başlatılır.
        (None, ist(15, 9), True),
        # Veritabanından UTC gelir: 00:01 UTC = 03:01 İstanbul, bugün yapılmış.
        (datetime(2026, 11, 15, 0, 1, tzinfo=UTC), ist(15, 9), False),
    ],
)
def test_missed_nightly(last: datetime | None, now: datetime, missed: bool) -> None:
    assert tasks.missed_nightly(last, now) is missed


class _FakeSession:
    def __init__(self, last: datetime | None) -> None:
        self.last = last

    def __enter__(self) -> "_FakeSession":
        return self

    def __exit__(self, *_: object) -> None:
        return None

    def scalar(self, _query: Any) -> datetime | None:
        return self.last


@pytest.mark.parametrize(
    ("last", "now", "missed"),
    [
        # Hiç kontrol yok (production'daki durum) → başlatılır.
        (None, ist(18, 9), True),
        # 3 gün önce kontrol edildi → kaçmamış.
        (ist(15, 7, 1), ist(18, 9), False),
        # Geçen pazar 07:00 yapıldı, bu pazar 07:05'te açıldı: 7 gün + 10 dk dolmadı → beat'e bırakılır.
        (ist(8, 7, 0), ist(15, 7, 5), False),
        # Geçen pazar yapıldı, bu pazar PC kapalıydı, pazartesi açıldı → kaçmış.
        (ist(8, 7, 0), ist(16, 9), True),
        # Veritabanından saat dilimsiz gelirse UTC sayılır.
        (datetime(2026, 11, 1, 4, 0), ist(18, 9), True),
    ],
)
def test_missed_link_check(last: datetime | None, now: datetime, missed: bool) -> None:
    assert tasks.missed_link_check(last, now) is missed


def test_worker_start_queues_missed_link_check(monkeypatch: pytest.MonkeyPatch) -> None:
    queued: list[dict[str, Any]] = []
    monkeypatch.setattr(tasks, "get_sessionmaker", lambda: lambda: _FakeSession(None))
    monkeypatch.setattr(tasks.resources_check, "apply_async", lambda **kw: queued.append(kw))

    tasks._catch_up_missed_link_check()

    assert queued == [{"expires": 12 * 3600}]


def test_worker_start_skips_recent_link_check(monkeypatch: pytest.MonkeyPatch) -> None:
    queued: list[object] = []
    recent = datetime.now(UTC)
    monkeypatch.setattr(tasks, "get_sessionmaker", lambda: lambda: _FakeSession(recent))
    monkeypatch.setattr(tasks.resources_check, "apply_async", lambda **kw: queued.append(kw))

    tasks._catch_up_missed_link_check()

    assert queued == []


def test_link_check_catch_up_survives_db_error(monkeypatch: pytest.MonkeyPatch) -> None:
    def broken() -> Any:
        raise OSError("veritabanı yok")

    queued: list[object] = []
    monkeypatch.setattr(tasks, "get_sessionmaker", broken)
    monkeypatch.setattr(tasks.resources_check, "apply_async", lambda **kw: queued.append(kw))

    tasks._catch_up_missed_link_check()  # hata fırlatmaz

    assert queued == []


# --- Aynı gecenin ikinci kez toplanmaması (22.11.2026: beat + açılış telafisi aynı geceyi iki kez kuyruğa koydu) ---


@pytest.mark.parametrize(
    ("now", "slot"),
    [
        (ist(22, 3, 23), ist(22, 3)),
        (ist(22, 3, 0), ist(22, 3)),
        (ist(22, 2, 59), ist(21, 3)),
        # UTC verilse de İstanbul 03:00'ü bulunur: 23:30 UTC = 02:30 İstanbul.
        (datetime(2026, 11, 21, 23, 30, tzinfo=UTC), ist(21, 3)),
    ],
)
def test_nightly_slot(now: datetime, slot: datetime) -> None:
    assert tasks.nightly_slot(now) == slot


class _FakeRedis:
    """Bellekte SET NX PX; kilit redis-py'nin gerçek Lock sınıfıdır (sahiplik, süre, iş parçacığı davranışı)."""

    def __init__(self) -> None:
        self.keys: dict[str, tuple[Any, float]] = {}

    def set(self, name: str, value: Any, nx: bool = False, px: int = 0) -> bool:
        if nx and self._owner(name) is not None:
            return False
        self.keys[name] = (value, time.monotonic() + px / 1000)
        return True

    def lock(self, name: str, **kw: Any) -> Lock:
        return Lock(self, name, **{**kw, "sleep": 0.01})

    def _owner(self, name: str) -> Any:
        value, expires = self.keys.get(name, (None, 0.0))
        return value if time.monotonic() < expires else None

    def register_script(self, script: str) -> Callable[..., int]:
        return partial(self._run_script, script)  # partial: Lock bunu sınıfta tutar, düz fonksiyon metoda dönüşürdü

    def _run_script(self, script: str, *, keys: list[str], args: list[Any], client: "_FakeRedis") -> int:
        if client._owner(keys[0]) != args[0]:
            return 0
        if script == Lock.LUA_RELEASE_SCRIPT:
            del client.keys[keys[0]]
        else:
            client.keys[keys[0]] = (args[0], time.monotonic() + int(args[1]) / 1000)
        return 1


class _FakeReport:
    ok = True
    inserted = 3
    expired = 1
    stats_rows = 7

    def summary(self) -> str:
        return "özet"


DONE = {"inserted": 3, "expired": 1, "stats_rows": 7, "ok": True}
SKIPPED = {"skipped": True}


class _Env:
    """Redis ve scrape_runs'un sadece gece görevinin gördüğü kadarı."""

    def __init__(self) -> None:
        self.redis = _FakeRedis()
        self.last: LastRun | None = None
        self.open_rows = 0  # `running` duran scrape_runs satırları
        self.runs = 0
        self.queued: list[dict[str, Any]] = []
        self.during: Callable[[], None] = lambda: None  # toplama sürerken olanlar

    def collect(self, _sessionmaker: Any) -> _FakeReport:
        self.runs += 1
        self.last = LastRun(datetime.now(UTC), interrupted=False)
        self.during()
        return _FakeReport()

    def close(self) -> None:
        self.open_rows = 0

    def kill_worker_mid_run(self, started_at: datetime) -> None:
        """Toplama sürerken işçi öldürüldü: kilit bırakılmadı, satır `running` kaldı."""
        assert self.redis.lock(tasks.LOCK_KEY, timeout=tasks.LOCK_TTL_S).acquire()
        self.last = LastRun(started_at, interrupted=True)
        self.open_rows = 1

    def locked(self) -> bool:
        return self.redis._owner(tasks.LOCK_KEY) is not None


@pytest.fixture
def env(monkeypatch: pytest.MonkeyPatch) -> _Env:
    e = _Env()
    for script in ("lua_release", "lua_extend", "lua_reacquire"):
        monkeypatch.setattr(Lock, script, None)  # sınıfta önbelleklenir; sahte istemcininki test dışına sızmasın
    monkeypatch.setattr(tasks, "Redis", type("R", (), {"from_url": staticmethod(lambda _url: e.redis)}))
    monkeypatch.setattr(tasks, "LOCK_TTL_S", 1.0)
    monkeypatch.setattr(tasks, "LOCK_RENEW_S", 0.05)
    monkeypatch.setattr(tasks, "LOCK_WAIT_S", 1.3)
    monkeypatch.setattr(tasks, "get_sessionmaker", lambda: None)
    monkeypatch.setattr(tasks, "run_nightly", e.collect)
    monkeypatch.setattr(tasks, "_last_run", lambda: e.last)
    monkeypatch.setattr(tasks, "_close_interrupted_runs", e.close)
    monkeypatch.setattr(tasks.nightly, "apply_async", lambda **kw: e.queued.append(kw))
    return e


def test_nightly_skips_when_tonight_already_collected(env: _Env) -> None:
    # Telafi 03:23'te bu geceyi topladı; beat'in görevi ardından gelince tekrar toplamaz.
    env.last = LastRun(datetime.now(UTC), interrupted=False)

    assert tasks.nightly() == SKIPPED
    assert env.runs == 0
    assert not env.locked()


def test_nightly_runs_when_last_collection_is_before_slot(env: _Env) -> None:
    env.last = LastRun(tasks.nightly_slot(datetime.now(UTC)) - timedelta(minutes=1), interrupted=False)

    assert tasks.nightly() == DONE
    assert env.runs == 1
    assert not env.locked()


def test_nightly_runs_on_fresh_install(env: _Env) -> None:
    assert tasks.nightly() == DONE
    assert env.runs == 1


def test_nightly_force_collects_again(env: _Env) -> None:
    env.last = LastRun(datetime.now(UTC), interrupted=False)

    assert tasks.nightly(force=True) == DONE
    assert env.runs == 1


def test_worker_start_queues_missed_nightly(env: _Env) -> None:
    tasks._catch_up_missed_nightly()

    assert env.queued == [{"expires": 6 * 3600}]


def test_worker_start_survives_db_error(env: _Env, monkeypatch: pytest.MonkeyPatch) -> None:
    def broken() -> Any:
        raise OSError("veritabanı yok")

    monkeypatch.setattr(tasks, "_last_run", broken)

    tasks._catch_up_missed_nightly()  # hata fırlatmaz

    assert env.queued == []


# --- İşçi toplama sürerken kapandı (16.12.2026: deploy konteyneri yeniledi, o gecenin toplaması kayboldu) ---


def test_interrupted_run_is_collected_again_on_worker_start(env: _Env) -> None:
    env.kill_worker_mid_run(datetime.now(UTC) - timedelta(minutes=3))

    tasks._catch_up_missed_nightly()

    # Kilit henüz düşmedi: toplamanın sürüp sürmediği bilinmiyor, satıra dokunulmaz ama görev kuyruğa girer.
    assert env.queued == [{"expires": 6 * 3600}]
    assert env.open_rows == 1
    # Kuyrukta beat'in görevi de var: ilki ölü kilidin düşmesini bekleyip toplar, ikincisi atlanır.
    assert [tasks.nightly(), tasks.nightly()] == [DONE, SKIPPED]
    assert env.runs == 1
    assert env.open_rows == 0
    assert not env.locked()


def test_interrupted_run_is_queued_even_right_after_the_slot(env: _Env, monkeypatch: pytest.MonkeyPatch) -> None:
    # 03:00 görevi 03:02'de öldü, işçi 03:05'te açıldı: beat bu geceyi bir daha tetiklemez, 10 dk beklenmez.
    env.kill_worker_mid_run(ist(16, 3, 0))
    monkeypatch.setattr(
        tasks, "datetime", type("D", (datetime,), {"now": classmethod(lambda cls, tz=None: ist(16, 3, 5))})
    )

    tasks._catch_up_missed_nightly()

    assert env.queued == [{"expires": 6 * 3600}]


def test_worker_start_closes_stale_row_without_collecting_again(env: _Env) -> None:
    # Eski bir geceden `running` kalan satır (production, id 139); bu gecenin toplaması yapılmış.
    env.open_rows = 1
    env.last = LastRun(datetime.now(UTC), interrupted=False)

    tasks._catch_up_missed_nightly()

    assert env.open_rows == 0
    assert env.queued == []
    assert not env.locked()


def test_running_collection_blocks_a_second_one(env: _Env) -> None:
    """Gerçekten süren toplamanın kilidi süresinden (LOCK_TTL_S) uzun sürse de düşmez; ikinci işçi atlar."""
    started, finish = threading.Event(), threading.Event()

    def during() -> None:
        env.open_rows, env.last = 1, LastRun(datetime.now(UTC), interrupted=True)  # süren satır da `running`dir
        started.set()
        assert finish.wait(10)

    env.during = during
    results: list[dict[str, Any]] = []
    first = threading.Thread(target=lambda: results.append(tasks.nightly()))
    first.start()
    assert started.wait(10)
    try:
        tasks._catch_up_missed_nightly()  # ikinci işçi açıldı
        assert tasks.nightly() == SKIPPED  # LOCK_WAIT_S > LOCK_TTL_S bekledi, kilit yenilendiği için alamadı
        assert env.open_rows == 1  # süren toplamanın satırı kapatılmadı
    finally:
        finish.set()
        first.join(10)

    assert results == [DONE]
    assert env.runs == 1
    assert not env.locked()


def test_lost_lock_does_not_fail_the_collection(env: _Env) -> None:
    # PC toplama sırasında uykuya geçti, kilidin süresi doldu.
    def during() -> None:
        env.redis.keys.clear()
        time.sleep(0.2)

    env.during = during

    assert tasks.nightly() == DONE
