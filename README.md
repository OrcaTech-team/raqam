<p align="center">
  <img src="docs/banner.png" alt="raqam by OrcaTech">
</p>

<p align="center">Arabic numbers to words (tafqeet) for invoices, cheques and receipts · counted-noun grammar · EGP / SAR / AED / USD · CSV mode · zero dependencies</p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-1F6FA5" alt="MIT license"></a>
  <img src="https://img.shields.io/badge/node-%3E%3D18-339933?logo=node.js&logoColor=white" alt="Node 18 or newer">
  <img src="https://img.shields.io/badge/tests-11%20passing-2ea44f" alt="11 tests passing">
  <img src="https://img.shields.io/badge/PRs-welcome-brightgreen" alt="PRs welcome">
  <a href="https://github.com/OrcaTech-team/raqam/stargazers"><img src="https://img.shields.io/github/stars/OrcaTech-team/raqam?style=social" alt="GitHub stars"></a>
</p>

<p align="center">
  <a href="#quick-start">Quick start</a> · <a href="#grammar">Grammar rules</a> · <a href="#what">What it handles</a> · <a href="#csv">CSV mode</a> · <a href="#library">Library</a> · <a href="README.ar.md">العربية</a> · <a href="https://orcatech.online">OrcaTech</a>
</p>

<p align="center"><strong>Developed by the OrcaTech team</strong> · <a href="https://orcatech.online">orcatech.online</a></p>

# raqam

<a id="quick-start"></a>

From a fresh clone or the unzipped folder, nothing to install:

```bash
node src/cli.js 1500.75 --currency EGP --checks
```

```
فقط ألف وخمسمئة جنيه مصري وخمسة وسبعون قرشًا لا غير
```

Want the short command instead? `npm install -g .` once, then every `raqam …` below works as written (the examples use the short form).

Most tafqeet code is a lookup table with the currency name glued on the end. The hard part is Arabic agreement, and that is what this tool is built around: the amount picks the form of the counted noun, not the other way around.

![terminal](docs/terminal.png)

---

<a id="grammar"></a>

## Grammar rules

A counted noun in Arabic changes shape with the count. These are the rules implemented here, and each one is a test:

| Amount | Form | Result |
| --- | --- | --- |
| 1 | singular + `واحد` | `جنيه مصري واحد` |
| 2 | dual | `جنيهان مصريان` |
| 3 to 10 | plural | `ثلاثة جنيهات مصرية` |
| 11 to 99 | accusative singular | `أحد عشر جنيهًا مصريًا` |
| 100, 1000, 1000000 | singular | `مئة جنيه مصري` |
| 200, 2000, 2000000 | dual in the construct state | `مئتا جنيه مصري`, `ألفا جنيه مصري` |
| 3 to 10 thousands | plural scale word | `ثلاثة آلاف جنيه مصري` |
| 11 and above thousands | singular scale word | `أحد عشر ألف جنيه مصري` |

The same rules drive the scale words themselves, so `11000` is `أحد عشر ألفًا` on its own and `أحد عشر ألف جنيه مصري` inside an amount: the construct state appears only when a noun follows.

The subunit follows the same agreement: `1.01` is `جنيه مصري واحد وقرش واحد`, `0.75` is `خمسة وسبعون قرشًا`.

<a id="what"></a>

## What it handles

| Currency | Code | Unit forms | Subunit forms |
| --- | --- | --- | --- |
| Egyptian pound | `EGP` | جنيه مصري / جنيهان مصريان / جنيهات مصرية / جنيهًا مصريًا | قرش / قرشان / قروش / قرشًا |
| Saudi riyal | `SAR` | ريال سعودي / ريالان سعوديان / ريالات سعودية / ريالًا سعوديًا | هللة / هللتان / هللات / هللة |
| UAE dirham | `AED` | درهم إماراتي / درهمان إماراتيان / دراهم إماراتية / درهمًا إماراتيًا | فلس / فلسان / فلوس / فلسًا |
| US dollar | `USD` | دولار أمريكي / دولاران أمريكيان / دولارات أمريكية / دولارًا أمريكيًا | سنت / سنتان / سنتات / سنتًا |

`raqam currencies` prints the same table from the source.

Amounts:

- Arabic-Indic digits (`٢٥٠٠`), Persian digits (`۲۵۰۰`), ASCII digits.
- Thousands separators and spaces: `1,500.75`, `1 500.75`.
- The Arabic decimal separator: `1500٫75`.
- Values up to a milliard (`1000000000`), with `ألف`, `مليون` and `مليار` scales.
- Fraction is rounded to two digits, and rounding never produces one hundred piastres: `10.999` becomes `أحد عشر جنيهًا مصريًا`.

Refused with a clear message, not a silent wrong string: negative amounts, a non-numeric amount, an unknown currency code.

### What it does not do

- Words back to numbers.
- Currencies outside the four above. Adding one is a single object in `CURRENCIES` in `src/raqam.js`: four unit forms and four subunit forms.
- Region-specific cheque wording beyond `فقط … لا غير`.

<a id="csv"></a>

## CSV mode

`fixtures/invoices.csv`:

```
id,customer,total,currency
1001,شركة النيل للتجارة,1500.75,EGP
1002,مؤسسة الخليج,250,EGP
1003,مطعم الشرق,12.5,EGP
1004,شركة الدلتا,11000,EGP
```

```bash
raqam --file fixtures/invoices.csv --column total --currency EGP --out out.csv
```

The input is untouched and a `tafqeet` column is appended:

```
id,customer,total,currency,tafqeet
1001,شركة النيل للتجارة,1500.75,EGP,ألف وخمسمئة جنيه مصري وخمسة وسبعون قرشًا
1002,مؤسسة الخليج,250,EGP,مئتان وخمسون جنيهًا مصريًا
1003,مطعم الشرق,12.5,EGP,اثنا عشر جنيهًا مصريًا وخمسون قرشًا
1004,شركة الدلتا,11000,EGP,أحد عشر ألف جنيه مصري
```

Quoted fields, commas inside fields and a UTF-8 BOM are handled. A row that is not an amount gets an empty cell, the other rows still come out, the bad rows are listed on stderr, and the command exits `1` so a script can catch it. `--json` prints a report instead:

```json
{
  "rows": 4,
  "errors": [],
  "out": "out.csv"
}
```

Without `--column`, the tool uses the first column named `amount`, `total`, `value`, `مبلغ`, `قيمة` or `إجمالي`, else the first column.

<a id="library"></a>

## Library

```js
import { tafqeet, numberToWords, parseAmount, CURRENCIES } from 'raqam';

tafqeet(1500.75, { currency: 'EGP' });
// 'ألف وخمسمئة جنيه مصري وخمسة وسبعون قرشًا'

tafqeet(250.5, { currency: 'SAR', checks: true });
// 'فقط مئتان وخمسون ريالًا سعوديًا وخمسون هللة لا غير'

numberToWords(1234);
// 'ألف ومئتان وأربعة وثلاثون'

parseAmount('1500٫75');
// 1500.75

parseAmount('٢٥٠٠');
// 2500
```

Exports: `tafqeet` (the Arabic name of the operation), `numberToWords`, `nounForm`, `parseAmount`, `CURRENCIES`, `CURRENCY_CODES`.

CLI flags: `--currency`, `--checks`, `--words`, `--file`, `--column`, `--out`, `--json`, `--help`, `--version`.

## Tests

```bash
node --test
```

11 tests, no test framework, no dependencies: the grammar cases above, currency forms, cheque wording, rounding, digit and separator parsing, error messages, the CLI output, and the CSV round trip including the failing row.

## Contributing

Missing a currency, a dialect of the cheque wording, or a number case that reads wrong? Open an issue with the amount and the string you expected. Tests come first: every rule above has one.

<!-- TODO: add a short terminal GIF (docs/demo.gif) once the recording is clean -->

---

<p align="center">
  <img src="docs/mark.png" width="34" alt="OrcaTech">
</p>

<p align="center"><strong>Developed by the OrcaTech team</strong> · <a href="https://orcatech.online">orcatech.online</a> · MIT</p>
