"""relative: 'in ...' / '... ago' output (issue #65) and the join format (issue #67)."""
from datetime import datetime, timedelta, timezone

import pytest

from .conftest import rtp

UTC = timezone.utc
NOW = datetime(2024, 1, 2, 12, 0, tzinfo=UTC)
PAST = NOW - timedelta(days=2, hours=1)
FUTURE = NOW + timedelta(days=2, hours=1)


@pytest.mark.parametrize(
    ("language", "past", "future"),
    [
        ("en", "2 days and 1 hour ago", "in 2 days and 1 hour"),
        ("nl", "2 dagen en 1 uur geleden", "over 2 dagen en 1 uur"),
        ("de", "vor 2 Tagen und 1 Stunde", "in 2 Tagen und 1 Stunde"),
        ("cs", "před 2 dny a 1 hodinou", "za 2 dny a 1 hodinu"),
        ("hu", "2 nap és 1 órája", "2 nap és 1 óra múlva"),
        ("he", "לפני 2 ימים ו-1 שעה", "בעוד 2 ימים ו-1 שעה"),
    ],
)
def test_auto_direction(language, past, future):
    assert rtp(PAST, now=NOW, parts=2, language=language, relative=True) == past
    assert rtp(FUTURE, now=NOW, parts=2, language=language, relative=True) == future


@pytest.mark.parametrize("relative", [True, "true", "on", "auto"])
def test_auto_values(relative):
    assert rtp(PAST, now=NOW, parts=2, relative=relative) == "2 days and 1 hour ago"


@pytest.mark.parametrize("relative", [False, "false", None, "nonsense"])
def test_default_is_not_relative(relative):
    assert rtp(PAST, now=NOW, parts=2, relative=relative) == "2 days and 1 hour"


def test_forced_direction():
    assert rtp(PAST, now=NOW, parts=2, relative="future") == "in 2 days and 1 hour"
    assert rtp(FUTURE, now=NOW, parts=2, relative="past") == "2 days and 1 hour ago"


def test_duration_has_no_direction_so_can_be_forced():
    # a duration (e.g. uptime) is added to now, so 'auto' sees it as future
    assert rtp(300, now=NOW, duration=True, relative=True) == "in 5 minutes"
    assert rtp(300, now=NOW, duration=True, relative="past") == "5 minutes ago"


def test_timedelta_direction():
    assert rtp(timedelta(minutes=5), now=NOW, relative=True) == "in 5 minutes"
    assert rtp(timedelta(minutes=-5), now=NOW, relative=True) == "5 minutes ago"


def test_naive_input_is_compared_as_local_time(local_tz):
    local_tz("Europe/Amsterdam")
    # 12:30 local is 11:30 UTC, so it is in the past
    assert rtp("2024-01-02 12:30:00", now=NOW, relative=True) == "30 minutes ago"


@pytest.mark.parametrize(
    ("minutes", "past", "future"),
    [
        (1, "před 1 minutou", "za 1 minutu"),
        (2, "před 2 minutami", "za 2 minuty"),
        (5, "před 5 minutami", "za 5 minut"),
    ],
)
def test_czech_cases(minutes, past, future):
    assert rtp(NOW - timedelta(minutes=minutes), now=NOW, language="cs", relative=True) == past
    assert rtp(NOW + timedelta(minutes=minutes), now=NOW, language="cs", relative=True) == future


def test_hungarian_suffix_only_on_last_part():
    result = rtp(NOW - timedelta(hours=1, minutes=5), now=NOW, parts=2, language="hu", relative=True)
    assert result == "1 óra és 5 perce"


def test_german_singular_unchanged():
    assert rtp(NOW - timedelta(days=1), now=NOW, language="de", relative=True) == "vor 1 Tag"


def test_language_without_relative_phrases_is_unchanged():
    assert rtp(PAST, now=NOW, parts=2, language="fr", relative=True) == "2 jours et 1 heure"


def test_abbr_with_relative():
    assert rtp(PAST, now=NOW, parts=2, abbr=True, relative=True) == "2 day and 1 hr ago"


def test_error_is_not_wrapped():
    assert rtp("garbage", now=NOW, relative=True) == "Invalid date input"


def test_single_part_is_wrapped():
    assert rtp(NOW - timedelta(minutes=5), now=NOW, relative=True) == "5 minutes ago"


class TestHebrewJoin:
    def test_combine_is_a_prefix(self):
        result = rtp(NOW - timedelta(days=5, hours=13, minutes=14, seconds=15), now=NOW, parts=8, language="he")
        assert result == "5 ימים, 13 שעות, 14 דקות ו-15 שניות"

    def test_abbreviations(self):
        result = rtp(NOW - timedelta(days=5, hours=13), now=NOW, parts=2, language="he", abbr=True)
        assert result == "5 י' ו-13 שע'"
