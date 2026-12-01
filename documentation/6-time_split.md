# 6. Advanced: `time_split`

`relative_time_plus` uses a helper function called `time_split` to do the actual calculation. You can import it yourself if you want the numbers instead of a sentence, for example to build your own format.

```jinja
{% from 'relative_time_plus.jinja' import time_split %}
```

## Function signature

```text
time_split(
    input,                      # required
    parts=8,
    compare_date=now(),
    not_use=[],
    always_show=['all'],
    time=true,
    round_mode='floor',
    duration=false,
    duration_unit='s',
) -> dict
```

The parameters work the same as for `relative_time_plus` (see [Input](./1-input.md) and [Output](./2-output.md)), but with other defaults: all eight units are used and always returned, including milliseconds. `language` and `abbr` don't exist here, as there is no text.

> [!IMPORTANT]
> The order of the parameters is different from `relative_time_plus`. Always pass them by name.

## Return value

A dictionary with the full unit names as keys and whole numbers as values, from large to small:

```jinja
{{ time_split(now() - timedelta(days=17, hours=2, minutes=35, seconds=12)) }}
```
→ `{'year': 0, 'month': 0, 'week': 2, 'day': 3, 'hour': 2, 'minute': 35, 'second': 12, 'millisecond': 0}`

With `always_show=[]`, units that are zero are left out, just like in `relative_time_plus`:

```jinja
{{ time_split(now() - timedelta(days=17, hours=2), always_show=[]) }}
```
→ `{'week': 2, 'day': 3, 'hour': 2}`

On an error, the dictionary has a single `error` key, for example `{'error': 'Invalid date input'}`. Error messages from `time_split` are always in English.

## Example: a digital clock format

```jinja
{% from 'relative_time_plus.jinja' import time_split %}
{% set t = time_split('sensor.washing_machine_end_time', not_use='year, month, week, day, ms') %}
{% if 'error' in t %}
  --:--:--
{% else %}
  {{ '%02d:%02d:%02d' | format(t.hour, t.minute, t.second) }}
{% endif %}
```
→ `01:59:20`

### NAVIGATION
[PREVIOUS: EXAMPLES](./5-examples.md) | [CONTENTS](./0-how-to.md#contents) | [LLM REFERENCE](./llm-reference.md)
