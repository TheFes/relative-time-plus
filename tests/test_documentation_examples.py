"""The examples in README.md and documentation/ must keep producing the documented output.

The tables in documentation/llm-reference.md and documentation/3-language.md are
read from the files themselves, so they can't drift from the macro.
The other examples are copied here, and must be updated together with the docs.
"""
import re
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

from .conftest import add_entity, language_phrases, render, rtp, time_split

UTC = timezone.utc
NOW = datetime(2024, 1, 2, 12, 0, tzinfo=UTC)
DOCS = Path(__file__).resolve().parent.parent / "documentation"
IMPORT = "{% from 'relative_time_plus.jinja' import relative_time_plus, time_split %}"

# the difference used on most documentation pages
D17 = NOW - timedelta(days=17, hours=2, minutes=35, seconds=12)


def tpl(source: str, **variables) -> str:
    """Render a documentation template, and normalise the whitespace."""
    output = render(IMPORT + source, now=NOW, **variables)
    return "\n".join(line.strip() for line in output.strip().splitlines() if line.strip())


# ---------------------------------------------------------------------------
# tables read from the documentation files
# ---------------------------------------------------------------------------

def _llm_reference_rows():
    text = (DOCS / "llm-reference.md").read_text(encoding="utf-8")
    section = text.split("## Verified examples", 1)[1].split("\n## ", 1)[0]
    rows, base = [], None
    for template, expected in re.findall(r"^\| `?(.+?)`? \| `(.+)` \|$", section, re.M):
        if template.startswith("same, "):
            call = base[:-1] + ", " + template[len("same, "):].strip("`") + ")"
        else:
            call = base = template
        rows.append(pytest.param(call, expected, id=call))
    assert len(rows) > 20
    return rows


@pytest.mark.parametrize(("call", "expected"), _llm_reference_rows())
def test_llm_reference_verified_examples(call, expected):
    assert tpl("{{ " + call + " }}") == expected


def _language_rows():
    text = (DOCS / "3-language.md").read_text(encoding="utf-8")
    rows = re.findall(r"^\| [^|]+ \| `(\w+)` \| `(.+?)` \|", text, re.M)
    assert len(rows) == 20
    return rows


@pytest.mark.parametrize(("language", "expected"), _language_rows())
def test_language_table(language, expected):
    assert rtp(D17, now=NOW, parts=3, language=language) == expected


# ---------------------------------------------------------------------------
# README.md quick start
# ---------------------------------------------------------------------------

class TestReadme:
    def setup_method(self):
        add_entity("light.office", "on", last_changed=NOW - timedelta(hours=3, minutes=1))
        add_entity("sensor.last_boot", (NOW - timedelta(hours=5, minutes=12, seconds=8)).isoformat())

    def test_last_changed(self):
        assert tpl("{{ relative_time_plus(states.light.office.last_changed) }}") == "3 hours"

    def test_entity_two_parts(self):
        assert tpl("{{ relative_time_plus('sensor.last_boot', parts=2) }}") == "5 hours and 12 minutes"

    def test_entity_dutch_abbreviated(self):
        result = tpl("{{ relative_time_plus('sensor.last_boot', parts=3, abbr=true, language='nl') }}")
        assert result == "5 u, 12 min en 8 sec"


# ---------------------------------------------------------------------------
# 0-how-to.md
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    ("kwargs", "expected"),
    [
        ({}, "2 weeks"),
        ({"parts": 3}, "2 weeks, 3 days and 2 hours"),
        ({"parts": 3, "not_use": "week"}, "17 days, 2 hours and 35 minutes"),
        ({"parts": 3, "abbr": True}, "2 wk, 3 day and 2 hr"),
        ({"parts": 3, "language": "nl"}, "2 weken, 3 dagen en 2 uur"),
    ],
)
def test_how_to_table(kwargs, expected):
    assert rtp(D17, now=NOW, **kwargs) == expected


def test_how_to_parts_are_consecutive():
    two_weeks_three_hours = NOW - timedelta(days=14, hours=3)
    assert rtp(two_weeks_three_hours, now=NOW, parts=2) == "2 weeks"
    assert rtp(two_weeks_three_hours, now=NOW, parts=3) == "2 weeks and 3 hours"


# ---------------------------------------------------------------------------
# 1-input.md
# ---------------------------------------------------------------------------

class TestInput:
    def test_compare_date(self):
        result = rtp("2024-01-01", now=NOW, compare_date="2024-02-15", parts=2, not_use="week")
        assert result == "1 month and 14 days"

    def test_compare_date_entity_id_is_not_supported(self):
        add_entity("sensor.next_alarm", "2024-01-01T12:00:00+00:00")
        assert rtp(NOW, now=NOW, compare_date="sensor.next_alarm") == "Invalid date input"

    def test_time_false(self):
        christmas = datetime(2023, 12, 25, 23, 0, tzinfo=UTC)
        assert rtp(christmas, now=NOW, parts=2) == "1 week"
        assert rtp(christmas, now=NOW, parts=2, time=False) == "1 week and 1 day"

    def test_duration(self):
        assert rtp(5025, now=NOW, duration=True, parts=3) == "1 hour, 23 minutes and 45 seconds"

    def test_duration_unit_with_entity(self):
        add_entity("input_number.hours_since_lunch", "2.5")
        result = rtp(
            "input_number.hours_since_lunch", now=NOW, duration=True, duration_unit="h", parts=2
        )
        assert result == "2 hours and 30 minutes"

    def test_number_entity_without_duration_is_a_timestamp(self):
        add_entity("input_number.hours_since_lunch", "2.5")
        assert rtp("input_number.hours_since_lunch", now=NOW) == "54 years"

    def test_unknown_duration_unit_is_seconds(self):
        assert rtp(90, now=NOW, duration=True, duration_unit="hours") == "1 minute"

    def test_time_only_input_datetime_is_today(self):
        add_entity("input_datetime.alarm_time", "07:30:00", has_date=False, has_time=True)
        assert rtp("input_datetime.alarm_time", now=NOW, parts=2) == "4 hours and 30 minutes"

    @pytest.mark.parametrize(
        ("start", "end"),
        [("2024-01-15", "2024-02-15"), ("2024-02-15", "2024-03-15")],
    )
    def test_month_follows_the_calendar(self, start, end):
        assert rtp(start, now=NOW, compare_date=end, not_use="week") == "1 month"


# ---------------------------------------------------------------------------
# 2-output.md
# ---------------------------------------------------------------------------

class TestOutput:
    @pytest.mark.parametrize(
        ("kwargs", "expected"),
        [
            ({}, "2 weeks"),
            ({"parts": 2}, "2 weeks and 3 days"),
            ({"parts": 4}, "2 weeks, 3 days, 2 hours and 35 minutes"),
            ({"parts": 10}, "2 weeks, 3 days, 2 hours, 35 minutes and 12 seconds"),
            ({"parts": 3, "not_use": "week"}, "17 days, 2 hours and 35 minutes"),
            ({"not_use": "yr, mth, wk, day"}, "410 hours"),
            ({"parts": 2, "not_use": ["week", "day"]}, "410 hours and 35 minutes"),
            ({"parts": 2, "not_use": "weeks"}, "2 weeks and 3 days"),
        ],
    )
    def test_parts_and_not_use(self, kwargs, expected):
        assert rtp(D17, now=NOW, **kwargs) == expected

    def test_not_use_replaces_the_default(self):
        with_ms = D17 + timedelta(milliseconds=250)
        assert rtp(with_ms, now=NOW, parts=8, not_use="week").endswith("750 milliseconds")
        assert not rtp(with_ms, now=NOW, parts=8, not_use="week, ms").endswith("milliseconds")

    @pytest.mark.parametrize(
        ("kwargs", "expected"),
        [
            ({}, "3 hours"),
            ({"always_show": "hr, min, sec"}, "3 hours, 0 minutes and 0 seconds"),
            ({"always_show": "all", "not_use": "yr, mth, wk, ms"}, "0 days, 3 hours, 0 minutes and 0 seconds"),
            ({"always_show": "all"}, "0 years, 0 months, 0 weeks, 0 days, 3 hours, 0 minutes and 0 seconds"),
        ],
    )
    def test_always_show(self, kwargs, expected):
        assert rtp(NOW - timedelta(hours=3), now=NOW, **kwargs) == expected

    def test_always_show_makes_room(self):
        result = rtp(
            NOW - timedelta(days=3, hours=2, minutes=3), now=NOW, always_show="hr, min, sec", parts=1
        )
        assert result == "74 hours, 3 minutes and 0 seconds"

    @pytest.mark.parametrize(
        ("round_mode", "expected"),
        [("floor", "2 hours"), ("common", "3 hours"), ("ceil", "3 hours")],
    )
    def test_round_mode(self, round_mode, expected):
        assert rtp(NOW - timedelta(hours=2, minutes=40), now=NOW, round_mode=round_mode) == expected

    def test_round_mode_carries_over(self):
        almost_three = NOW - timedelta(hours=2, minutes=59, seconds=40)
        assert rtp(almost_three, now=NOW, parts=2, round_mode="common") == "3 hours"


# ---------------------------------------------------------------------------
# 3-language.md
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    ("language", "expected"),
    [("en", "2 wk, 3 day and 2 hr"), ("nl", "2 wk, 3 dg en 2 u"), ("de", "2 Wo., 3 Tg. und 2 Std.")],
)
def test_abbr(language, expected):
    assert rtp(D17, now=NOW, parts=3, abbr=True, language=language) == expected


def test_unknown_language_falls_back_to_english():
    assert rtp(D17, now=NOW, parts=2, language="de-DE") == "2 weeks and 3 days"


def test_dk_is_danish():
    assert rtp(D17, now=NOW, parts=3, language="dk") == rtp(D17, now=NOW, parts=3, language="da")


# ---------------------------------------------------------------------------
# 4-errors.md
# ---------------------------------------------------------------------------

class TestErrors:
    def test_guard(self):
        source = """
            {% if has_value('sensor.last_boot') %}
              {{ relative_time_plus('sensor.last_boot', parts=2) }}
            {% else %}
              Unknown
            {% endif %}"""
        assert tpl(source) == "Unknown"
        add_entity("sensor.last_boot", (NOW - timedelta(hours=5, minutes=12)).isoformat())
        assert tpl(source) == "5 hours and 12 minutes"

    @pytest.mark.parametrize("state", ["unknown", "unavailable", "not a date"])
    def test_invalid_date_input(self, state):
        add_entity("sensor.last_boot", state)
        assert rtp("sensor.last_boot", now=NOW) == "Invalid date input"
        assert rtp("sensor.last_boot", now=NOW, language="nl") == "Ongeldige datum"

    def test_missing_entity(self):
        assert rtp("sensor.does_not_exist", now=NOW) == "Invalid date input"

    def test_no_time_parts_left(self):
        all_units = "yr, mth, wk, day, hr, min, sec, ms"
        assert rtp(D17, now=NOW, not_use=all_units, language="nl") == "No time parts left to output"

    def test_same_moment(self):
        assert rtp(NOW, now=NOW) == "0 seconds"

    def test_smaller_than_smallest_unit(self):
        thirty_seconds = NOW - timedelta(seconds=30)
        assert rtp(thirty_seconds, now=NOW, not_use="sec, ms") == "0 minutes"
        assert rtp(thirty_seconds, now=NOW, not_use="sec, ms", round_mode="ceil") == "1 minute"

    def test_future_is_the_same_as_past(self):
        assert rtp(NOW + (NOW - D17), now=NOW, parts=3) == rtp(D17, now=NOW, parts=3)

    def test_number_without_duration(self):
        assert rtp(5025, now=NOW) == "54 years"


# ---------------------------------------------------------------------------
# 5-examples.md
# ---------------------------------------------------------------------------

class TestExamples:
    def test_ago_or_in(self):
        source = """
            {% set moment = states('sensor.next_alarm') | as_datetime %}
            {% if moment > now() %}
              in {{ relative_time_plus(moment, parts=2) }}
            {% else %}
              {{ relative_time_plus(moment, parts=2) }} ago
            {% endif %}"""
        add_entity("sensor.next_alarm", (NOW + timedelta(hours=7, minutes=30)).isoformat())
        assert tpl(source) == "in 7 hours and 30 minutes"
        add_entity("sensor.next_alarm", (NOW - timedelta(minutes=10)).isoformat())
        assert tpl(source) == "10 minutes ago"

    def test_ago_or_in_llm_reference(self):
        source = (
            "{% set m = states('sensor.x') | as_datetime %}"
            "{{ 'in ' if m > now() else '' }}{{ relative_time_plus(m, parts=2) }}"
            "{{ ' ago' if m <= now() else '' }}"
        )
        add_entity("sensor.x", (NOW - timedelta(minutes=10)).isoformat())
        assert tpl(source) == "10 minutes ago"

    def test_light_on_for(self):
        add_entity("light.office", "on", last_changed=NOW - timedelta(hours=3, minutes=1))
        source = (
            "The office light has been {{ states('light.office') }} for "
            "{{ relative_time_plus(states.light.office.last_changed, parts=2) }}."
        )
        assert tpl(source) == "The office light has been on for 3 hours and 1 minute."

    def test_lights_on_list(self):
        add_entity("light.office", "on", NOW - timedelta(hours=3, minutes=1), friendly_name="Office")
        add_entity("light.kitchen", "on", NOW - timedelta(minutes=25), friendly_name="Kitchen")
        add_entity("light.hall", "off", NOW - timedelta(minutes=5), friendly_name="Hall")
        source = """
            {% for light in states.light | selectattr('state', 'eq', 'on') %}
            - {{ light.name }}: {{ relative_time_plus(light.last_changed, parts=2) }}
            {% endfor %}"""
        assert tpl(source) == "- Kitchen: 25 minutes\n- Office: 3 hours and 1 minute"

    def test_uptime_sensor(self):
        add_entity("sensor.uptime", (NOW - timedelta(days=2, hours=4, minutes=20)).isoformat())
        source = "{{ relative_time_plus('sensor.uptime', parts=2, not_use='week, second, ms') }}"
        assert tpl(source) == "2 days and 4 hours"
        assert render("{{ has_value('sensor.uptime') }}") == "True"

    def test_door_notification(self):
        class FromState:
            last_changed = NOW - timedelta(minutes=4, seconds=10)

        source = (
            "The front door was open for "
            "{{ relative_time_plus(trigger.from_state.last_changed, parts=2) }}."
        )
        result = tpl(source, trigger={"from_state": FromState()})
        assert result == "The front door was open for 4 minutes and 10 seconds."

    def test_timer(self):
        finishes_at = (NOW + timedelta(hours=1, minutes=15, seconds=30)).isoformat()
        add_entity("timer.laundry", "active", finishes_at=finishes_at)
        source = (
            "{{ relative_time_plus(state_attr('timer.laundry', 'finishes_at'),"
            " parts=2, round_mode='ceil') }}"
        )
        assert tpl(source) == "1 hour and 16 minutes"

    def test_duration_sensor(self):
        add_entity(
            "sensor.dishwasher_remaining_time", "95", device_class="duration", unit_of_measurement="min"
        )
        source = "{{ relative_time_plus('sensor.dishwasher_remaining_time', parts=2) }}"
        assert tpl(source) == "1 hour and 35 minutes"

    def test_number_helper(self):
        add_entity("input_number.cooking_time", "90.0")
        source = (
            "{{ relative_time_plus(states('input_number.cooking_time'),"
            " duration=true, duration_unit='min', parts=2) }}"
        )
        assert tpl(source) == "1 hour and 30 minutes"

    def test_timedelta(self):
        source = "{{ relative_time_plus(timedelta(hours=26, minutes=3), parts=2, not_use='day') }}"
        assert tpl(source) == "26 hours and 3 minutes"

    def test_countdown(self):
        source = "{{ relative_time_plus('2024-03-15', time=false, parts=2, not_use='week') }}"
        assert tpl(source) == "2 months and 13 days"

    def test_fixed_format(self):
        end = (NOW + timedelta(hours=1, minutes=59, seconds=20)).isoformat()
        add_entity("sensor.washing_machine_end_time", end)
        source = (
            "{{ relative_time_plus('sensor.washing_machine_end_time', always_show='hour, minute',"
            " not_use='year, month, week, day, second, ms', round_mode='ceil') }}"
        )
        assert tpl(source) == "2 hours and 0 minutes"

    def test_dutch_abbreviated(self):
        add_entity("sensor.uptime", (NOW - timedelta(days=10, hours=2, minutes=7)).isoformat())
        source = "{{ relative_time_plus('sensor.uptime', parts=3, not_use='week, ms', abbr=true, language='nl') }}"
        assert tpl(source) == "10 dg, 2 u en 7 min"


# ---------------------------------------------------------------------------
# 6-time_split.md
# ---------------------------------------------------------------------------

class TestTimeSplit:
    def test_default(self):
        assert time_split(D17, now=NOW) == {
            "year": 0, "month": 0, "week": 2, "day": 3,
            "hour": 2, "minute": 35, "second": 12, "millisecond": 0,
        }

    def test_without_always_show(self):
        result = time_split(NOW - timedelta(days=17, hours=2), always_show=[], now=NOW)
        assert result == {"week": 2, "day": 3, "hour": 2}

    def test_error(self):
        assert time_split("not a date", now=NOW) == {"error": "Invalid date input"}

    def test_digital_clock(self):
        source = """
            {% set t = time_split('sensor.washing_machine_end_time', not_use='year, month, week, day, ms') %}
            {% if 'error' in t %}
              --:--:--
            {% else %}
              {{ '%02d:%02d:%02d' | format(t.hour, t.minute, t.second) }}
            {% endif %}"""
        assert tpl(source) == "--:--:--"
        end = (NOW + timedelta(hours=1, minutes=59, seconds=20)).isoformat()
        add_entity("sensor.washing_machine_end_time", end)
        assert tpl(source) == "01:59:20"


# ---------------------------------------------------------------------------
# llms.txt
# ---------------------------------------------------------------------------

def test_llms_txt_links_point_to_existing_files():
    root = DOCS.parent
    text = (root / "llms.txt").read_text(encoding="utf-8")
    prefix = "https://github.com/TheFes/relative-time-plus/blob/main/"
    links = re.findall(r"\]\((https?://[^)]+)\)", text)
    assert links
    for link in links:
        assert link.startswith(prefix), link
        assert (root / link[len(prefix):]).is_file(), link


# ---------------------------------------------------------------------------
# 3-language.md: relative option and instructions for contributors
# ---------------------------------------------------------------------------

def _language_doc() -> str:
    return (DOCS / "3-language.md").read_text(encoding="utf-8")


def _relative_rows():
    section = _language_doc().split("### `relative`", 1)[1].split("***", 1)[0]
    rows = re.findall(r"^\| `(\w+)` \| `(.+?)` \| `(.+?)` \|$", section, re.M)
    assert len(rows) >= 6
    return rows


@pytest.mark.parametrize(("language", "past", "future"), _relative_rows())
def test_relative_table(language, past, future):
    diff = timedelta(days=2, hours=1)
    assert rtp(NOW - diff, now=NOW, parts=2, relative=True, language=language) == past
    assert rtp(NOW + diff, now=NOW, parts=2, relative=True, language=language) == future


def test_relative_column_matches_macro():
    marked = set(re.findall(r"^\| [^|]+ \| `(\w+)` \| `.+?` \| [^|]+ \| ✓ \|$", _language_doc(), re.M))
    supported = {e["language"] for e in language_phrases() if "relative" in e["phrases"]}
    assert marked == supported - {"dk"}


def test_relative_values_table():
    diff = timedelta(days=2, hours=1)
    assert rtp(NOW - diff, now=NOW, parts=2) == "2 days and 1 hour"
    assert rtp(NOW + diff, now=NOW, parts=2, relative="auto") == "in 2 days and 1 hour"
    assert rtp(NOW + diff, now=NOW, parts=2, relative="past") == "2 days and 1 hour ago"
    assert rtp(NOW - diff, now=NOW, parts=2, relative="future") == "in 2 days and 1 hour"


def test_contributor_plural_table_matches_macro():
    from .test_languages import REQUIRED_FORMS

    rows = re.findall(r"^\| `(\w+)` \| (\d) \|", _language_doc(), re.M)
    assert {rule: int(n) for rule, n in rows} == REQUIRED_FORMS


@pytest.mark.parametrize(
    ("rule", "forms", "numbers"),
    [
        ("latvian", ["a", "one", "many", "zero"], {1: "one", 21: "one", 11: "many", 5: "many", 0: "zero"}),
        ("romanian", ["a", "one", "few", "other"], {1: "one", 0: "few", 19: "few", 101: "few", 20: "other"}),
        ("slovenian", ["a", "one", "two", "few", "other"], {101: "one", 2: "two", 4: "few", 5: "other"}),
        ("arabic", ["a", "zero", "one", "two", "few", "many", "other"],
         {0: "zero", 1: "one", 2: "two", 3: "few", 11: "many", 100: "other"}),
    ],
)
def test_contributor_plural_table_order(rule, forms, numbers):
    """The order of the forms in the contributor table is the order the macro uses."""
    source = (DOCS.parent / "relative_time_plus.jinja").read_text(encoding="utf-8")
    for number, expected in numbers.items():
        out = render(source + "{{- forms[_plural(n, rule)] -}}", now=NOW, forms=forms, n=number, rule=rule)
        assert out.strip() == expected, (rule, number)


def test_join_examples_in_contributor_docs():
    assert rtp(NOW - timedelta(days=2, hours=1), now=NOW, parts=2) == "2 days and 1 hour"
    assert rtp(NOW - timedelta(days=2, hours=1), now=NOW, parts=2, language="he") == "2 ימים ו-1 שעה"


def test_german_relative_example_in_contributor_docs():
    german = next(e for e in language_phrases() if e["language"] == "de")
    assert german["phrases"]["relative"]["phrases"] == {
        "year": ["J.", "Jahr", "Jahren"],
        "month": ["M.", "Monat", "Monaten"],
        "day": ["Tg.", "Tag", "Tagen"],
    }


def test_readme_relative_example():
    add_entity("sensor.last_boot", (NOW - timedelta(hours=5, minutes=12, seconds=8)).isoformat())
    assert tpl("{{ relative_time_plus('sensor.last_boot', parts=2, relative=true) }}") == (
        "5 hours and 12 minutes ago"
    )


def test_examples_ago_or_in_with_relative():
    add_entity("sensor.next_alarm", (NOW + timedelta(hours=7, minutes=30)).isoformat())
    assert tpl("{{ relative_time_plus('sensor.next_alarm', parts=2, relative=true) }}") == (
        "in 7 hours and 30 minutes"
    )
