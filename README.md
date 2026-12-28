<p align="center">
  <img src="docs/banner.png" srcset="docs/banner.png 1x, docs/banner@2x.png 2x" alt="raqam by OrcaTech">
</p>

<p align="center">Arabic amounts in words with the counted-noun grammar right: eleven currencies, sub-units, negatives, zero and decimals, for invoices, cheques and receipts</p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-1F6FA5" alt="MIT license"></a>
  <img src="https://img.shields.io/badge/python-%3E%3D3.10-3776AB?logo=python&logoColor=white" alt="Python 3.10 or newer">
  <img src="https://img.shields.io/badge/tests-72%20passing-2ea44f" alt="72 tests passing">
  <img src="https://img.shields.io/badge/coverage-97%25-2ea44f" alt="97% coverage">
  <img src="https://img.shields.io/badge/mypy-strict-2A6DB2" alt="mypy strict">
  <img src="https://img.shields.io/badge/ruff-clean-2A6DB2" alt="ruff clean">
  <a href="https://github.com/OrcaTech-team/raqam/stargazers"><img src="https://img.shields.io/github/stars/OrcaTech-team/raqam?style=social" alt="GitHub stars"></a>
</p>

<p align="center">
  <a href="#quickstart">Quick start</a> · <a href="#grammar">The grammar</a> · <a href="#currencies">Currencies</a> · <a href="#cli">CLI</a> · <a href="#benchmark">Benchmark</a> · <a href="#quality">Quality gate</a> · <a href="docs/grammar.md">Grammar reference</a> · <a href="docs/architecture.md">Architecture</a> · <a href="README.ar.md">العربية</a>
</p>

<p align="center"><strong>Developed by the OrcaTech team</strong> · <a href="https://orcatech.online">orcatech.online</a></p>

# raqam

```bash
pip install raqam
raqam 1234.75 -c EGP
# فقط ألف ومئتان وأربعة وثلاثون جنيهًا وخمسة وسبعون قرشًا لا غير
```

<a id="quickstart"></a>

## Quick start

```python
from raqam import tafqeet

tafqeet(1234.75, "EGP").text
# 'فقط ألف ومئتان وأربعة وثلاثون جنيهًا وخمسة وسبعون قرشًا لا غير'

tafqeet(2, "EGP").text          # 'فقط جنيهان لا غير'
tafqeet(2000, "EGP").text       # 'فقط ألفا جنيه لا غير'
tafqeet("12.345", "KWD").text   # 'فقط اثنا عشر دينارًا وثلاثمئة وخمسة وأربعون فلسًا لا غير'
tafqeet(-250, "EGP").text       # 'فقط سالب مئتان وخمسون جنيهًا لا غير'
```

The result is a `Tafqeet` with the sentence and the pieces (`major`, `minor`, `currency`, `amount`), so a template can lay it out its own way. `wrap=False` drops `فقط ... لا غير`; `include_minor=False` rounds to the whole unit.

<p align="center">
  <img src="docs/amount.png" alt="raqam writing one amount in words">
</p>

<a id="grammar"></a>

## The grammar is the product

| amount | raqam | why |
| --- | --- | --- |
| 1 | فقط جنيه لا غير | the noun already carries the one |
| 2 | فقط جنيهان لا غير | dual |
| 3 | فقط ثلاثة جنيهات لا غير | plural |
| 11 | فقط أحد عشر جنيهًا لا غير | accusative singular |
| 100 | فقط مئة جنيه لا غير | singular again above 99 |
| 2000 | فقط ألفا جنيه لا غير | dual scale word in construct state |
| 2005 | فقط ألفان وخمسة جنيهات لا غير | the noun agrees with the last element |
| 0.25 | فقط خمسة وعشرون قرشًا لا غير | sub-unit only |
| 1.01 | فقط جنيه وقرش لا غير | one of each, no numerals |
| 0 | فقط صفر جنيه لا غير | zero still gets a sentence |

The full table, including the construct state and the carry-over rules, is in [docs/grammar.md](docs/grammar.md), and every row of it is a test in `tests/test_grammar.py`.

<p align="center">
  <img src="docs/grammar.png" alt="the grammar table rendered by the CLI">
</p>

<a id="currencies"></a>

## Eleven currencies

EGP, SAR, AED, KWD, QAR, BHD, OMR, JOD, USD, EUR, GBP. Each one carries the four grammatical forms of its unit and of its sub-unit, plus how many sub-units make a unit: 100 for a pound, 1000 for a dinar, so the default number of decimals follows the currency.

```bash
raqam currencies
raqam 12.345 -c KWD      # three decimals, because a dinar has 1000 fils
raqam 12.345 -c KWD -d 2 # override it
```

Adding a currency is a data change in `src/raqam/currencies.py`; the tests iterate every currency, so a missing form fails immediately.

<a id="cli"></a>

## CLI

```bash
raqam 1234.75 -c EGP          # one amount
raqam 1234.75 --json          # {text, currency, major, minor, amount}
raqam --file amounts.txt      # one amount per line
raqam --file - < amounts.txt  # from stdin
raqam currencies              # the currency list
raqam --version
```

Exit codes: `0` fine, `2` bad input (unknown currency, not a number, missing amount). One bad line stops the run with a message on stderr instead of printing a wrong sentence a clerk might copy.

<a id="benchmark"></a>

## Benchmark

```bash
PYTHONPATH=src python3 benchmarks/tafqeet_speed.py
```

```
amounts      : 20000 per round, 5 rounds, best round kept
total        : 89.7 ms for 20000 amounts
per call     : 4.5 µs
throughput   : 222,991 amounts per second
spot check   : ok
```

4.5 µs per amount means a 100,000-line invoice run spends under half a second writing the words. The script ends with a spot check of a known sentence, so a change that made it faster by making it wrong cannot pass.

<a id="quality"></a>

## Quality gate

```bash
python -m pytest -q --cov=raqam    # 72 tests, 97% coverage
python -m mypy --strict src/raqam  # clean
python -m ruff check src tests benchmarks
```

- Tests cover each grammatical form, every currency, rounding and carry-over, the `Decimal` conversions, the CLI (in process, plus one subprocess test of the real entry point) and the grammar table from the docs.
- CI runs tests, coverage, mypy, ruff and the grammar tests on Python 3.10, 3.11 and 3.12, then builds the wheel, installs it and runs the binary from it.
- No runtime dependencies: the standard library only.

## Limits

- Words to numbers (parsing) is not implemented: reading Arabic amounts back has spelling variants that need their own rules.
- Ordinal numbers, dates and Roman numerals are out of scope.
- The grammar follows the Egyptian/Gulf convention used on cheques. A dialect form that a specific bank insists on can be added as another currency-like data entry, but it is not a config option today.
- The benchmark measures one machine and one Python version; the numbers are there to be reproduced, not compared.

## License

MIT. See [LICENSE](LICENSE).

---

<p align="center">
  <img src="docs/mark.png" width="34" alt="OrcaTech">
</p>

<p align="center"><strong>Developed by the OrcaTech team</strong> · <a href="https://orcatech.online">orcatech.online</a> · MIT</p>

<p align="center"><a href="docs/mark-dark.svg">mark</a> · <a href="docs/mark-light.svg">mark (light)</a> · <a href="docs/icon-512.png">icon</a> · <a href="docs/social-preview.png">social preview</a></p>
