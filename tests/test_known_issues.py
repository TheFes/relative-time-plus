"""Known issues, recorded as strict xfail tests.

Each test describes the behaviour the macro *should* have. They are expected
to fail today. Once a fix makes one pass, pytest reports it as XPASS and the
run fails (strict=True): remove the xfail marker and move the test to the
matching test file.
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

@pytest.mark.xfail(
    strict=True,
    raises=ValueError,
    reason="date_max.replace(year=...) on 29 February raises "
    "'day is out of range for month' when the earlier year is not a leap year",
)
@pytest.mark.parametrize(
    ("start", "end", "expected"),
    [
        ("2023-02-28", "2024-02-29", "1 year and 1 day"),
        ("2021-03-01", "2024-02-29", "2 years and 11 months"),
    ],
)
def test_leap_day_as_later_date(start, end, expected):
    assert rtp(start, compare_date=end, time=False, parts=2) == expected


@pytest.mark.xfail(strict=True, raises=ValueError, reason="same 29 February issue, with now()")
def test_leap_day_as_now():
    now = datetime(2028, 2, 29, 9, 0, tzinfo=UTC)
    assert rtp("2026-06-15T09:00:00+00:00", now=now, parts=2) == "1 year and 8 months"


# ---------------------------------------------------------------------------
# not_use=['year'] loses the years when less than 28 days remain
# ---------------------------------------------------------------------------

@pytest.mark.xfail(
    strict=True,
    reason="years are only converted to months inside the month check, which "
    "is skipped when the remainder after removing whole years is < 28 days",
)
@pytest.mark.parametrize(
    ("days", "expected"),
    [
        (366 + 5, "12 months and 6 days"),  # 2022-12-27 -> 2024-01-02
        (365 * 3 + 20, "36 months and 2 weeks"),  # 2020-12-13 -> 2024-01-02
    ],
)
def test_not_use_year_keeps_years_as_months(days, expected):
    assert rtp(NOW - timedelta(days=days), now=NOW, parts=2, not_use=["year"]) == expected


# ---------------------------------------------------------------------------
# entity with duration=true (README example), see test_readme_examples.py
# ---------------------------------------------------------------------------

@pytest.mark.xfail(strict=True, reason="duration=true is ignored for non-duration entities")
def test_duration_flag_on_plain_entity():
    add_entity("sensor.minutes_left", "90")
    assert rtp("sensor.minutes_left", now=NOW, duration=True, duration_unit="min", parts=2) == (
        "1 hour and 30 minutes"
    )


# ---------------------------------------------------------------------------
# daylight saving time
# ---------------------------------------------------------------------------

@pytest.mark.xfail(
    strict=True,
    reason="both datetimes are converted with as_local, and Python subtracts "
    "datetimes with the same tzinfo as wall-clock time, so a DST change "
    "adds or removes an hour from the elapsed time",
)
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
# always_show: list and string forms should behave the same
# ---------------------------------------------------------------------------

@pytest.mark.xfail(
    strict=True,
    reason="parts is raised to always_show | count, which counts characters "
    "for a string; with a list, the always_show handling moves requested "
    "parts into not_use (e.g. '2 weeks and 72 hours')",
)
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


@pytest.mark.xfail(
    strict=True,
    reason="always_show=['day', 'hr'] with parts=2 turns the days into hours",
)
def test_always_show_keeps_requested_parts():
    result = rtp(NOW - timedelta(days=17), now=NOW, parts=2, always_show=["day", "hr"])
    assert "3 days" in result


# ---------------------------------------------------------------------------
# error handling
# ---------------------------------------------------------------------------

@pytest.mark.xfail(
    strict=True,
    reason="the error phrases per language are never used; time_split always "
    "returns the English 'Invalid date input'",
)
@pytest.mark.parametrize(
    ("language", "expected"),
    [("nl", "Ongeldige datum"), ("de", "Falsches Datum"), ("en", "Invalid date")],
)
def test_error_is_translated(language, expected):
    assert rtp("garbage", now=NOW, language=language) == expected


@pytest.mark.xfail(
    strict=True,
    reason="excluding every unit with not_use crashes instead of returning "
    "the 'No time parts left to output' error",
)
def test_not_use_everything_returns_error():
    everything = ["year", "month", "week", "day", "hour", "minute", "second", "millisecond"]
    result = rtp(NOW - timedelta(hours=10), now=NOW, not_use=everything)
    assert isinstance(result, str) and result
