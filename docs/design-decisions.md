# Design decisions

## 1. A library first, a CLI second

The function that writes the words is `tafqeet()`; the CLI is a thin wrapper that
reads arguments and prints. A finance team embedding this in an invoicing service
should not have to shell out, and a person on a terminal should not have to write
Python.

## 2. Four forms per noun, not a suffix rule

Arabic plural forms are not regular, so every currency and every sub-unit carries
its four forms as data. Adding a currency is a data change, not a code change, and
a test iterates every currency to prove each one produces a complete sentence.

## 3. The construct state is opt-in, and narrow

`construct_last=True` only affects a lone dual scale word. Applying it more
broadly would produce "ألفا وخمسة", which is wrong; applying it nowhere would
produce "ألفان جنيه", which a bank will reject. The rule is one condition, and a
test pins both sides of it.

## 4. `Decimal` end to end

The public API accepts `int`, `str`, `Decimal` and `float`, and immediately
converts to `Decimal`. Floats go through `repr()` so the common case (a literal
`0.1`) behaves the way the caller expects.

## 5. Errors are loud and specific

An unknown currency raises `KeyError` with the list of known codes. A non-number
raises `ValueError` naming the value. `decimals=0` with `include_minor=True` is
refused, because it would silently drop the sub-unit the caller asked for.

## 6. The CLI exits 2 on bad input, and never prints a half sentence

One bad line in a file stops the run with a message on stderr, rather than
printing nine good sentences and one wrong one that a clerk might copy.

## 7. No dependencies

The whole library is the standard library. A finance team can vendor it, audit it
in an afternoon, and run it in an air-gapped environment.
