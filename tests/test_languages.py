"""Translations: structure of every language entry, output, and plural rules.

The structural tests make sure a new or changed translation has every time
part, enough plural forms for its plural rule, and a combine/error text.
"""
import re
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

from .conftest import language_phrases, rtp

UTC = timezone.utc
NOW = datetime(2024, 1, 2, 12, 0, tzinfo=UTC)
PHRASES = language_phrases()
LANGUAGES = [entry["language"] for entry in PHRASES]
UNITS = ["year", "month", "week", "day", "hour", "minute", "second", "millisecond"]

# number of entries per unit: the abbreviation plus the plural forms
REQUIRED_FORMS = {
    "asian": 2,
    "english": 3,
    "french": 3,
    "latvian": 4,
    "irish": 4,
    "romanian": 4,
    "lithuanian": 4,
    "russian": 4,
    "slovak": 4,
    "polish": 4,
    "slovenian": 5,
    "arabic": 7,
}


def ago(**kwargs):
    return NOW - timedelta(**kwargs)


# ---------------------------------------------------------------------------
# structure
# ---------------------------------------------------------------------------

def test_language_codes_are_unique():
    assert len(LANGUAGES) == len(set(LANGUAGES))


@pytest.mark.parametrize("entry", PHRASES, ids=LANGUAGES)
def test_language_structure(entry):
    assert entry["plural_form"] in REQUIRED_FORMS, "unknown plural_form"
    phrases = entry["phrases"]
    for unit in UNITS:
        assert unit in phrases, f"missing {unit}"
        forms = phrases[unit]
        assert len(forms) >= REQUIRED_FORMS[entry["plural_form"]], (
            f"{unit} needs {REQUIRED_FORMS[entry['plural_form']]} entries "
            f"for plural_form {entry['plural_form']}"
        )
        assert all(isinstance(f, str) and f.strip() for f in forms), f"empty phrase in {unit}"
    assert phrases.get("combine", "").strip(), "missing combine"
    assert phrases.get("error", "").strip(), "missing error"
    if "join" in phrases:
        for field in ("{rest}", "{combine}", "{last}"):
            assert field in phrases["join"], f"join misses {field}"


@pytest.mark.parametrize(
    "entry", [e for e in PHRASES if "relative" in e["phrases"]],
    ids=[e["language"] for e in PHRASES if "relative" in e["phrases"]],
)
def test_relative_structure(entry):
    rel = entry["phrases"]["relative"]
    for direction in ("past", "future"):
        assert rel.get(direction, "").count("{}") == 1, f"{direction} needs exactly one {{}}"
    assert rel.get("apply_to", "all") in ("all", "last")
    needed = REQUIRED_FORMS[entry["plural_form"]]
    for key in ("phrases", "past_phrases", "future_phrases"):
        for unit, forms in rel.get(key, {}).items():
            assert unit in UNITS, f"unknown unit {unit} in relative.{key}"
            assert len(forms) >= needed, f"relative.{key}.{unit} needs {needed} entries"


def _check_documented(documented: set, where: str) -> None:
    assert documented, f"language list not found in {where}"
    missing_in_macro = documented - set(LANGUAGES)
    assert not missing_in_macro, f"in {where} but not in macro: {missing_in_macro}"
    # 'dk' is kept as an alias of 'da' for backwards compatibility
    missing_in_docs = set(LANGUAGES) - documented - {"dk"}
    assert not missing_in_docs, f"in macro but not in {where}: {missing_in_docs}"


def test_documentation_language_table_matches_macro():
    docs = (Path(__file__).resolve().parent.parent / "documentation" / "3-language.md").read_text(encoding="utf-8")
    _check_documented(set(re.findall(r"^\| [^|]+ \| `([a-z_A-Z]+)` \| `.+?` \|", docs, re.MULTILINE)), "3-language.md")


def test_readme_language_list_matches_macro():
    readme = (Path(__file__).resolve().parent.parent / "README.md").read_text(encoding="utf-8")
    section = readme.split("## Languages", 1)[1].split("\n## ", 1)[0]
    _check_documented(set(re.findall(r"`([a-z]{2})`", section.splitlines()[2])), "README.md")


# ---------------------------------------------------------------------------
# output in every language
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("entry", PHRASES, ids=LANGUAGES)
def test_every_language_renders_its_own_phrases(entry):
    p = entry["phrases"]
    lang = entry["language"]
    result = rtp(ago(days=2, hours=1), now=NOW, parts=2, language=lang)
    assert p["combine"] in result
    assert result.startswith("2 ")
    abbr = rtp(ago(days=2, hours=1), now=NOW, parts=2, language=lang, abbr=True)
    join = p.get("join", "{rest} {combine} {last}")
    assert abbr == join.format(
        rest=f"2 {p['day'][0]}", combine=p["combine"], last=f"1 {p['hour'][0]}"
    )


@pytest.mark.parametrize(
    ("language", "expected"),
    [
        ("en", "2 days and 1 hour"),
        ("nl", "2 dagen en 1 uur"),
        ("de", "2 Tage und 1 Stunde"),
        ("fr", "2 jours et 1 heure"),
        ("es", "2 días y 1 hora"),
        ("it", "2 giorni e 1 ora"),
        ("cs", "2 dny a 1 hodina"),
        ("uk", "2 дні та 1 година"),
        ("sv", "2 dagar och 1 timme"),
        ("da", "2 dage og 1 time"),
        ("dk", "2 dage og 1 time"),
    ],
)
def test_known_translations(language, expected):
    assert rtp(ago(days=2, hours=1), now=NOW, parts=2, language=language) == expected


@pytest.mark.parametrize("language", ["xx", "", None, "EN", "nl-NL"])
def test_unknown_language_falls_back_to_english(language):
    assert rtp(ago(days=2, hours=1), now=NOW, parts=2, language=language) == "2 days and 1 hour"


# ---------------------------------------------------------------------------
# plural rules
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    ("hours", "expected"),
    [
        (1, "1 час"),
        (2, "2 часа"),
        (4, "4 часа"),
        (5, "5 часов"),
        (11, "11 часов"),
        (12, "12 часов"),
        (21, "21 час"),
        (22, "22 часа"),
        (25, "25 часов"),
        (111, "111 часов"),
        (112, "112 часов"),
        (121, "121 час"),
    ],
)
def test_russian_plural(hours, expected):
    assert rtp(ago(hours=hours), now=NOW, language="ru", not_use="wk,day,ms") == expected


@pytest.mark.parametrize(
    ("minutes", "expected"),
    [
        (1, "1 minuta"),
        (2, "2 minuty"),
        (4, "4 minuty"),
        (5, "5 minut"),
        (12, "12 minut"),
        (21, "21 minut"),
        (22, "22 minuty"),
        (25, "25 minut"),
    ],
)
def test_polish_plural(minutes, expected):
    assert rtp(ago(minutes=minutes), now=NOW, language="pl") == expected


@pytest.mark.parametrize(
    ("minutes", "expected"),
    [(1, "1 minuta"), (2, "2 minuty"), (4, "4 minuty"), (5, "5 minut"), (22, "22 minut")],
)
def test_slovak_plural(minutes, expected):
    assert rtp(ago(minutes=minutes), now=NOW, language="cs") == expected


@pytest.mark.parametrize(
    ("seconds", "expected"),
    [(0, "0 seconde"), (1, "1 seconde"), (2, "2 secondes")],
)
def test_french_plural_zero_is_singular(seconds, expected):
    assert rtp(ago(seconds=seconds), now=NOW, language="fr") == expected


def test_english_zero_is_plural():
    assert rtp(NOW, now=NOW) == "0 seconds"


def test_asian_has_no_plural():
    assert rtp(ago(days=3), now=NOW, language="vi") == "3 ngày"
    assert rtp(ago(days=1), now=NOW, language="vi") == "1 ngày"
