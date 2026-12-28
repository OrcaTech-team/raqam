"""The grammar table from docs/grammar.md, pinned as tests.

If a change breaks one of these, it is a change a bank clerk would notice.
"""

from __future__ import annotations

import pytest

from raqam import tafqeet


@pytest.mark.parametrize(
    ("amount", "expected"),
    [
        ("1", "فقط جنيه لا غير"),
        ("2", "فقط جنيهان لا غير"),
        ("3", "فقط ثلاثة جنيهات لا غير"),
        ("10", "فقط عشرة جنيهات لا غير"),
        ("11", "فقط أحد عشر جنيهًا لا غير"),
        ("99", "فقط تسعة وتسعون جنيهًا لا غير"),
        ("100", "فقط مئة جنيه لا غير"),
        ("103", "فقط مئة وثلاثة جنيهات لا غير"),
        ("111", "فقط مئة وأحد عشر جنيهًا لا غير"),
        ("1000", "فقط ألف جنيه لا غير"),
        ("2000", "فقط ألفا جنيه لا غير"),
        ("2005", "فقط ألفان وخمسة جنيهات لا غير"),
        ("2000000", "فقط مليونا جنيه لا غير"),
        ("0.25", "فقط خمسة وعشرون قرشًا لا غير"),
        ("1.01", "فقط جنيه وقرش لا غير"),
        ("1234.75", "فقط ألف ومئتان وأربعة وثلاثون جنيهًا وخمسة وسبعون قرشًا لا غير"),
        ("0", "فقط صفر جنيه لا غير"),
        ("0.001", "فقط صفر جنيه لا غير"),
        ("-250", "فقط سالب مئتان وخمسون جنيهًا لا غير"),
    ],
)
def test_the_pound_table(amount: str, expected: str) -> None:
    assert tafqeet(amount, "EGP").text == expected


def test_a_three_decimal_currency() -> None:
    assert tafqeet("12.345", "KWD").text == "فقط اثنا عشر دينارًا وثلاثمئة وخمسة وأربعون فلسًا لا غير"


def test_a_sub_unit_that_carries_over() -> None:
    result = tafqeet("1.999", "EGP")
    assert result.major == 2
    assert result.minor == 0
