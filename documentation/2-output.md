# 2. Output: choosing and rounding units

These parameters decide *which units* appear in the text, and how the last one is rounded.

The available units, from large to small, with the names you can use for them:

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

Use these exact names. Plural forms like `'weeks'` are not recognised and are silently ignored.

The examples on this page use a difference of **17 days, 2 hours, 35 minutes and 12 seconds**, unless stated otherwise.

## PARAMETERS

### `parts`

| | |
|---|---|
| **Type** | integer |
| **Default** | `1` |

The maximum number of units in the output. The macro starts at the largest unit that is not zero, and takes this number of consecutive units.

| Call | Output |
|---|---|
| `relative_time_plus(x)` | `2 weeks` |
| `relative_time_plus(x, parts=2)` | `2 weeks and 3 days` |
| `relative_time_plus(x, parts=4)` | `2 weeks, 3 days, 2 hours and 35 minutes` |
| `relative_time_plus(x, parts=10)` | `2 weeks, 3 days, 2 hours, 35 minutes and 12 seconds` |

> [!NOTE]
> Units that are zero still count as one of the `parts`, but are left out of the text. With a difference of 2 weeks and 3 hours, `parts=2` covers weeks and days. Days are zero, so the output is just `2 weeks`. Use `parts=3` to get `2 weeks and 3 hours`.

If [`always_show`](#always_show) has more units than `parts`, `parts` is raised to match.

***

### `not_use`

| | |
|---|---|
| **Type** | list, or a comma separated string |
| **Default** | `['millisecond']` |
| **Accepts** | any of the unit names above, like `['week', 'ms']` or `'wk, ms'` |

The units you never want to see. Their value is moved to the next smaller unit, so nothing gets lost: without weeks, 2 weeks and 3 days become 17 days.

| Call | Output |
|---|---|
| `relative_time_plus(x, parts=3, not_use='week')` | `17 days, 2 hours and 35 minutes` |
| `relative_time_plus(x, not_use='yr, mth, wk, day')` | `410 hours` |
| `relative_time_plus(x, parts=2, not_use=['week', 'day'])` | `410 hours and 35 minutes` |

> [!WARNING]
> Your list **replaces** the default `['millisecond']`. If you set `not_use='week'` and a high `parts`, milliseconds can show up in the output. Add `ms` to your list to prevent that: `not_use='week, ms'`.

***

### `always_show`

| | |
|---|---|
| **Type** | list, a comma separated string, or `'all'` |
| **Default** | `[]` |
| **Accepts** | any of the unit names above, or `'all'` for every unit |

Units that must be in the output, even when they are zero. Useful when you want a fixed format, like a countdown that always shows hours, minutes and seconds.

With a difference of exactly 3 hours:

| Call | Output |
|---|---|
| `relative_time_plus(x)` | `3 hours` |
| `relative_time_plus(x, always_show='hr, min, sec')` | `3 hours, 0 minutes and 0 seconds` |
| `relative_time_plus(x, always_show='all', not_use='yr, mth, wk, ms')` | `0 days, 3 hours, 0 minutes and 0 seconds` |
| `relative_time_plus(x, always_show='all')` | `0 years, 0 months, 0 weeks, 0 days, 3 hours, 0 minutes and 0 seconds` |

How it works together with the other parameters:

* `'all'` means all units that are not in `not_use`. With the default `not_use`, that is everything except milliseconds. If you set your own `not_use`, add `ms` to it to keep milliseconds out.
* The units in `always_show` count towards `parts`. If there are more of them than `parts`, `parts` is raised to match.
* If the units in `always_show` don't fit next to the other units, the other units make room. Their value moves to the next smaller unit. With 3 days, 2 hours and 3 minutes, `always_show='hr, min, sec'` and `parts=1` gives `74 hours, 3 minutes and 0 seconds`.

***

### `round_mode`

| | |
|---|---|
| **Type** | string |
| **Default** | `'floor'` |
| **Accepts** | `'floor'`, `'ceil'`, `'common'` |

How to round the last unit in the output, based on what is left after it:

| Value | Rounds | Example: 2 hours and 40 minutes, `parts=1` |
|---|---|---|
| `'floor'` | always down, the remainder is ignored | `2 hours` |
| `'common'` | to the nearest, half or more rounds up | `3 hours` |
| `'ceil'` | always up when there is any remainder | `3 hours` |

Rounding up carries over to larger units: 2 hours, 59 minutes and 40 seconds with `parts=2` and `round_mode='common'` gives `3 hours`.

For months and years, the remainder is compared with the real length of that month or year, not with a fixed number of days. 1 month and 15 days rounds up to `2 months` when the month in question has 30 days, but stays `1 month` when it has 31 days.

When `always_show` adds smaller units, rounding is applied to the last unit that is actually shown.

`'ceil'` is a good choice for countdowns, so that "1 minute" is shown until the moment is really there, instead of "0 minutes" for the last 59 seconds.

### NAVIGATION
[PREVIOUS: INPUT](./1-input.md) | [CONTENTS](./0-how-to.md#contents) | [NEXT: LANGUAGE](./3-language.md)
