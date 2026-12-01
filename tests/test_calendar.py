"""Calendar arithmetic: months of different lengths, years, leap years, timezones."""
from datetime import datetime, timedelta, timezone

import pytest

from .conftest import rtp

UTC = timezone.utc


@pytest.mark.parametrize(
    ("start", "end", "parts", "expected"),
    [
        # whole months, independent of month length
        ("2023-01-15", "2023-02-15", 1, "1 month"),
        ("2023-02-15", "2023-03-15", 1, "1 month"),
        ("2023-01-10", "2023-04-09", 2, "2 months and 4 weeks"),
        ("2024-01-10", "2024-03-15", 3, "2 months and 5 days"),
        # month end clamping
        ("2024-01-31", "2024-02-29", 2, "4 weeks and 1 day"),
        ("2024-01-31", "2024-03-01", 3, "1 month and 1 day"),
        ("2023-01-31", "2023-02-28", 2, "4 weeks"),
        # years
        ("2018-12-25", "2023-12-25", 1, "5 years"),
        ("2022-11-28", "2024-01-02", 3, "1 year and 1 month"),  # 0 weeks uses a part
        ("2022-11-28", "2024-01-02", 4, "1 year, 1 month and 4 days"),
        ("2023-01-03", "2024-01-02", 2, "11 months and 4 weeks"),
        # leap years
        ("2020-02-29", "2024-02-29", 3, "4 years"),
        # a 29 February anniversary passes on 1 March in a non-leap year
        ("2020-02-29", "2024-02-28", 4, "3 years, 11 months, 3 weeks and 6 days"),
        ("2024-02-29", "2025-03-01", 2, "1 year"),
        ("2024-02-29", "2025-02-28", 2, "11 months and 4 weeks"),
    ],
)
def test_date_differences(start, end, parts, expected):
    assert rtp(start, compare_date=end, time=False, parts=parts) == expected


@pytest.mark.parametrize(
    ("start", "end", "parts", "expected"),
    [
        ("2024-01-01T00:00:00+00:00", "2024-12-31T23:59:59+00:00", 8,
         "11 months, 4 weeks, 2 days, 23 hours, 59 minutes and 59 seconds"),
        ("2024-01-02T12:00:00+00:00", "2024-02-02T11:59:00+00:00", 2,
         "4 weeks and 2 days"),
        ("2024-01-02T12:00:00+00:00", "2024-02-02T12:00:00+00:00", 2,
         "1 month"),
    ],
)
def test_datetime_differences(start, end, parts, expected):
    assert rtp(start, compare_date=end, parts=parts) == expected


def test_order_of_input_and_compare_date_does_not_matter():
    a = rtp("2022-11-28", compare_date="2024-01-02", time=False, parts=4)
    b = rtp("2024-01-02", compare_date="2022-11-28", time=False, parts=4)
    assert a == b


class TestLocalTimezone:
    def test_month_is_counted_in_local_time(self, local_tz):
        # 2024-01-31 23:30 UTC is already 1 February in Amsterdam
        local_tz("Europe/Amsterdam")
        result = rtp(
            "2024-01-31T23:30:00+00:00",
            compare_date="2024-03-01T00:30:00+01:00",
            parts=2,
        )
        assert result == "1 month"

    def test_month_in_utc_for_comparison(self):
        result = rtp(
            "2024-01-31T23:30:00+00:00",
            compare_date="2024-02-29T23:30:00+00:00",
            parts=2,
        )
        assert result == "4 weeks and 1 day"

    def test_time_false_uses_local_date(self, local_tz):
        # 23:30 UTC on the 1st is 00:30 on the 2nd in Amsterdam: same day as now
        local_tz("Europe/Amsterdam")
        result = rtp(
            "2024-01-01T23:30:00+00:00",
            now=datetime(2024, 1, 2, 20, 0, tzinfo=UTC),
            time=False,
        )
        assert result == "0 days"

    def test_naive_strings_are_local(self, local_tz):
        local_tz("Europe/Amsterdam")
        result = rtp("2024-01-02 10:00:00", now=datetime(2024, 1, 2, 12, 0, tzinfo=UTC))
        # 10:00 Amsterdam is 09:00 UTC
        assert result == "3 hours"
