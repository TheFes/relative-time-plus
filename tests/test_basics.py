"""Core options: parts, direction, abbr, not_use, always_show, time, compare_date."""
from datetime import datetime, timedelta, timezone

import pytest

from .conftest import rtp

UTC = timezone.utc
NOW = datetime(2024, 1, 2, 12, 0, tzinfo=UTC)


def ago(**kwargs):
    return NOW - timedelta(**kwargs)


def ahead(**kwargs):
    return NOW + timedelta(**kwargs)


# ---------------------------------------------------------------------------
# parts
# ---------------------------------------------------------------------------

class TestParts:
    value = ago(days=10, hours=2, minutes=7, seconds=3)

    @pytest.mark.parametrize(
        ("parts", "expected"),
        [
            (1, "1 week"),
            (2, "1 week and 3 days"),
            (3, "1 week, 3 days and 2 hours"),
            (4, "1 week, 3 days, 2 hours and 7 minutes"),
            (5, "1 week, 3 days, 2 hours, 7 minutes and 3 seconds"),
            (8, "1 week, 3 days, 2 hours, 7 minutes and 3 seconds"),
        ],
    )
    def test_number_of_parts(self, parts, expected):
        assert rtp(self.value, now=NOW, parts=parts) == expected

    def test_default_is_one_part(self):
        assert rtp(self.value, now=NOW) == "1 week"

    def test_positional_parts(self):
        assert rtp(self.value, 2, now=NOW) == "1 week and 3 days"

    def test_zero_parts_in_between_are_counted_but_hidden(self):
        # 1 month, 0 weeks, 1 day: the empty week uses up the second part
        assert rtp("2024-01-31", compare_date="2024-03-01", time=False, parts=2) == "1 month"
        assert (
            rtp("2024-01-31", compare_date="2024-03-01", time=False, parts=3)
            == "1 month and 1 day"
        )


# ---------------------------------------------------------------------------
# direction and edge values
# ---------------------------------------------------------------------------

def test_future_and_past_give_the_same_text():
    past = rtp(ago(days=2, hours=5), now=NOW, parts=2)
    future = rtp(ahead(days=2, hours=5), now=NOW, parts=2)
    assert past == future == "2 days and 5 hours"


def test_same_moment_is_zero_seconds():
    assert rtp(NOW, now=NOW) == "0 seconds"


def test_less_than_smallest_unit_is_zero_of_that_unit():
    assert rtp(ago(milliseconds=400), now=NOW) == "0 seconds"
    assert rtp(ago(seconds=40), now=NOW, not_use=["second", "millisecond"]) == "0 minutes"


def test_milliseconds_when_enabled():
    assert rtp(ago(milliseconds=250), now=NOW, not_use=[]) == "250 milliseconds"
    assert (
        rtp(ago(milliseconds=1500), now=NOW, not_use=[], parts=2)
        == "1 second and 500 milliseconds"
    )


def test_singular_and_plural():
    assert rtp(ago(hours=1), now=NOW) == "1 hour"
    assert rtp(ago(hours=2), now=NOW) == "2 hours"
    assert rtp(ago(minutes=1), now=NOW) == "1 minute"


# ---------------------------------------------------------------------------
# abbr
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("abbr", [True, "true", "on", 1])
def test_abbr_truthy_values(abbr):
    assert rtp(ago(days=1, hours=2, minutes=10), now=NOW, parts=3, abbr=abbr) == "1 day, 2 hr and 10 min"


@pytest.mark.parametrize("abbr", [False, "false", "off", 0, "nonsense"])
def test_abbr_falsy_values(abbr):
    assert rtp(ago(days=1, hours=2), now=NOW, parts=2, abbr=abbr) == "1 day and 2 hours"


# ---------------------------------------------------------------------------
# not_use
# ---------------------------------------------------------------------------

class TestNotUse:
    value = ago(days=17, hours=2)

    @pytest.mark.parametrize(
        "not_use",
        [["week", "millisecond"], ["wk", "ms"], "week, millisecond", "wk,ms", "wk"],
    )
    def test_list_string_and_abbreviations_are_equivalent(self, not_use):
        assert rtp(self.value, now=NOW, parts=2, not_use=not_use) == "17 days and 2 hours"

    def test_excluded_parts_roll_into_smaller_parts(self):
        assert rtp(ago(hours=50), now=NOW, not_use=["day", "week"]) == "50 hours"
        assert rtp(ago(days=200), now=NOW, not_use=["year", "month", "week"]) == "200 days"

    def test_excluded_months_roll_into_weeks(self):
        assert (
            rtp(ago(days=200), now=NOW, parts=2, not_use=["year", "month"])
            == "28 weeks and 4 days"
        )

    def test_excluded_years_roll_into_months(self):
        # 2020-11-23 -> 2024-01-02 (see test_known_issues for a remainder < 28 days)
        assert (
            rtp(ago(days=365 * 3 + 40), now=NOW, parts=2, not_use=["year"])
            == "37 months and 1 week"
        )

    def test_unknown_values_are_ignored(self):
        assert rtp(self.value, now=NOW, parts=2, not_use=["wk", "fortnight"]) == "17 days and 2 hours"


# ---------------------------------------------------------------------------
# always_show
# ---------------------------------------------------------------------------

class TestAlwaysShow:
    def test_zero_part_before_first_value_is_shown(self):
        assert rtp(ago(minutes=5), now=NOW, parts=2, always_show=["hr"]) == "0 hours and 5 minutes"

    def test_all_with_enough_parts(self):
        assert (
            rtp(ago(days=17), now=NOW, parts=8, always_show="all")
            == "0 years, 0 months, 2 weeks, 3 days, 0 hours, 0 minutes and 0 seconds"
        )

    def test_comma_separated_string(self):
        assert (
            rtp(ago(days=17), now=NOW, parts=2, always_show="day, hr")
            == "2 weeks, 3 days and 0 hours"
        )


# ---------------------------------------------------------------------------
# time
# ---------------------------------------------------------------------------

class TestTime:
    def test_time_false_compares_dates_only(self):
        # 13 hours apart, but on different calendar days
        assert rtp(datetime(2024, 1, 1, 23, 0, tzinfo=UTC), now=NOW, time=False) == "1 day"

    def test_time_false_same_day(self):
        assert rtp(ago(hours=5), now=NOW, time=False) == "0 days"

    @pytest.mark.parametrize("time", [False, "false", "off"])
    def test_time_falsy_values(self, time):
        assert rtp(ago(hours=5), now=NOW, time=time) == "0 days"


# ---------------------------------------------------------------------------
# compare_date
# ---------------------------------------------------------------------------

class TestCompareDate:
    target = ago(hours=1)

    @pytest.mark.parametrize(
        "compare_date",
        [
            ago(hours=4),
            ago(hours=4).isoformat(),
            ago(hours=4).timestamp(),
            int(ago(hours=4).timestamp()),
        ],
    )
    def test_formats(self, compare_date):
        assert rtp(self.target, now=NOW, compare_date=compare_date) == "3 hours"

    def test_invalid_compare_date(self):
        assert rtp(self.target, now=NOW, compare_date="bogus") == "Invalid date input"

    def test_defaults_to_now(self, ha_time):
        ha_time(NOW + timedelta(hours=6))
        assert rtp(self.target) == "7 hours"


# ---------------------------------------------------------------------------
# invalid input
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("value", ["garbage", "", None, "2024-13-45"])
def test_invalid_input(value):
    assert rtp(value, now=NOW) == "Invalid date input"
