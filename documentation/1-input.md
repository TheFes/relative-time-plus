# 1. Input: what you can describe

These parameters decide *which two moments* the macro compares.

## PARAMETERS

### `input`

| | |
|---|---|
| **Type** | datetime, date, string, number, entity ID or timedelta |
| **Default** | none, this parameter is required |

The moment (or duration) you want to describe. It can be in the past or in the future. The macro accepts:

| You pass | Example | How it is used |
|---|---|---|
| A datetime | `states.light.office.last_changed`, `now() - timedelta(hours=3)` | Used as is |
| A date | `now().date()` | Midnight at the start of that day |
| A date or datetime string | `'2024-03-15'`, `'2024-03-15 18:30'`, `'2024-03-15T18:30:00+00:00'` | Converted with `as_datetime`. A string without a time zone is read as local time |
| A number | `1704196800` | A UNIX timestamp in seconds, unless `duration=true` (see [`duration`](#duration)) |
| An entity ID | `'sensor.last_boot'` | The state of the entity is used, see [Entity IDs](#entity-ids) below |
| A `timedelta` | `timedelta(hours=26, minutes=3)` | Treated as a duration. `duration` and `duration_unit` are not needed |

#### Entity IDs

When `input` is the entity ID of an existing entity, the macro reads its state for you, and adds some smart handling:

* **Duration sensors.** If the entity has `device_class: duration`, the state is treated as a duration, in the `unit_of_measurement` of the sensor. You don't need to set `duration` or `duration_unit`.
* **Time-only `input_datetime` helpers.** If an `input_datetime` has no date (only a time), the macro uses that time *today*.
* **Everything else** is read as a datetime string or timestamp, like a `timestamp` sensor (`sensor.last_boot`) or an `input_datetime` with a date.

If the entity does not exist, or its state is `unknown` or `unavailable`, the output is an [error message](./4-errors.md).

> [!NOTE]
> A number entity like `input_number.hours_since_lunch` has no duration device class. Add `duration=true` and the right `duration_unit`, otherwise its state is read as a timestamp.

***

### `compare_date`

| | |
|---|---|
| **Type** | datetime, date, string or number (timestamp) |
| **Default** | `now()` |

The moment to compare `input` with. Accepts the same values as `input`, **except** entity IDs, durations and `timedelta` objects. To compare with the state of an entity, pass its state: `compare_date=states('sensor.next_alarm')`.

```jinja
{{ relative_time_plus('2024-01-01', compare_date='2024-02-15', parts=2, not_use='week') }}
```
→ `1 month and 14 days`

***

### `time`

| | |
|---|---|
| **Type** | boolean |
| **Default** | `true` |

Set to `false` to compare calendar dates only, and ignore the time of day. Hours, minutes, seconds and milliseconds are then never shown. Useful for birthdays, holidays and other day-based countdowns.

With now being 2 January 12:00, and `input` 25 December 23:00:

| Call | Output | Why |
|---|---|---|
| `relative_time_plus(x, parts=2)` | `1 week` | 7 days and 13 hours have passed, the second part (days) is 0 |
| `relative_time_plus(x, parts=2, time=false)` | `1 week and 1 day` | 25 December to 2 January is 8 calendar days |

***

### `duration`

| | |
|---|---|
| **Type** | boolean |
| **Default** | `false` |

Set to `true` when `input` is a *length of time* (like `5025` seconds) instead of a moment. Use [`duration_unit`](#duration_unit) to set the unit of the number.

You don't need this for a `timedelta` input, or for an entity with `device_class: duration`. Those are detected automatically.

```jinja
{{ relative_time_plus(5025, duration=true, parts=3) }}
```
→ `1 hour, 23 minutes and 45 seconds`

***

### `duration_unit`

| | |
|---|---|
| **Type** | string |
| **Default** | `'s'` |
| **Accepts** | `'d'` (days), `'h'` (hours), `'min'` (minutes), `'s'` (seconds), `'ms'` (milliseconds), `'μs'` (microseconds) |

The unit of a numeric `input` when `duration=true`. An unknown unit is treated as seconds. For a duration sensor, the unit is taken from the sensor automatically.

```jinja
{{ relative_time_plus('input_number.hours_since_lunch', duration=true, duration_unit='h', parts=2) }}
```
→ `2 hours and 30 minutes` (with the helper set to `2.5`)

## Good to know

* **Time zones and daylight saving time are handled.** Both moments are converted to your local time zone, and the real elapsed time is used. Across a daylight saving time change, the difference between 00:00 and 12:00 is correctly 11 or 13 hours.
* **Years and months follow the calendar.** A month is not a fixed number of days: 15 January to 15 February is `1 month`, and so is 15 February to 15 March. A year counted from 29 February ends on 1 March (at midnight) in years without a leap day.

### NAVIGATION
[PREVIOUS: HOW TO USE](./0-how-to.md) | [CONTENTS](./0-how-to.md#contents) | [NEXT: OUTPUT](./2-output.md)
