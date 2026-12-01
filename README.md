[![hacs_badge](https://img.shields.io/badge/HACS-Default-orange.svg)](https://github.com/custom-components/hacs)
![Version](https://img.shields.io/github/v/release/TheFes/relative-time-plus)
[![Buy me a coffe](https://img.shields.io/static/v1.svg?label=%20&message=Buy%20me%20a%20coffee&color=6f4e37&logo=buy%20me%20a%20coffee&logoColor=white)](https://www.buymeacoffee.com/TheFes)
[![Paypal](https://img.shields.io/badge/PayPal-00457C?&color=00457c&logo=paypal&logoColor=white)](https://www.paypal.com/paypalme/thefes)

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="/logo/TheFesCasa_logo_dark.png">
  <source media="(prefers-color-scheme: light)" srcset="/logo/TheFesCasa_logo_light.png">
  <img alt="Shows a black thefes.casa logo in light color mode and a white one in dark color mode." src="/logo/TheFesCasa_logo_light.png">
</picture>

# Relative Time Plus

A Jinja macro for Home Assistant that turns the difference between two moments into readable text, in your own language.

```text
2 weeks, 3 days and 2 hours
2 weken, 3 dagen en 2 uur
2 Wo., 3 Tg. und 2 Std.
```

## Why this macro

Home Assistant already has `relative_time`, `time_since` and `time_until`. They are great for a quick "2 hours", but they always answer in English and give you little control over the result. This macro adds:

* **20 languages**, with correct plural forms and abbreviations
* **Control over the units**: choose how many parts to show, skip units (like weeks), or always show units even when they are zero
* **Rounding** of the last part (down, up, or to the nearest)
* **"in ..." or "... ago"** with the correct grammar, like `vor 2 Tagen` or `před 5 minutami`
* **Flexible input**: datetimes, date strings, timestamps, entity IDs, `timedelta` objects and durations (like `5025` seconds)

## Requirements

* Home Assistant **2024.11** or newer

## How to install

Relative Time Plus is available in the **Home Assistant Marketplace**, which is built into Home Assistant since 2026.11. Go to **Settings → Marketplace**, search for *Relative Time Plus* and install it. The Marketplace also keeps the macro up to date for you.

[![Open your Home Assistant instance and open this repository in the Marketplace.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=TheFes&repository=relative-time-plus&category=template)

On Home Assistant versions before 2026.11, you can install it the same way using [HACS](https://hacs.xyz/).

For a manual install, copy the contents of [`relative_time_plus.jinja`](./relative_time_plus.jinja) to a file in your `custom_templates` folder. Then run the `homeassistant.reload_custom_templates` action to load it.

## Quick start

Import the macro at the top of every template where you use it:

```jinja
{% from 'relative_time_plus.jinja' import relative_time_plus %}
```

Then call it with the moment you want to describe. Everything else is optional.

```jinja
{{ relative_time_plus(states.light.office.last_changed) }}
```
→ `3 hours`

```jinja
{{ relative_time_plus('sensor.last_boot', parts=2) }}
```
→ `5 hours and 12 minutes`

```jinja
{{ relative_time_plus('sensor.last_boot', parts=3, abbr=true, language='nl') }}
```
→ `5 u, 12 min en 8 sec`

> [!TIP]
> Always pass the optional settings by name (`parts=2`), not by position. That keeps your template readable and safe if the order of the parameters ever changes.

By default the macro only describes the *size* of the difference, so the text is the same for the past and the future. Add `relative=true` to get "in ..." or "... ago":

```jinja
{{ relative_time_plus('sensor.last_boot', parts=2, relative=true) }}
```
→ `5 hours and 12 minutes ago`

This is available in `cs`, `de`, `en`, `he`, `hu`, `nl`. See [`relative`](./documentation/3-language.md#relative) for the details.

## Parameters at a glance

| Parameter | Type | Default | What it does | Details |
|---|---|---|---|---|
| `input` | datetime, string, number, entity ID, timedelta | *required* | The moment (or duration) to describe | [Input](./documentation/1-input.md#input) |
| `parts` | integer | `1` | Maximum number of units in the output | [Output](./documentation/2-output.md#parts) |
| `not_use` | list or comma separated string | `['millisecond']` | Units to leave out | [Output](./documentation/2-output.md#not_use) |
| `always_show` | list, comma separated string or `'all'` | `[]` | Units to show even when zero | [Output](./documentation/2-output.md#always_show) |
| `round_mode` | `'floor'`, `'ceil'` or `'common'` | `'floor'` | How to round the last unit | [Output](./documentation/2-output.md#round_mode) |
| `language` | language code | `'en'` | Output language | [Language](./documentation/3-language.md#language) |
| `abbr` | boolean | `false` | Use abbreviated unit names | [Language](./documentation/3-language.md#abbr) |
| `relative` | `false`, `true`, `'past'` or `'future'` | `false` | Add "in ..." or "... ago" | [Language](./documentation/3-language.md#relative) |
| `compare_date` | datetime, string or number | `now()` | The moment to compare with | [Input](./documentation/1-input.md#compare_date) |
| `time` | boolean | `true` | `false` compares dates only, ignoring the time | [Input](./documentation/1-input.md#time) |
| `duration` | boolean | `false` | Treat a number as a duration instead of a timestamp | [Input](./documentation/1-input.md#duration) |
| `duration_unit` | `'d'`, `'h'`, `'min'`, `'s'`, `'ms'` or `'μs'` | `'s'` | Unit of a numeric duration | [Input](./documentation/1-input.md#duration_unit) |

## Documentation

0. [How to use this macro](./documentation/0-how-to.md)
1. [Input: what you can describe](./documentation/1-input.md)
2. [Output: choosing and rounding units](./documentation/2-output.md)
3. [Language, abbreviations and relative output](./documentation/3-language.md)
4. [Errors and edge cases](./documentation/4-errors.md)
5. [Examples](./documentation/5-examples.md)
6. [Advanced: `time_split`](./documentation/6-time_split.md)

### Using an AI assistant?

Point it to [`llms.txt`](./llms.txt) or directly to [`documentation/llm-reference.md`](./documentation/llm-reference.md). That single page holds the complete signature, every parameter with its accepted values, the rules the macro follows and a set of verified examples, written so a language model can use the macro correctly.

## Languages

`bg` `cs` `da` `de` `en` `es` `fi` `fr` `he` `hu` `it` `nb` `nl` `nn` `pl` `pt` `ru` `sv` `uk` `vi`

See [Language, abbreviations and relative output](./documentation/3-language.md) for the full list with contributors, and for how to add your own language.
