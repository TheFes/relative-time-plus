# 3. Language, abbreviations and relative output

## PARAMETERS

### `language`

| | |
|---|---|
| **Type** | string |
| **Default** | `'en'` |
| **Accepts** | one of the language codes in the table below |

The language of the output. The macro uses the correct plural form for each number (Russian, for example, has three) and joins the last two parts with the local word for "and".

An unknown language code falls back to English without an error. Use the short code (`'de'`), not a regional variant like `'de-DE'`.

| Language | Code | Example (`parts=3`) | Provided by | `relative` |
|---|---|---|---|---|
| Bulgarian | `bg` | `2 седмици, 3 дни и 2 часа` | [Georgi Iliev](https://github.com/georgi-m-iliev) |  |
| Czech | `cs` | `2 týdny, 3 dny a 2 hodiny` | [supperka](https://github.com/supperka) | ✓ |
| Danish | `da` | `2 uger, 3 dage og 2 timer` | [C4-Dimitri](https://github.com/C4-Dimitri) |  |
| Dutch | `nl` | `2 weken, 3 dagen en 2 uur` | [TheFes](https://github.com/TheFes) | ✓ |
| English | `en` | `2 weeks, 3 days and 2 hours` | [TheFes](https://github.com/TheFes) | ✓ |
| Finnish | `fi` | `2 viikkoa, 3 päivää ja 2 tuntia` | [samhaa](https://github.com/samhaa) |  |
| French | `fr` | `2 semaines, 3 jours et 2 heures` | [Pulpyyyy](https://github.com/Pulpyyyy) |  |
| German | `de` | `2 Wochen, 3 Tage und 2 Stunden` | [fastlane086](https://github.com/fastlane086) | ✓ |
| Hebrew | `he` | `2 שבועות, 3 ימים ו-2 שעות` | [Ofir Manor](https://github.com/ofirmanor) | ✓ |
| Hungarian | `hu` | `2 hét, 3 nap és 2 óra` | [terba](https://github.com/terba) | ✓ |
| Italian | `it` | `2 settimane, 3 giorni e 2 ore` | [SiriosDev](https://github.com/SiriosDev) |  |
| Norwegian (bokmål) | `nb` | `2 uker, 3 dager og 2 timer` | [bendikrb](https://github.com/bendikrb) |  |
| Norwegian (nynorsk) | `nn` | `2 veker, 3 dagar og 2 timar` | [bendikrb](https://github.com/bendikrb) |  |
| Polish | `pl` | `2 tygodnie, 3 dni i 2 godziny` | [darylosu](https://github.com/darylosu) |  |
| Portuguese | `pt` | `2 semanas, 3 dias e 2 horas` | [FragMenthor](https://github.com/FragMenthor) |  |
| Russian | `ru` | `2 недели, 3 дня и 2 часа` | [wrun](https://github.com/wrun) |  |
| Spanish | `es` | `2 semanas, 3 días y 2 horas` | [cvc90](https://github.com/cvc90) |  |
| Swedish | `sv` | `2 veckor, 3 dagar och 2 timmar` | [tde01065](https://github.com/tde01065) |  |
| Ukrainian | `uk` | `2 тижні, 3 дні та 2 години` | [laktiv](https://github.com/laktiv) |  |
| Vietnamese | `vi` | `2 tuần, 3 ngày và 2 giờ` | [cuongpl](https://github.com/cuongpl) |  |

`dk` is also accepted as an alternative code for Danish. The `relative` column shows which languages support the [`relative`](#relative) option.

***

### `abbr`

| | |
|---|---|
| **Type** | boolean |
| **Default** | `false` |

Set to `true` to use short unit names, for example in a small dashboard card. The short names don't change for plurals.

| Call | Output |
|---|---|
| `relative_time_plus(x, parts=3, abbr=true)` | `2 wk, 3 day and 2 hr` |
| `relative_time_plus(x, parts=3, abbr=true, language='nl')` | `2 wk, 3 dg en 2 u` |
| `relative_time_plus(x, parts=3, abbr=true, language='de')` | `2 Wo., 3 Tg. und 2 Std.` |

***

### `relative`

| | |
|---|---|
| **Type** | boolean or string |
| **Default** | `false` |
| **Accepts** | `false`, `true` (or `'auto'`), `'past'`, `'future'` |

Adds "in ..." for a moment in the future, or "... ago" for a moment in the past, in the selected language. Where the grammar of the language needs it, the units get a different form as well.

| Value | Output |
|---|---|
| `false` | The same text for the past and the future, like `2 days and 1 hour` |
| `true` or `'auto'` | Compares `input` with `compare_date`: `in 2 days and 1 hour` or `2 days and 1 hour ago` |
| `'past'` | Always `... ago` |
| `'future'` | Always `in ...` |

With a difference of 2 days and 1 hour, `parts=2` and `relative=true`:

| Language | Past | Future |
|---|---|---|
| `en` | `2 days and 1 hour ago` | `in 2 days and 1 hour` |
| `nl` | `2 dagen en 1 uur geleden` | `over 2 dagen en 1 uur` |
| `de` | `vor 2 Tagen und 1 Stunde` | `in 2 Tagen und 1 Stunde` |
| `cs` | `před 2 dny a 1 hodinou` | `za 2 dny a 1 hodinu` |
| `hu` | `2 nap és 1 órája` | `2 nap és 1 óra múlva` |
| `he` | `לפני 2 ימים ו-1 שעה` | `בעוד 2 ימים ו-1 שעה` |

Good to know:

* A duration (a number with `duration=true`, a `timedelta`, or a duration sensor) is counted from now, so `true` treats it as the future. For something like uptime, use `relative='past'`.
* A language without relative phrases returns the normal text, without "in" or "ago". The table at the top of this page shows which languages support it.
* Error messages are never changed.

## My language is not supported

You're welcome to add it! Open a pull request that adds your language to `_time_period_phrases` at the top of [`relative_time_plus.jinja`](../relative_time_plus.jinja), or open an issue with the phrases. Improvements to existing languages, like adding the relative phrases, are just as welcome.

### What a language needs

This is the entry for English, with all settings that are required:

```jinja
{
  'language': 'en',
  'plural_form': 'english',
  'phrases': {
    'year': ['yr', 'year', 'years'],
    'month': ['mth', 'month', 'months'],
    'week': ['wk', 'week', 'weeks'],
    'day': ['day', 'day', 'days'],
    'hour': ['hr', 'hour', 'hours'],
    'minute': ['min', 'minute', 'minutes'],
    'second': ['sec', 'second', 'seconds'],
    'millisecond': ['ms', 'millisecond', 'milliseconds'],
    'combine': 'and',
    'error': 'Invalid date input',
  }
},
```

| Setting | What to fill in |
|---|---|
| `language` | The language code, like `'nl'` (ISO 639-1, two letters) |
| `plural_form` | The plural rule of your language, see [Plural rules](#plural-rules) below |
| `year` to `millisecond` | A list per unit: first the abbreviation, then the forms for your plural rule, in the order of the table below |
| `combine` | The word for "and", used before the last unit |
| `error` | A translation of `Invalid date input` |

### Plural rules

The plural rule decides which form is used for which number. The rules follow the [GNU gettext plural forms](https://www.gnu.org/software/gettext/manual/gettext.html#Plural-forms). The comment at the top of the macro lists which rule fits which language.

| `plural_form` | Entries per unit | Forms, after the abbreviation |
|---|---|---|
| `asian` | 2 | one form for every number |
| `english` | 3 | 1 · everything else (also 0) |
| `french` | 3 | 0 and 1 · everything else |
| `latvian` | 4 | ends in 1, not 11 · everything else except 0 · 0 |
| `irish` | 4 | 1 · 2 · everything else |
| `romanian` | 4 | 1 · 0 or ends in 01-19 · everything else |
| `lithuanian` | 4 | ends in 1, not 11 · ends in 2-9, not 12-19 · everything else |
| `russian` | 4 | ends in 1, not 11 · ends in 2-4, not 12-14 · everything else |
| `slovak` | 4 | 1 · 2-4 · everything else |
| `polish` | 4 | 1 · ends in 2-4, not 12-14 · everything else |
| `slovenian` | 5 | ends in 01 · ends in 02 · ends in 03-04 · everything else |
| `arabic` | 7 | 0 · 1 · 2 · ends in 03-10 · ends in 11-99 · everything else |

For example, Czech uses `slovak`: `'minute': ['min', 'minuta', 'minuty', 'minut']` gives `1 minuta`, `3 minuty` and `5 minut`.

If your language needs a rule that is not in the list, mention it in your pull request or issue.

### Optional: how the last unit is joined (`join`)

By default the last unit is added with a space before and after the word for "and": `2 days and 1 hour`. If that doesn't fit your language, add `join` with the format you need. It can use `{rest}` (all units except the last, separated by commas), `{combine}` (the word for "and") and `{last}` (the last unit).

| `join` | Output |
|---|---|
| `'{rest} {combine} {last}'` (default) | `2 days and 1 hour` |
| `'{rest} {combine}{last}'` | `2 ימים ו-1 שעה` (Hebrew, where "and" is a prefix: `'combine': 'ו-'`) |

### Optional: "in ..." and "... ago" (`relative`)

Add a `relative` block to support the [`relative`](#relative) option. Only `past` and `future` are required. The `{}` is replaced by the time:

```jinja
'relative': {
  'past': '{} ago',
  'future': 'in {}',
},
```

If the units change form after words like "ago" or "in" (cases, suffixes), you can add the forms that are different. Only the units that change need to be listed. Each unit uses the same order as the normal phrases (abbreviation first, then the plural forms):

| Setting | Used for |
|---|---|
| `phrases` | the past and the future |
| `past_phrases` | the past only, takes precedence over `phrases` |
| `future_phrases` | the future only, takes precedence over `phrases` |
| `apply_to` | `'all'` (default): the forms are used for every unit. `'last'`: only for the last unit |

Examples from the macro:

* **German** uses the same form after `vor` and `in`, so it only needs `phrases` for the units that change (`vor 2 Tagen`, `in 2 Tagen`):
  ```jinja
  'relative': {
    'past': 'vor {}',
    'future': 'in {}',
    'phrases': {
      'year': ['J.', 'Jahr', 'Jahren'],
      'month': ['M.', 'Monat', 'Monaten'],
      'day': ['Tg.', 'Tag', 'Tagen'],
    },
  },
  ```
* **Czech** uses a different case for the past and the future (`před 5 minutami`, `za 5 minut`), so it uses `past_phrases` and `future_phrases`.
* **Hungarian** adds a suffix to the last unit only (`1 óra és 5 perce`), so it uses `past_phrases` with `apply_to: 'last'`, and a past text without extra words: `'past': '{}'`.

### Testing your language

The repository has tests that check every language. They make sure all units are there, that each unit has enough forms for its plural rule, and that `join` and `relative` are set up correctly. They run automatically on your pull request. To run them yourself:

```bash
pip install -r tests/requirements.txt
python -m pytest tests/
```

Please also add your language to the table at the top of this page. A test checks that this table and the macro list the same languages, and that each example is the real output.

### NAVIGATION
[PREVIOUS: OUTPUT](./2-output.md) | [CONTENTS](./0-how-to.md#contents) | [NEXT: ERRORS](./4-errors.md)
