"""round_mode: floor (default), common and ceil on the last shown part."""
from datetime import datetime, timedelta, timezone

import pytest

from .conftest import rtp

UTC = timezone.utc
NOW = datetime(2024, 1, 2, 12, 0, tzinfo=UTC)


def ago(**kwargs):
    return NOW - timedelta(**kwargs)


@pytest.mark.parametrize(
    ("delta", "floor", "common", "ceil"),
    [
        (dict(minutes=1, seconds=29), "1 minute", "1 minute", "2 minutes"),
        (dict(minutes=1, seconds=30), "1 minute", "2 minutes", "2 minutes"),
        (dict(minutes=1), "1 minute", "1 minute", "1 minute"),
        (dict(hours=10, minutes=31), "10 hours", "11 hours", "11 hours"),
        (dict(days=2, hours=13), "2 days", "3 days", "3 days"),
        (dict(days=2, hours=11), "2 days", "2 days", "3 days"),
        (dict(seconds=30), "30 seconds", "30 seconds", "30 seconds"),
    ],
)
def test_single_part(delta, floor, common, ceil):
    value = ago(**delta)
    assert rtp(value, now=NOW) == floor
    assert rtp(value, now=NOW, round_mode="floor") == floor
    assert rtp(value, now=NOW, round_mode="common") == common
    assert rtp(value, now=NOW, round_mode="ceil") == ceil


def test_rounding_carries_into_next_unit():
    assert rtp(ago(days=6, hours=13), now=NOW, round_mode="common") == "1 week"
    assert rtp(ago(days=6, hours=13), now=NOW, round_mode="common", not_use="wk") == "7 days"
    assert rtp(ago(minutes=59, seconds=31), now=NOW, round_mode="common") == "1 hour"


def test_rounding_months_and_years():
    assert rtp(ago(days=200), now=NOW, round_mode="common") == "7 months"
    assert rtp(ago(days=330), now=NOW, round_mode="ceil") == "11 months"
    assert rtp(ago(days=500), now=NOW, round_mode="common") == "1 year"


def test_rounding_only_affects_last_part():
    value = ago(hours=2, minutes=40)
    assert rtp(value, now=NOW, parts=2, round_mode="common") == "2 hours and 40 minutes"
    assert rtp(value, now=NOW, parts=1, round_mode="common") == "3 hours"
