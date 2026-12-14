"""Süresi dolan ilan sınırının tarih hesabı (veritabanı gerekmez; pasife alma test_nightly_db.py'de)."""

from datetime import date

import pytest

from etl.expire import months_before


@pytest.mark.parametrize(
    ("day", "months", "expected"),
    [
        (date(2026, 12, 8), 10, date(2026, 2, 8)),
        (date(2027, 1, 18), 10, date(2026, 3, 18)),  # yıl geriye döner
        (date(2026, 12, 31), 10, date(2026, 2, 28)),  # şubatta 31 yok
        (date(2028, 12, 30), 10, date(2028, 2, 29)),  # artık yıl
        (date(2026, 10, 15), 10, date(2025, 12, 15)),
        (date(2026, 5, 1), 0, date(2026, 5, 1)),
    ],
)
def test_months_before(day: date, months: int, expected: date) -> None:
    assert months_before(day, months) == expected
