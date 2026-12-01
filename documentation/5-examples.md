# 5. Examples

Ready-to-use examples. Replace the entity IDs with your own. Every example starts with the import line, which is needed in each template that uses the macro.

* [Ago or in](#ago-or-in)
* [How long has something been on?](#how-long-has-something-been-on)
* [Uptime template sensor](#uptime-template-sensor)
* [Notification with the time a door was open](#notification-with-the-time-a-door-was-open)
* [Time left on a timer](#time-left-on-a-timer)
* [Duration sensors and number helpers](#duration-sensors-and-number-helpers)
* [Countdown to a date](#countdown-to-a-date)
* [Fixed format: hours and minutes](#fixed-format-hours-and-minutes)
* [Short output in another language](#short-output-in-another-language)

***

## Ago or in

Use `relative=true`, and the macro adds "in" or "ago" for you:

```jinja
{% from 'relative_time_plus.jinja' import relative_time_plus %}
{{ relative_time_plus('sensor.next_alarm', parts=2, relative=true) }}
```
→ `in 7 hours and 30 minutes`

For a language without [relative phrases](./3-language.md#relative), or when you want other words, compare with `now()` yourself:

```jinja
{% from 'relative_time_plus.jinja' import relative_time_plus %}
{% set moment = states('sensor.next_alarm') | as_datetime %}
{% if moment > now() %}
  in {{ relative_time_plus(moment, parts=2) }}
{% else %}
  {{ relative_time_plus(moment, parts=2) }} ago
{% endif %}
```
→ `in 7 hours and 30 minutes`

***

## How long has something been on?

`last_changed` is the moment the state of an entity last changed. Use it in a Markdown card:

```jinja
{% from 'relative_time_plus.jinja' import relative_time_plus %}
The office light has been {{ states('light.office') }} for {{ relative_time_plus(states.light.office.last_changed, parts=2) }}.
```
→ `The office light has been on for 3 hours and 1 minute.`

A list of all lights that are on:

```jinja
{% from 'relative_time_plus.jinja' import relative_time_plus %}
{% for light in states.light | selectattr('state', 'eq', 'on') %}
- {{ light.name }}: {{ relative_time_plus(light.last_changed, parts=2) }}
{% endfor %}
```
→
```text
- Kitchen: 25 minutes
- Office: 3 hours and 1 minute
```

***

## Uptime template sensor

Create a sensor that shows how long Home Assistant has been running, using a `timestamp` sensor like the one from the [Uptime integration](https://www.home-assistant.io/integrations/uptime/). Add this to `configuration.yaml`:

```yaml
template:
  - sensor:
      - name: "Home Assistant uptime"
        state: >
          {% from 'relative_time_plus.jinja' import relative_time_plus %}
          {{ relative_time_plus('sensor.uptime', parts=2, not_use='week, second, ms') }}
        availability: "{{ has_value('sensor.uptime') }}"
```
→ `2 days and 4 hours`

The `availability` template makes the sensor `unavailable` instead of showing an error message when the source sensor has no value.

***

## Notification with the time a door was open

An automation that tells you how long the front door was open, once it closes. The `trigger` variable holds the state from before the change, so `trigger.from_state.last_changed` is the moment the door opened.

```yaml
triggers:
  - trigger: state
    entity_id: binary_sensor.front_door
    from: "on"
    to: "off"
actions:
  - action: notify.notify
    data:
      message: >
        {% from 'relative_time_plus.jinja' import relative_time_plus %}
        The front door was open for {{ relative_time_plus(trigger.from_state.last_changed, parts=2) }}.
```
→ `The front door was open for 4 minutes and 10 seconds.`

***

## Time left on a timer

A running `timer` helper has a `finishes_at` attribute. `round_mode='ceil'` makes sure the last minute shows as `1 minute` instead of `0 minutes`.

```jinja
{% from 'relative_time_plus.jinja' import relative_time_plus %}
{{ relative_time_plus(state_attr('timer.laundry', 'finishes_at'), parts=2, round_mode='ceil') }}
```
→ `1 hour and 16 minutes` (with 1 hour, 15 minutes and 30 seconds left)

***

## Duration sensors and number helpers

A sensor with `device_class: duration` (like the remaining time of many appliances) is detected automatically, including its unit:

```jinja
{% from 'relative_time_plus.jinja' import relative_time_plus %}
{{ relative_time_plus('sensor.dishwasher_remaining_time', parts=2) }}
```
→ `1 hour and 35 minutes` (with the sensor at `95` minutes)

Other numbers need `duration=true` and the right `duration_unit`:

```jinja
{% from 'relative_time_plus.jinja' import relative_time_plus %}
{{ relative_time_plus(states('input_number.cooking_time'), duration=true, duration_unit='min', parts=2) }}
```
→ `1 hour and 30 minutes` (with the helper at `90`)

A `timedelta` works too, without any extra settings:

```jinja
{% from 'relative_time_plus.jinja' import relative_time_plus %}
{{ relative_time_plus(timedelta(hours=26, minutes=3), parts=2, not_use='day') }}
```
→ `26 hours and 3 minutes`

***

## Countdown to a date

For day-based countdowns, use `time=false` so the time of day doesn't matter. Leaving out weeks gives the more natural "months and days":

```jinja
{% from 'relative_time_plus.jinja' import relative_time_plus %}
{{ relative_time_plus('2024-03-15', time=false, parts=2, not_use='week') }}
```
→ `2 months and 13 days` (on 2 January 2024)

Use `states('input_datetime.holiday')` instead of the date string to take the date from a helper.

***

## Fixed format: hours and minutes

Always show hours and minutes, and roll days into the hours. `parts` is raised automatically to the number of units in `always_show`.

```jinja
{% from 'relative_time_plus.jinja' import relative_time_plus %}
{{ relative_time_plus('sensor.washing_machine_end_time', always_show='hour, minute', not_use='year, month, week, day, second, ms', round_mode='ceil') }}
```
→ `2 hours and 0 minutes` (with 1 hour, 59 minutes and 20 seconds left)

***

## Short output in another language

```jinja
{% from 'relative_time_plus.jinja' import relative_time_plus %}
{{ relative_time_plus('sensor.uptime', parts=3, not_use='week, ms', abbr=true, language='nl') }}
```
→ `10 dg, 2 u en 7 min`

### NAVIGATION
[PREVIOUS: ERRORS](./4-errors.md) | [CONTENTS](./0-how-to.md#contents) | [NEXT: TIME_SPLIT](./6-time_split.md)
