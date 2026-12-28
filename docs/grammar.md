# The grammar raqam implements

Arabic counts a noun differently from English, and a cheque with the wrong form
is a cheque a bank clerk will send back. These are the rules, with the output
this library produces for the Egyptian pound.

## The four forms of a counted noun

| count | form | example |
| --- | --- | --- |
| 1 | singular | جنيه |
| 2 | dual | جنيهان |
| 3-10 | plural | ثلاثة جنيهات |
| 11-99 | accusative singular | أحد عشر جنيهًا |
| 100, 1000, 1,000,000 | singular again | مئة جنيه، ألف جنيه |

The rule looks at the last two digits, which is why 103 is "مئة وثلاثة جنيهات"
and 111 is "مئة وأحد عشر جنيهًا".

## 1 and 2 carry their own noun

The number is not written when it is 1 or 2, because the noun already says it:

| amount | raqam |
| --- | --- |
| 1 | فقط جنيه لا غير |
| 2 | فقط جنيهان لا غير |
| 3 | فقط ثلاثة جنيهات لا غير |

## The dual scale word in construct state

| amount | raqam |
| --- | --- |
| 2000 | فقط ألفا جنيه لا غير |
| 2005 | فقط ألفان وخمسة جنيهات لا غير |
| 2,000,000 | فقط مليونا جنيه لا غير |

## Sub-units

| amount | raqam |
| --- | --- |
| 0.25 | فقط خمسة وعشرون قرشًا لا غير |
| 1.01 | فقط جنيه وقرش لا غير |
| 1234.75 | فقط ألف ومئتان وأربعة وثلاثون جنيهًا وخمسة وسبعون قرشًا لا غير |

## Negatives, zero and rounding

| amount | raqam |
| --- | --- |
| 0 | فقط صفر جنيه لا غير |
| -250 | فقط سالب مئتان وخمسون جنيهًا لا غير |
| 0.001 | فقط صفر جنيه لا غير (rounds to zero at two decimals) |

## Currencies with three decimals

The Kuwaiti, Bahraini, Omani and Jordanian currencies have 1000 sub-units, so
`raqam 12.345 -c KWD` writes "اثنا عشر دينارًا وثلاثمئة وخمسة وأربعون فلسًا",
and the CLI defaults `--decimals` to 3 for them and 2 for the rest.
