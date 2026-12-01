"""Input types: datetimes, strings, timestamps, timedelta, durations, entities."""
from datetime import date, datetime, timedelta, timezone

import pytest

from .conftest import add_entity, rtp

UTC = timezone.utc
NOW = datetime(2024, 1, 2, 12, 0, tzinfo=UTC)
TWO_HOURS_AGO = NOW - timedelta(hours=2)


@pytest.mark.parametrize(
    "value",
    [
        TWO_HOURS_AGO,
        TWO_HOURS_AGO.isoformat(),
        "2024-01-02 10:00:00",  # naive string, treated as local time
        "2024-01-02T10:00:00Z",
        TWO_HOURS_AGO.timestamp(),
        int(TWO_HOURS_AGO.timestamp()),
        str(int(TWO_HOURS_AGO.timestamp())),
    ],
    ids=["datetime", "iso", "naive", "zulu", "float_ts", "int_ts", "str_ts"],
)
def test_datetime_like_inputs(value):
    assert rtp(value, now=NOW) == "2 hours"


def test_date_object():
    assert rtp(date(2023, 12, 30), now=NOW, time=False) == "3 days"


# ---------------------------------------------------------------------------
# timedelta
# ---------------------------------------------------------------------------

class TestTimedelta:
    def test_basic(self):
        assert rtp(timedelta(hours=5, minutes=3), now=NOW, parts=2) == "5 hours and 3 minutes"

    def test_negative(self):
        assert rtp(timedelta(days=-2), now=NOW) == "2 days"

    def test_zero(self):
        assert rtp(timedelta(0), now=NOW) == "0 seconds"

    def test_with_options(self):
        assert (
            rtp(timedelta(days=9, hours=1), now=NOW, parts=2, not_use="wk", language="nl")
            == "9 dagen en 1 uur"
        )


# ---------------------------------------------------------------------------
# duration=true
# ---------------------------------------------------------------------------

class TestDuration:
    @pytest.mark.parametrize(
        ("value", "unit", "expected"),
        [
            (3725, "s", "1 hour, 2 minutes and 5 seconds"),
            ("3725", "s", "1 hour, 2 minutes and 5 seconds"),
            (90, "min", "1 hour and 30 minutes"),
            (1.5, "h", "1 hour and 30 minutes"),
            (2, "d", "2 days"),
            (3_600_000, "ms", "1 hour"),
            (5_400_000_000, "μs", "1 hour and 30 minutes"),
        ],
    )
    def test_units(self, value, unit, expected):
        assert rtp(value, now=NOW, duration=True, duration_unit=unit, parts=3) == expected

    def test_default_unit_is_seconds(self):
        assert rtp(150, now=NOW, duration=True, parts=2) == "2 minutes and 30 seconds"

    def test_milliseconds_part(self):
        assert (
            rtp(2500, now=NOW, duration=True, duration_unit="ms", not_use=[], parts=2)
            == "2 seconds and 500 milliseconds"
        )

    def test_without_duration_flag_number_is_a_timestamp(self):
        # 3725 seconds after the epoch is a long time ago
        assert rtp(3725, now=NOW) == "54 years"


# ---------------------------------------------------------------------------
# entities
# ---------------------------------------------------------------------------

class TestEntities:
    def test_timestamp_sensor(self):
        add_entity("sensor.last_boot", TWO_HOURS_AGO.isoformat(), device_class="timestamp")
        assert rtp("sensor.last_boot", now=NOW) == "2 hours"

    def test_duration_sensor_uses_its_unit(self):
        add_entity("sensor.runtime", "90", device_class="duration", unit_of_measurement="min")
        assert rtp("sensor.runtime", now=NOW, parts=2) == "1 hour and 30 minutes"

    def test_duration_sensor_in_seconds(self):
        add_entity("sensor.uptime", "3600", device_class="duration", unit_of_measurement="s")
        assert rtp("sensor.uptime", now=NOW, parts=2) == "1 hour"

    def test_input_datetime_time_only_is_today(self):
        add_entity("input_datetime.wake_up", "07:30:00", has_date=False, has_time=True)
        assert rtp("input_datetime.wake_up", now=NOW, parts=2) == "4 hours and 30 minutes"

    def test_input_datetime_with_date(self):
        add_entity(
            "input_datetime.holiday", "2024-01-20 09:00:00", has_date=True, has_time=True
        )
        assert rtp("input_datetime.holiday", now=NOW, parts=2) == "2 weeks and 3 days"

    @pytest.mark.parametrize("state", ["unavailable", "unknown"])
    def test_unavailable_entity(self, state):
        add_entity("sensor.broken", state, device_class="timestamp")
        assert rtp("sensor.broken", now=NOW) == "Invalid date input"

    def test_unavailable_duration_sensor(self):
        add_entity("sensor.runtime", "unknown", device_class="duration", unit_of_measurement="min")
        assert rtp("sensor.runtime", now=NOW) == "Invalid date input"

    def test_non_existing_entity(self):
        assert rtp("sensor.does_not_exist", now=NOW) == "Invalid date input"
