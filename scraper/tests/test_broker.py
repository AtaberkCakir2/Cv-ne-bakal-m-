"""Veri ve analiz işçisi aynı Redis'i paylaşır; biri diğerinin bekleyen görevini kuyruğa geri koymamalı."""

from app.worker.celery_app import celery_app as analysis_app

from collector.tasks import RESOURCES_CHECK_TASK, app

UNACKED_KEYS = ("unacked_key", "unacked_index_key", "unacked_mutex_key")


def _channel_settings(celery_app) -> dict[str, object]:  # type: ignore[no-untyped-def]
    """Kombu kanalının gerçekten kullandığı değerler (seçenek adı yanlışsa varsayılan görünür). Redis'e bağlanmaz."""
    from kombu.transport.redis import Channel  # type: ignore[import-untyped]

    options = celery_app.conf.broker_transport_options
    names = (*UNACKED_KEYS, "visibility_timeout")
    assert set(names) <= set(Channel.from_transport_options)
    return {name: options.get(name, getattr(Channel, name)) for name in names}


def test_analysis_worker_cannot_restore_data_tasks() -> None:
    # 20.12.2026: ortak "unacked" yüzünden 14 dk'lık link kontrolü her turda yeniden kuyruğa giriyordu.
    data, analysis = _channel_settings(app), _channel_settings(analysis_app)
    assert all(data[key] != analysis[key] for key in UNACKED_KEYS)


def test_waiting_task_outlives_the_longest_running_task() -> None:
    longest = app.tasks[RESOURCES_CHECK_TASK].time_limit
    assert app.conf.broker_transport_options["visibility_timeout"] > longest
