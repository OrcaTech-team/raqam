# Architecture

```
amount ──▶ amount.to_decimal ──▶ tafqeet ──▶ numbers.int_to_words ──▶ sentence
                                     │                ▲
                                     └──▶ currencies.Currency (four forms per noun)
```

Four modules, no dependencies, one public function.

| module | job |
| --- | --- |
| `numbers.py` | integers to words: ones, teens, tens, hundreds, and the scale words with their four forms |
| `currencies.py` | a `Currency` and a `Noun` for each of the eleven currencies, and the grammatical form for a count |
| `amount.py` | `Decimal` handling, rounding, negatives, sub-units, the `فقط ... لا غير` wrapper |
| `cli.py` | the command line: one amount, a file of amounts, or the currency list |

## Why `Decimal` and not `float`

`0.1 + 0.2` is not `0.3` in binary floating point, and a cheque cannot be off by a
hundredth. `to_decimal()` accepts `int`, `str`, `Decimal` and `float`; a float is
converted through `repr()`, which is the shortest string that round-trips, so
`0.1` stays `0.1` and `1.005` does not become `1.00499999`.

## Why the grammar lives in two places

`Noun.for_count()` answers "which of the four forms does this count take", and
`int_to_words()` answers "how is this integer read". Keeping them apart is what
makes the rule testable on its own: the currency tests never need a number, and
the number tests never need a currency.

## The construct state

A dual scale word in front of a counted noun loses its final noon:

| number | alone | with a noun |
| --- | --- | --- |
| 2000 | ألفان | ألفا جنيه |
| 2,000,000 | مليونان | مليونا جنيه |

That only applies when the scale word is the last word of the number: 2005 is
"ألفان وخمسة", and with a noun it is "ألفان وخمسة جنيه". `int_to_words()` takes
`construct_last=True` from `tafqeet()` and applies it only to a lone dual.

## Rounding and carry-over

The amount is quantized to the currency's minor digits with `ROUND_HALF_UP`
(what a clerk does, not what a binary float does). If the sub-unit count reaches
the currency's `sub_units`, it carries into the major unit, so `1.999` with 100
sub-units is 2 pounds, never "one pound and 199 piastres".

## What is deliberately absent

No parsing of words back into numbers, no Roman numerals, no ordinal numbers, no
date formatting. Each of those is a different problem with a different set of
rules, and mixing them would make the tafqeet rules harder to keep right.
