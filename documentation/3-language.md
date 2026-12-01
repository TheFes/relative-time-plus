# 3. Language and abbreviations

## PARAMETERS

### `language`

| | |
|---|---|
| **Type** | string |
| **Default** | `'en'` |
| **Accepts** | one of the language codes in the table below |

The language of the output. The macro uses the correct plural form for each number (Russian, for example, has three) and joins the last two parts with the local word for "and".

An unknown language code falls back to English without an error. Use the short code (`'de'`), not a regional variant like `'de-DE'`.

| Language | Code | Example (`parts=3`) | Provided by |
|---|---|---|---|
| Bulgarian | `bg` | `2 седмици, 3 дни и 2 часа` | [Georgi Iliev](https://github.com/georgi-m-iliev) |
| Czech | `cs` | `2 týdny, 3 dny a 2 hodiny` | [supperka](https://github.com/supperka) |
| Danish | `da` | `2 uger, 3 dage og 2 timer` | [C4-Dimitri](https://github.com/C4-Dimitri) |
| Dutch | `nl` | `2 weken, 3 dagen en 2 uur` | [TheFes](https://github.com/TheFes) |
| English | `en` | `2 weeks, 3 days and 2 hours` | [TheFes](https://github.com/TheFes) |
| Finnish | `fi` | `2 viikkoa, 3 päivää ja 2 tuntia` | [samhaa](https://github.com/samhaa) |
| French | `fr` | `2 semaines, 3 jours et 2 heures` | [Pulpyyyy](https://github.com/Pulpyyyy) |
| German | `de` | `2 Wochen, 3 Tage und 2 Stunden` | [fastlane086](https://github.com/fastlane086) |
| Hebrew | `he` | `2 שבועות, 3 ימים ו 2 שעות` | [Ofir Manor](https://github.com/ofirmanor) |
| Hungarian | `hu` | `2 hét, 3 nap és 2 óra` | [terba](https://github.com/terba) |
| Italian | `it` | `2 settimane, 3 giorni e 2 ore` | [SiriosDev](https://github.com/SiriosDev) |
| Norwegian (bokmål) | `nb` | `2 uker, 3 dager og 2 timer` | [bendikrb](https://github.com/bendikrb) |
| Norwegian (nynorsk) | `nn` | `2 veker, 3 dagar og 2 timar` | [bendikrb](https://github.com/bendikrb) |
| Polish | `pl` | `2 tygodnie, 3 dni i 2 godziny` | [darylosu](https://github.com/darylosu) |
| Portuguese | `pt` | `2 semanas, 3 dias e 2 horas` | [FragMenthor](https://github.com/FragMenthor) |
| Russian | `ru` | `2 недели, 3 дня и 2 часа` | [wrun](https://github.com/wrun) |
| Spanish | `es` | `2 semanas, 3 días y 2 horas` | [cvc90](https://github.com/cvc90) |
| Swedish | `sv` | `2 veckor, 3 dagar och 2 timmar` | [tde01065](https://github.com/tde01065) |
| Ukrainian | `uk` | `2 тижні, 3 дні та 2 години` | [laktiv](https://github.com/laktiv) |
| Vietnamese | `vi` | `2 tuần, 3 ngày và 2 giờ` | [cuongpl](https://github.com/cuongpl) |

`dk` is also accepted as an alternative code for Danish.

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

## My language is not supported

You're welcome to add it! Open a pull request that adds your language to `_time_period_phrases` at the top of [`relative_time_plus.jinja`](../relative_time_plus.jinja), or open an issue with the phrases. For each unit (year, month, week, day, hour, minute, second, millisecond) the macro needs:

* the abbreviation
* the singular form
* the plural form(s): one or more, depending on the plural rules of your language

It also needs the word for "and", and a translation of the error message `Invalid date input`.

The plural rule (`plural_form`) decides which form is used for which number. The rules that are available are listed in the comment at the top of the file, and follow the [GNU gettext plural forms](https://www.gnu.org/software/gettext/manual/gettext.html#Plural-forms).

### NAVIGATION
[PREVIOUS: OUTPUT](./2-output.md) | [CONTENTS](./0-how-to.md#contents) | [NEXT: ERRORS](./4-errors.md)
