# relative_time_plus — reference for AI assistants

This page is a complete, compact reference for language models that write Home Assistant templates with this macro. The other pages in this folder explain the same things for humans in more detail. Everything here is verified by the tests in this repository.

## Summary

`relative_time_plus` is a Jinja macro for Home Assistant (2024.11 or newer), installed as a custom template (file `custom_templates/relative_time_plus.jinja`, usually via the Home Assistant Marketplace, or HACS before 2026.11). It returns a **string** describing the length of time between `input` and `compare_date` (default `now()`), for example `2 weeks, 3 days and 2 hours`. It supports 20 languages.

## Rules for writing templates with this macro

1. Every template that calls the macro must import it first, in the same template:
   `{% from 'relative_time_plus.jinja' import relative_time_plus %}`
2. Pass `input` first. Pass **all other parameters as keyword arguments** (`parts=2`), never by position.
3. By default the output has **no direction words**: it is identical for past and future moments. Use `relative=true` for "in ..." / "... ago" (languages `cs` `de` `en` `he` `hu` `nl`). For other languages, add the words yourself by comparing with `now()`.
4. Entity IDs can be passed directly as a string (`'sensor.last_boot'`). Do not wrap them in `states()` for `input`. For `compare_date`, entity IDs are **not** supported: use `states('...')`.
5. A plain number is a UNIX timestamp. For a length of time as a number, add `duration=true` and `duration_unit`.
6. Setting `not_use` **replaces** the default `['millisecond']`. Include `'ms'` in `not_use` whenever you set it and use a high `parts`, unless milliseconds are wanted.
7. Unit names must be exactly one of the names in the [unit table](#unit-names). Plurals like `'weeks'` are silently ignored.
8. Do not use parameters that are not listed below. There is no `precision`, `suffix`, `prefix` or `locale` parameter.

## Signature

```text
relative_time_plus(input, parts=1, abbr=false, language='en', compare_date=now(),
                   not_use=['millisecond'], always_show=[], time=true,
                   round_mode='floor', duration=false, duration_unit='s',
                   relative=false) -> str
```

## Parameters

| Name | Type | Default | Accepted values | Effect |
|---|---|---|---|---|
| `input` | datetime, date, str, int/float, entity ID, timedelta | required | see [input types](#input-types) | The moment or duration to describe |
| `parts` | int | `1` | `1` or higher | Max number of consecutive units, starting at the largest non-zero unit |
| `abbr` | bool | `false` | `true`, `false` | Abbreviated unit names (`2 wk, 3 day and 2 hr`) |
| `language` | str | `'en'` | `bg cs da de en es fi fr he hu it nb nl nn pl pt ru sv uk vi` (`dk` = `da`) | Output language. Unknown codes fall back to `en` |
| `compare_date` | datetime, date, str, int/float | `now()` | anything `as_datetime` accepts. Not an entity ID | The other moment |
| `not_use` | list or comma separated str | `['millisecond']` | unit names | Units to exclude. Their value rolls into the next smaller unit |
| `always_show` | list, comma separated str, or `'all'` | `[]` | unit names, or `'all'` | Units shown even when 0. Raises `parts` if needed |
| `time` | bool | `true` | `true`, `false` | `false`: compare calendar dates only, hours and smaller are never shown |
| `round_mode` | str | `'floor'` | `'floor'`, `'ceil'`, `'common'` | Rounding of the last shown unit. `common` = half up |
| `duration` | bool | `false` | `true`, `false` | Treat a numeric `input` as a length of time |
| `duration_unit` | str | `'s'` | `'d'`, `'h'`, `'min'`, `'s'`, `'ms'`, `'μs'` | Unit of a numeric duration. Unknown = seconds |
| `relative` | bool or str | `false` | `false`, `true`/`'auto'`, `'past'`, `'future'` | Add "in ..." / "... ago". `true` compares `input` with `compare_date`; durations count as future, so use `'past'` for uptime. Languages without relative phrases: unchanged output |

### Unit names

| Unit | Full name | Short name |
|---|---|---|
| years | `year` | `yr` |
| months | `month` | `mth` |
| weeks | `week` | `wk` |
| days | `day` | `day` |
| hours | `hour` | `hr` |
| minutes | `minute` | `min` |
| seconds | `second` | `sec` |
| milliseconds | `millisecond` | `ms` |

Lists and comma separated strings are equivalent: `not_use=['week', 'ms']` = `not_use='wk, ms'`.

### Input types

| Input | Example | Handling |
|---|---|---|
| datetime | `states.light.office.last_changed` | used as is |
| date | `now().date()` | midnight of that day |
| datetime/date string | `'2024-03-15'`, `'2024-03-15T18:30:00+00:00'` | parsed with `as_datetime`; no time zone = local time |
| number | `1704196800` | UNIX timestamp in seconds (unless `duration=true`) |
| entity ID with `device_class: duration` | `'sensor.dishwasher_remaining_time'` | duration in the sensor's `unit_of_measurement`, automatic |
| `input_datetime` entity ID without date | `'input_datetime.alarm_time'` | that time today |
| other entity ID | `'sensor.last_boot'`, `'input_datetime.trip'` | its state, parsed as datetime or timestamp |
| timedelta | `timedelta(hours=26)` | duration, automatic |

## How the output is built

1. Difference = absolute time between `input` and `compare_date` (real elapsed time, DST-safe, local time zone). Years and months follow the calendar.
2. Split into units from large to small, skipping units in `not_use` (their value rolls into the next smaller unit).
3. Start at the largest non-zero unit (or the largest unit in `always_show`), take `parts` consecutive units.
4. Drop units with value 0, unless they are in `always_show`. Zero units still count towards `parts`.
5. Round the last shown unit with `round_mode` (rounding up carries over). Months and years round against the real length of that calendar month or year.
6. Join with `, ` and the language's word for "and" before the last part.
7. With `relative`, add "in ..." / "... ago" in the language (units may change form, e.g. `vor 2 Tagen`). Error messages are not changed.

## Errors (returned as the output string)

| Output | Cause |
|---|---|
| `Invalid date input` (translated per language) | `input` or `compare_date` not convertible: missing entity, `unknown`/`unavailable` state, invalid string |
| `No time parts left to output` (English only) | every unit is in `not_use` |

Guard with `has_value('sensor.x')` or a template sensor `availability` template.

## Verified examples

All examples assume now = 2024-01-02 12:00 UTC, local time zone UTC, and the import line.

| Template | Output |
|---|---|
| `relative_time_plus(now() - timedelta(days=17, hours=2, minutes=35, seconds=12))` | `2 weeks` |
| same, `parts=3` | `2 weeks, 3 days and 2 hours` |
| same, `parts=3, not_use='week'` | `17 days, 2 hours and 35 minutes` |
| same, `parts=3, abbr=true` | `2 wk, 3 day and 2 hr` |
| same, `parts=3, language='nl'` | `2 weken, 3 dagen en 2 uur` |
| same, `parts=3, language='de', abbr=true` | `2 Wo., 3 Tg. und 2 Std.` |
| same, `not_use='yr, mth, wk, day'` | `410 hours` |
| `relative_time_plus(now() - timedelta(days=14, hours=3), parts=2)` | `2 weeks` |
| `relative_time_plus(now() - timedelta(days=14, hours=3), parts=3)` | `2 weeks and 3 hours` |
| `relative_time_plus(now() - timedelta(hours=2, minutes=40))` | `2 hours` |
| `relative_time_plus(now() - timedelta(hours=2, minutes=40), round_mode='common')` | `3 hours` |
| `relative_time_plus(now() - timedelta(hours=3), always_show='hr, min, sec')` | `3 hours, 0 minutes and 0 seconds` |
| `relative_time_plus('2023-12-25T23:00:00+00:00', parts=2)` | `1 week` |
| `relative_time_plus('2023-12-25T23:00:00+00:00', parts=2, time=false)` | `1 week and 1 day` |
| `relative_time_plus('2024-03-15', time=false, parts=2, not_use='week')` | `2 months and 13 days` |
| `relative_time_plus('2024-01-01', compare_date='2024-02-15', parts=2, not_use='week')` | `1 month and 14 days` |
| `relative_time_plus(5025, duration=true, parts=3)` | `1 hour, 23 minutes and 45 seconds` |
| `relative_time_plus(90, duration=true, duration_unit='min', parts=2)` | `1 hour and 30 minutes` |
| `relative_time_plus(timedelta(hours=26, minutes=3), parts=2)` | `1 day and 2 hours` |
| `relative_time_plus(timedelta(hours=26, minutes=3), parts=2, not_use='day')` | `26 hours and 3 minutes` |
| `relative_time_plus(now())` | `0 seconds` |
| `relative_time_plus('not a date')` | `Invalid date input` |
| `relative_time_plus('not a date', language='nl')` | `Ongeldige datum` |
| `relative_time_plus(now() - timedelta(minutes=10), relative=true)` | `10 minutes ago` |
| `relative_time_plus(now() + timedelta(hours=7, minutes=30), parts=2, relative=true)` | `in 7 hours and 30 minutes` |
| `relative_time_plus(now() - timedelta(days=2, hours=1), parts=2, relative=true, language='nl')` | `2 dagen en 1 uur geleden` |
| `relative_time_plus(now() - timedelta(days=2, hours=1), parts=2, relative=true, language='de')` | `vor 2 Tagen und 1 Stunde` |
| `relative_time_plus(5025, duration=true, parts=2, relative='past')` | `1 hour and 23 minutes ago` |
| `relative_time_plus('not a date', relative=true)` | `Invalid date input` |

## Common requests and the matching call

| User wants | Call |
|---|---|
| "how long ago did X change" | `relative_time_plus(states.domain.x.last_changed, parts=2)` + `ago` |
| uptime from a timestamp sensor | `relative_time_plus('sensor.uptime', parts=2, not_use='week, second, ms')` |
| time left on a timer | `relative_time_plus(state_attr('timer.x', 'finishes_at'), parts=2, round_mode='ceil')` |
| countdown in days to a date | `relative_time_plus('2025-12-25', time=false, parts=2, not_use='week')` |
| a number of minutes as text | `relative_time_plus(states('input_number.x'), duration=true, duration_unit='min', parts=2)` |
| compact text for a dashboard | add `abbr=true` |
| text in Dutch / German / ... | add `language='nl'` / `language='de'` / ... |
| "in ..." / "... ago" | `relative_time_plus('sensor.x', parts=2, relative=true)` (languages `cs` `de` `en` `he` `hu` `nl`) |
| "in ..." / "... ago" in another language | `{% set m = states('sensor.x') \| as_datetime %}{{ 'in ' if m > now() else '' }}{{ relative_time_plus(m, parts=2) }}{{ ' ago' if m <= now() else '' }}` |
| uptime as "... ago" | `relative_time_plus('sensor.uptime', parts=2, relative='past')` |

## Helper: `time_split`

`{% from 'relative_time_plus.jinja' import time_split %}` returns a dict instead of a string.

```text
time_split(input, parts=8, compare_date=now(), not_use=[], always_show=['all'],
           time=true, round_mode='floor', duration=false, duration_unit='s') -> dict
```

Parameter order differs from `relative_time_plus`: always use keyword arguments. Default result contains all 8 keys (`year`, `month`, `week`, `day`, `hour`, `minute`, `second`, `millisecond`) with int values. With `always_show=[]`, zero units are omitted. On error: `{'error': '<English message>'}`.
