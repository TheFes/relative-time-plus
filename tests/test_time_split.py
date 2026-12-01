"""time_split: the reusable helper that returns the parts as a dict."""
from datetime import datetime, timedelta, timezone

from .conftest import time_split

UTC = timezone.utc
NOW = datetime(2024, 1, 2, 12, 0, tzinfo=UTC)


def test_defaults_return_all_parts():
    result = time_split(NOW - timedelta(days=17, hours=2, seconds=5), now=NOW)
    assert result == {
        "year": 0,
        "month": 0,
        "week": 2,
        "day": 3,
        "hour": 2,
        "minute": 0,
        "second": 5,
        "millisecond": 0,
    }


def test_values_are_integers():
    result = time_split(NOW - timedelta(days=400, hours=5), now=NOW)
    assert all(type(v) is int for v in result.values())


def test_not_use_rolls_values_down():
    result = time_split(
        NOW - timedelta(days=17, hours=2), not_use=["year", "month", "week"], now=NOW
    )
    assert result == {"day": 17, "hour": 2, "minute": 0, "second": 0, "millisecond": 0}


def test_without_always_show_zero_parts_are_dropped():
    result = time_split(NOW - timedelta(days=17, hours=2), always_show=[], now=NOW)
    assert result == {"week": 2, "day": 3, "hour": 2}


def test_invalid_input():
    assert time_split("garbage", now=NOW) == {"error": "Invalid date input"}


def test_timedelta_input():
    result = time_split(timedelta(hours=1, minutes=2), always_show=[], now=NOW)
    assert result == {"hour": 1, "minute": 2}
