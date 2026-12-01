"""Pytest harness rendering relative_time_plus.jinja outside Home Assistant.

Stubs every Home Assistant template extension the macro uses, mirroring the
behaviour of homeassistant/helpers/template.py:
  - globals: now(), utcnow(), today_at(), timedelta(), states / states() /
    states.<domain>.<object_id>, state_attr(), is_state_attr(), has_value(), iif()
  - filters: as_datetime, as_local, as_function, has_value, is_number, typeof,
    bool, round (HA's forgiving_round, which returns an int for precision 0)
  - tests:   datetime, list, match
  - jinja2 extensions: do, loopcontrols ({% break %})

Time is deterministic: tests set the stubbed "now" with the `ha_time` fixture
(or call_macro's `now=` argument). The Home Assistant "local" timezone is UTC
by default and can be changed with the `local_tz` fixture, e.g. to
Europe/Amsterdam for daylight saving time tests.
"""
from __future__ import annotations

import math
import re
from dataclasses import dataclass, field
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

import jinja2
import pytest

ROOT = Path(__file__).resolve().parent.parent
MACRO_FILE = "relative_time_plus.jinja"

# ---------------------------------------------------------------------------
# clock and timezone
# ---------------------------------------------------------------------------

_CTX: dict = {
    "tz": timezone.utc,
    "now": datetime(2024, 1, 2, 12, 0, 0, tzinfo=timezone.utc),
}


def set_now(dt: datetime) -> None:
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=_CTX["tz"])
    _CTX["now"] = dt


def set_tz(tz) -> None:
    _CTX["tz"] = ZoneInfo(tz) if isinstance(tz, str) else tz


@pytest.fixture(autouse=True)
def _reset_context():
    """Every test starts with UTC as local timezone and no entities."""
    set_tz(timezone.utc)
    set_now(datetime(2024, 1, 2, 12, 0, 0, tzinfo=timezone.utc))
    STATES.clear()
    yield


@pytest.fixture()
def ha_time():
    """Fixture returning a setter for the stubbed current time."""
    return set_now


@pytest.fixture()
def local_tz():
    """Fixture returning a setter for the Home Assistant local timezone."""
    return set_tz


def _now() -> datetime:
    return _CTX["now"].astimezone(_CTX["tz"])


def _utcnow() -> datetime:
    return _CTX["now"].astimezone(timezone.utc)


def _today_at(value: str = "00:00") -> datetime:
    parts = [int(p) for p in str(value).split(":")]
    parts += [0] * (3 - len(parts))
    return _now().replace(
        hour=parts[0], minute=parts[1], second=parts[2], microsecond=0
    )


# ---------------------------------------------------------------------------
# conversion filters (see homeassistant.util.dt and helpers.template)
# ---------------------------------------------------------------------------

_SENTINEL = object()


def _parse_datetime(value: str) -> datetime | None:
    try:
        return datetime.fromisoformat(value.strip().replace("Z", "+00:00"))
    except ValueError:
        return None


def _as_datetime(value, default=_SENTINEL):
    """HA as_datetime: datetimes pass through, dates get midnight,
    numbers are UTC timestamps, strings are parsed (naive stays naive)."""
    if type(value) is datetime:
        return value
    if isinstance(value, date):
        return datetime.combine(value, datetime.min.time())
    try:
        return datetime.fromtimestamp(float(value), tz=timezone.utc)
    except (ValueError, TypeError):
        result = _parse_datetime(value) if isinstance(value, str) else None
        if result is None:
            if default is _SENTINEL:
                raise ValueError(f"as_datetime got invalid input {value!r}")
            return default
        return result


def _as_local(value: datetime) -> datetime:
    """HA dt_util.as_local: naive datetimes are assumed to be local time."""
    tz = _CTX["tz"]
    if value.tzinfo is None:
        value = value.replace(tzinfo=tz)
    return value.astimezone(tz)


def _is_number(value) -> bool:
    try:
        fvalue = float(value)
    except (ValueError, TypeError):
        return False
    return not (math.isnan(fvalue) or math.isinf(fvalue))


def _ha_bool(value, default=_SENTINEL):
    if isinstance(value, bool):
        return value
    if isinstance(value, (int, float)):
        return value != 0
    if isinstance(value, str):
        v = value.lower().strip()
        if v in ("1", "true", "yes", "on", "enable"):
            return True
        if v in ("0", "false", "no", "off", "disable"):
            return False
    if default is _SENTINEL:
        raise ValueError(f"bool got invalid input {value!r}")
    return default


def _ha_round(value, precision=0, method="common", default=_SENTINEL):
    """HA forgiving_round: returns an int when precision is 0."""
    try:
        multiplier = float(10**precision)
        if method == "ceil":
            value = math.ceil(float(value) * multiplier) / multiplier
        elif method == "floor":
            value = math.floor(float(value) * multiplier) / multiplier
        elif method == "half":
            value = round(float(value) * 2) / 2
        else:
            value = round(float(value), precision)
        return int(value) if precision == 0 else value
    except (ValueError, TypeError):
        if default is _SENTINEL:
            raise
        return default


def _iif(condition, if_true=True, if_false=False, if_none=_SENTINEL):
    if condition is None and if_none is not _SENTINEL:
        return if_none
    return if_true if condition else if_false


def _match(value, pattern) -> bool:
    return re.match(str(pattern), str(value)) is not None


def _as_function(macro):
    """HA as_function: run the macro, return what it passed to returns()."""

    def wrapper(*args, **kwargs):
        result = {"value": None}

        def returns(value):
            result["value"] = value
            return value

        macro(*args, returns=returns, **kwargs)
        return result["value"]

    return wrapper


# ---------------------------------------------------------------------------
# entity stubs
# ---------------------------------------------------------------------------

@dataclass
class State:
    entity_id: str
    state: str
    attributes: dict = field(default_factory=dict)
    last_changed: datetime | None = None

    @property
    def name(self) -> str:
        return self.attributes.get("friendly_name", self.entity_id)


STATES: dict[str, State] = {}


def add_entity(entity_id: str, state, last_changed: datetime | None = None, **attributes) -> None:
    """Register a stub entity for states(), state_attr() and friends."""
    STATES[entity_id] = State(entity_id, str(state), attributes, last_changed)


class _Domain:
    """`states.light`: iterable over a domain, `states.light.office` gives a State."""

    def __init__(self, domain: str):
        self._prefix = domain + "."

    def __iter__(self):
        return iter(s for s in _States() if s.entity_id.startswith(self._prefix))

    def __getattr__(self, object_id):
        return STATES[self._prefix + object_id]


class _States:
    """Both iterable (`states | map(...)`) and callable (`states('x')`)."""

    def __iter__(self):
        return iter(sorted(STATES.values(), key=lambda s: s.entity_id))

    def __call__(self, entity_id):
        st = STATES.get(entity_id)
        return st.state if st else "unknown"

    def __getattr__(self, domain):
        if domain.startswith("_"):
            raise AttributeError(domain)
        return _Domain(domain)


def _state_attr(entity_id, attribute):
    st = STATES.get(entity_id)
    return st.attributes.get(attribute) if st else None


def _is_state_attr(entity_id, attribute, value) -> bool:
    st = STATES.get(entity_id)
    return bool(st) and attribute in st.attributes and st.attributes[attribute] == value


def _has_value(entity_id) -> bool:
    st = STATES.get(entity_id)
    return bool(st) and st.state not in ("unknown", "unavailable")


# ---------------------------------------------------------------------------
# environment / rendering
# ---------------------------------------------------------------------------

def make_env() -> jinja2.Environment:
    env = jinja2.Environment(
        loader=jinja2.FileSystemLoader(ROOT),
        extensions=["jinja2.ext.do", "jinja2.ext.loopcontrols"],
        undefined=jinja2.StrictUndefined,
    )
    env.globals.update(
        now=_now,
        utcnow=_utcnow,
        today_at=_today_at,
        timedelta=timedelta,
        states=_States(),
        state_attr=_state_attr,
        is_state_attr=_is_state_attr,
        iif=_iif,
        has_value=_has_value,
    )
    env.filters.update(
        as_datetime=_as_datetime,
        as_local=_as_local,
        as_function=_as_function,
        has_value=_has_value,
        is_number=_is_number,
        typeof=lambda value: type(value).__name__,
        bool=_ha_bool,
        round=_ha_round,
    )
    env.tests.update(
        datetime=lambda value: isinstance(value, datetime),
        list=lambda value: isinstance(value, list),
        match=_match,
    )
    return env


def _render(function: str, args: tuple, kwargs: dict, now: datetime | None):
    if now is not None:
        set_now(now)
    holder = {}

    def store(value):
        holder["result"] = value
        return ""

    template = (
        "{%- from '" + MACRO_FILE + "' import " + function + " -%}"
        "{{- store(" + function + "(*args, **kw)) -}}"
    )
    make_env().from_string(template).render(args=args, kw=kwargs, store=store)
    return holder["result"]


def rtp(*args, now: datetime | None = None, **kwargs) -> str:
    """Call relative_time_plus() and return its output string."""
    return _render("relative_time_plus", args, kwargs, now)


def time_split(*args, now: datetime | None = None, **kwargs) -> dict:
    """Call time_split() and return its output dict."""
    return _render("time_split", args, kwargs, now)


def render(source: str, now: datetime | None = None, **variables) -> str:
    """Render a complete template, like the examples in the documentation."""
    if now is not None:
        set_now(now)
    return make_env().from_string(source).render(**variables)


def language_phrases() -> list[dict]:
    """Return the (private) _time_period_phrases list from the macro file."""
    holder = {}

    def store(value):
        holder["result"] = value
        return ""

    source = (ROOT / MACRO_FILE).read_text(encoding="utf-8")
    make_env().from_string(source + "{{- store(_time_period_phrases) -}}").render(store=store)
    return holder["result"]
