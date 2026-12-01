"""The examples from README.md must keep producing the documented output."""
from datetime import datetime, timedelta, timezone

import pytest

from .conftest import add_entity, rtp

UTC = timezone.utc
NOW = datetime(2023, 4, 9, 12, 0, tzinfo=UTC)


def test_sensor_state_dutch_abbreviated():
    uptime = NOW - timedelta(days=10, hours=2, minutes=7)
    result = rtp(
        uptime.isoformat(),
        now=NOW,
        parts=3,
        not_use=["week", "millisecond"],
        time=True,
        abbr=True,
        language="nl",
    )
    assert result == "10 dg, 2 u en 7 min"


def test_last_changed_two_parts():
    last_changed = NOW - timedelta(hours=3, minutes=1, seconds=20)
    assert rtp(last_changed, 2, now=NOW) == "3 hours and 1 minute"


def test_always_show_with_compare_date():
    result = rtp(
        "2018-12-25",
        now=NOW,
        compare_date="2023-12-25",
        not_use="wk",
        always_show=["yr", "mth", "day"],
        parts=3,
    )
    assert result == "5 years, 0 months and 0 days"


def test_date_string_without_time():
    result = rtp("2023-01-01", now=NOW, parts=2, time=False, not_use=["wk"])
    assert result == "3 months and 8 days"


def test_timestamp_sensor():
    add_entity("sensor.ha_last_booted", (NOW - timedelta(hours=5, minutes=12)).isoformat())
    assert rtp("sensor.ha_last_booted", now=NOW, parts=2) == "5 hours and 12 minutes"


@pytest.mark.xfail(
    strict=True,
    reason="for an entity without device_class duration, the state is used as "
    "a date and duration=true is ignored; the state 2.5 becomes a 1970 timestamp "
    "('53 years and 3 months')",
)
def test_input_number_duration_in_hours():
    add_entity("input_number.hours_since_lunch", "2.5")
    result = rtp(
        "input_number.hours_since_lunch",
        now=NOW,
        parts=2,
        duration=True,
        duration_unit="h",
    )
    assert result == "2 hours and 30 minutes"
