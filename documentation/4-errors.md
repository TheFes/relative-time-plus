# 4. Errors and edge cases

The macro never stops your template with an error. When it can't produce a time, it returns a message as its output instead.

## Error messages

| Output | Cause | How to fix |
|---|---|---|
| `Invalid date input` (translated, e.g. `Ongeldige datum` in Dutch) | `input` or `compare_date` can't be converted to a date. For example the entity doesn't exist, its state is `unknown` or `unavailable`, or the string isn't a date | Check the entity ID and its state in **Developer tools → States**, or guard the template (see below) |
| `No time parts left to output` (always in English) | `not_use` excludes every unit | Remove at least one unit from `not_use` |

### Guarding against unavailable entities

Check the entity before calling the macro, so you can show your own text:

```jinja
{% from 'relative_time_plus.jinja' import relative_time_plus %}
{% if has_value('sensor.last_boot') %}
  {{ relative_time_plus('sensor.last_boot', parts=2) }}
{% else %}
  Unknown
{% endif %}
```

In a template sensor you can use an `availability` template instead, see [Examples](./5-examples.md#uptime-template-sensor).

## Edge cases

| Situation | Output |
|---|---|
| Both moments are the same | `0` followed by the smallest unit in use, e.g. `0 seconds` |
| The difference is smaller than the smallest unit in use | `0 minutes` with `not_use='sec, ms'`. With `round_mode='ceil'` it is `1 minute` |
| `input` is in the future | Same text as for the past, unless you use [`relative`](./3-language.md#relative) to add "in" or "ago" |
| An unknown `language` | English output, no error |
| An unknown unit name in `not_use` or `always_show` (like `'weeks'`) | Silently ignored |
| An unknown `duration_unit` | The number is read as seconds |
| A number without `duration=true` | Read as a UNIX timestamp, so `5025` becomes a moment in 1970 and the output is something like `54 years` |

### NAVIGATION
[PREVIOUS: LANGUAGE](./3-language.md) | [CONTENTS](./0-how-to.md#contents) | [NEXT: EXAMPLES](./5-examples.md)
