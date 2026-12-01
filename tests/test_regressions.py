"""Regression tests for bugs found when the test package was introduced.

Each section describes the original bug; the tests pin the fixed behaviour.
"""
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

import pytest

from .conftest import add_entity, rtp

UTC = timezone.utc
AMS = ZoneInfo("Europe/Amsterdam")
NOW = datetime(2024, 1, 2, 12, 0, tzinfo=UTC)


# ---------------------------------------------------------------------------
# 29 February as the later date
# ---------------------------------------------------------------------------

# Used to raise "day is out of range for month" because of
# date_max.replace(year=...) when the earlier year is not a leap year.
@pytest.mark.parametrize(
    ("start", "end", "parts", "expected"),
    [
        ("2023-02-28", "2024-02-29", 4, "1 year and 1 day"),
        ("2021-03-01", "2024-02-29", 2, "2 years and 11 months"),
    ],
)
def test_leap_day_as_later_date(start, end, parts, expected):
    assert rtp(start, compare_date=end, time=False, parts=parts) == expected


def test_leap_day_as_now():
    now = datetime(2028, 2, 29, 9, 0, tzinfo=UTC)
    assert rtp("2026-06-15T09:00:00+00:00", now=now, parts=2) == "1 year and 8 months"


# ---------------------------------------------------------------------------
# not_use=['year'] lost the years when less than 28 days remained, because
# years were only converted to months inside the month check
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    ("days", "parts", "expected"),
    [
        (366 + 5, 3, "12 months and 6 days"),  # 2022-12-27 -> 2024-01-02 (0 weeks uses a part)
        (365 * 3 + 20, 2, "36 months and 2 weeks"),  # 2020-12-13 -> 2024-01-02
    ],
)
def test_not_use_year_keeps_years_as_months(days, parts, expected):
    assert rtp(NOW - timedelta(days=days), now=NOW, parts=parts, not_use=["year"]) == expected


# ---------------------------------------------------------------------------
# duration=true was ignored for entities without device_class duration
# (README example), see test_readme_examples.py
# ---------------------------------------------------------------------------

def test_duration_flag_on_plain_entity():
    add_entity("sensor.minutes_left", "90")
    assert rtp("sensor.minutes_left", now=NOW, duration=True, duration_unit="min", parts=2) == (
        "1 hour and 30 minutes"
    )


# ---------------------------------------------------------------------------
# daylight saving time: datetimes with the same tzinfo are subtracted as wall
# clock time by Python, so a DST change added or removed an hour
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    ("start", "now", "expected"),
    [
        # spring forward: 01:00 -> 04:00 local is 2 real hours
        (datetime(2024, 3, 31, 1, 0, tzinfo=AMS), datetime(2024, 3, 31, 4, 0, tzinfo=AMS), "2 hours"),
        # same moment given in UTC
        (datetime(2024, 3, 31, 0, 0, tzinfo=UTC), datetime(2024, 3, 31, 2, 0, tzinfo=UTC), "2 hours"),
        # fall back: 01:00 -> 04:00 local is 4 real hours
        (datetime(2024, 10, 27, 1, 0, tzinfo=AMS), datetime(2024, 10, 27, 4, 0, tzinfo=AMS), "4 hours"),
    ],
    ids=["spring_local", "spring_utc", "autumn_local"],
)
def test_elapsed_time_across_dst(local_tz, start, now, expected):
    local_tz("Europe/Amsterdam")
    assert rtp(start, now=now, parts=2) == expected


# ---------------------------------------------------------------------------
# always_show: list and string forms behave the same. parts used to be raised
# to the number of *characters* of a string, and with a list the always_show
# handling moved requested parts into not_use ('2 weeks and 72 hours').
# Now parts is never lower than the number of always_show parts, and parts
# outside always_show make room for them.
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    ("as_list", "as_string", "parts"),
    [
        (["day", "hr"], "day, hr", 2),
        (["all"], "all", 1),
        (["all"], "all", 2),
    ],
)
def test_always_show_list_equals_string(as_list, as_string, parts):
    value = NOW - timedelta(days=17)
    assert rtp(value, now=NOW, parts=parts, always_show=as_list) == rtp(
        value, now=NOW, parts=parts, always_show=as_string
    )


def test_always_show_keeps_requested_parts():
    result = rtp(NOW - timedelta(days=17), now=NOW, parts=2, always_show=["day", "hr"])
    assert result == "17 days and 0 hours"


def test_always_show_all_ignores_lower_parts():
    result = rtp(NOW - timedelta(days=17), now=NOW, parts=1, always_show="all")
    assert result == "0 years, 0 months, 2 weeks, 3 days, 0 hours, 0 minutes and 0 seconds"


# ---------------------------------------------------------------------------
# error handling: the translated error phrases were never used, and excluding
# every unit with not_use crashed
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    ("language", "expected"),
    [("nl", "Ongeldige datum"), ("de", "Falsches Datum"), ("en", "Invalid date input")],
)
def test_error_is_translated(language, expected):
    assert rtp("garbage", now=NOW, language=language) == expected


def test_not_use_everything_returns_error():
    everything = ["year", "month", "week", "day", "hour", "minute", "second", "millisecond"]
    result = rtp(NOW - timedelta(hours=10), now=NOW, not_use=everything)
    assert result == "No time parts left to output"


class TestDstOtherPaths:
    """Inputs relative to now() and rounding also use the real elapsed time."""

    SPRING = datetime(2024, 3, 31, 0, 30, tzinfo=UTC)  # 01:30 in Amsterdam, before the change

    def test_timedelta_input(self, local_tz):
        local_tz("Europe/Amsterdam")
        assert rtp(timedelta(hours=2), now=self.SPRING) == "2 hours"

    def test_duration_input(self, local_tz):
        local_tz("Europe/Amsterdam")
        assert rtp(150, now=self.SPRING, duration=True, duration_unit="min", parts=2) == (
            "2 hours and 30 minutes"
        )

    def test_rounding(self, local_tz):
        local_tz("Europe/Amsterdam")
        start = datetime(2024, 3, 31, 1, 0, tzinfo=AMS)
        now = datetime(2024, 3, 31, 4, 40, tzinfo=AMS)  # 2:40 real elapsed
        assert rtp(start, now=now, round_mode="common") == "3 hours"
        assert rtp(start, now=now, round_mode="ceil") == "3 hours"
        assert rtp(start, now=now) == "2 hours"

    def test_day_across_dst_is_real_elapsed_time(self, local_tz):
        # 12:00 Saturday to 12:00 Sunday is only 23 hours on the spring-forward weekend
        local_tz("Europe/Amsterdam")
        start = datetime(2024, 3, 30, 12, 0, tzinfo=AMS)
        now = datetime(2024, 3, 31, 12, 0, tzinfo=AMS)
        assert rtp(start, now=now) == "23 hours"
        assert rtp(start, now=now, time=False) == "1 day"

    def test_months_across_dst(self, local_tz):
        local_tz("Europe/Amsterdam")
        start = datetime(2024, 3, 15, 12, 0, tzinfo=AMS)
        now = datetime(2024, 4, 15, 12, 0, tzinfo=AMS)
        assert rtp(start, now=now, parts=2) == "1 month"


# ---------------------------------------------------------------------------
# time_split refactor: rounding and month handling
# ---------------------------------------------------------------------------

def test_always_show_rounds_on_last_shown_part():
    # rounding was applied to 'day' instead of the last shown part 'hour'
    value = NOW - timedelta(days=17, hours=5, minutes=40)
    assert rtp(value, now=NOW, parts=2, always_show=["day", "hr"], round_mode="common") == (
        "17 days and 6 hours"
    )


def test_round_year_shown_by_always_show_below_one_year():
    # raised "'ms_yrs' is undefined"
    assert rtp(NOW - timedelta(days=100), now=NOW, always_show=["yr"], round_mode="ceil") == "1 year"


@pytest.mark.parametrize("round_mode", ["common", "ceil"])
def test_round_month_uses_real_month_length(round_mode):
    # 1 month and 17 days: the shift to round up did not reach the next month
    assert rtp("2023-12-17", compare_date="2024-02-03", time=False, round_mode=round_mode) == "2 months"


MONTHS_ONLY = ["wk", "day", "hr", "min", "sec", "ms"]


@pytest.mark.parametrize(
    ("start", "end", "floor", "common"),
    [
        # used the length of the compare_date month: 30 days < 31 gave '0 months'
        ("2023-01-31", "2023-03-02", "1 month", "1 month"),
        # raised "No first item, sequence was empty"
        ("2024-01-31", "2024-02-29", "0 months", "1 month"),
        ("2023-03-31", "2023-04-30", "0 months", "1 month"),
    ],
)
def test_months_only(start, end, floor, common):
    assert rtp(start, compare_date=end, time=False, not_use=MONTHS_ONLY) == floor
    assert rtp(start, compare_date=end, time=False, not_use=MONTHS_ONLY, round_mode="common") == common


def test_leap_day_anniversary_with_time():
    # 29 February 15:00 + 1 year was 1 March 15:00, giving '1 year and -1 weeks'
    assert rtp("2024-02-29T15:00:00+00:00", compare_date="2025-03-01T10:00:00+00:00", parts=3) == "1 year"
    assert rtp("2024-02-29T15:00:00+00:00", compare_date="2025-03-01T10:00:00+00:00", parts=8) == (
        "1 year and 10 hours"
    )


def test_documented_month_rounding_example():
    # documentation/2-output.md: 1 month and 15 days in a 30 and a 31 day month
    assert rtp("2023-05-01", compare_date="2023-06-16", time=False, round_mode="common") == "2 months"
    assert rtp("2023-04-01", compare_date="2023-05-16", time=False, round_mode="common") == "1 month"
