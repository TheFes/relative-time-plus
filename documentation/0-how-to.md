# How to use this macro

Relative Time Plus describes the difference between two moments as readable text, like `2 weeks, 3 days and 2 hours`. By default it compares the moment you give it with the current time.

## Importing the macro

Every template that uses the macro must import it first:

```jinja
{% from 'relative_time_plus.jinja' import relative_time_plus %}
```

You can use the macro everywhere Home Assistant accepts a template: template sensors, automations, scripts, notifications and dashboard cards like the Markdown card.

## Function signature

```text
relative_time_plus(
    input,                      # required
    parts=1,
    abbr=false,
    language='en',
    compare_date=now(),
    not_use=['millisecond'],
    always_show=[],
    time=true,
    round_mode='floor',
    duration=false,
    duration_unit='s',
    relative=false,
) -> string
```

The macro returns a string. When something goes wrong, the string is an error message instead of a time, see [Errors and edge cases](./4-errors.md).

> [!IMPORTANT]
> Pass every optional parameter **by name**, like `relative_time_plus(x, parts=2, language='nl')`. Only `input` and `parts` are safe to pass by position. The other parameters are not in a logical order, and the helper function [`time_split`](./6-time_split.md) uses a different order.

## How the output is built

The macro follows these steps:

1. It works out the two moments: the `input` and the `compare_date` (by default: now). Which one is earlier does not matter.
2. It splits the difference into units, from large to small: years, months, weeks, days, hours, minutes, seconds and milliseconds. Units in `not_use` are skipped, and their value moves to the next smaller unit.
3. It starts at the largest unit that is not zero, and takes up to `parts` units from there. Units that are zero are left out of the text, unless they are in `always_show`.
4. It rounds the last unit using `round_mode`.
5. It writes the result in the chosen `language`, joining the last two parts with the local word for "and".
6. If `relative` is set, it adds "in ..." or "... ago" in that language.

For example, a difference of 17 days, 2 hours and 35 minutes:

| Call | Output |
|---|---|
| `relative_time_plus(x)` | `2 weeks` |
| `relative_time_plus(x, parts=3)` | `2 weeks, 3 days and 2 hours` |
| `relative_time_plus(x, parts=3, not_use='week')` | `17 days, 2 hours and 35 minutes` |
| `relative_time_plus(x, parts=3, abbr=true)` | `2 wk, 3 day and 2 hr` |
| `relative_time_plus(x, parts=3, language='nl')` | `2 weken, 3 dagen en 2 uur` |

## Things to know

* **No "ago" or "in" by default.** The output is the same for a moment in the past or in the future. Add [`relative=true`](./3-language.md#relative) to get "in ..." or "... ago".
* **Updates once per minute.** Templates that use `now()` (which the macro does by default) are updated at the start of every minute, and whenever an entity used in the template changes. Showing seconds in a dashboard will therefore not count up every second.
* **Parts are consecutive.** `parts=2` means "the largest unit and the one right after it". If that second unit is zero, it is dropped, so you may get fewer parts than you asked for. With 2 weeks and 3 hours, `parts=2` gives `2 weeks`, and `parts=3` gives `2 weeks and 3 hours`.

## Contents

1. [Input: what you can describe](./1-input.md) — `input`, `compare_date`, `time`, `duration`, `duration_unit`
2. [Output: choosing and rounding units](./2-output.md) — `parts`, `not_use`, `always_show`, `round_mode`
3. [Language, abbreviations and relative output](./3-language.md) — `language`, `abbr`, `relative`
4. [Errors and edge cases](./4-errors.md)
5. [Examples](./5-examples.md)
6. [Advanced: `time_split`](./6-time_split.md)

A compact version of all of this, meant for AI assistants, is in the [LLM reference](./llm-reference.md).

### NAVIGATION
[README](../README.md) | [NEXT: INPUT](./1-input.md)
