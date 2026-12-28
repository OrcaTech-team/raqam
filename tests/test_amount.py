from __future__ import annotations

from decimal import Decimal

import pytest

from raqam import CURRENCIES, currency_codes, get_currency, tafqeet, to_decimal, words


def test_a_whole_pound_amount() -> None:
    assert tafqeet(1500, "EGP").text == "فقط ألف وخمسمئة جنيه لا غير"


def test_pounds_and_piastres() -> None:
    assert tafqeet("1234.75", "EGP").text == "فقط ألف ومئتان وأربعة وثلاثون جنيهًا وخمسة وسبعون قرشًا لا غير"


def test_the_dual_and_the_plural_of_the_unit() -> None:
    assert tafqeet(1, "EGP").text == "فقط جنيه لا غير"
    assert tafqeet(2, "EGP").text == "فقط جنيهان لا غير"
    assert tafqeet(3, "EGP").text == "فقط ثلاثة جنيهات لا غير"
    assert tafqeet(11, "EGP").text == "فقط أحد عشر جنيهًا لا غير"
    assert tafqeet(100, "EGP").text == "فقط مئة جنيه لا غير"


def test_a_dinar_currency_has_three_decimals() -> None:
    result = tafqeet("12.345", "KWD", decimals=3)
    assert result.minor == 345
    assert "دينارًا" in result.text
    assert "فلسًا" in result.text


def test_three_decimal_currency_rounds_half_up() -> None:
    assert tafqeet("0.0005", "KWD", decimals=3).minor == 1


def test_zero_and_rounding_to_zero() -> None:
    assert tafqeet(0, "EGP").text == "فقط صفر جنيه لا غير"
    assert tafqeet("0.001", "EGP").text == "فقط صفر جنيه لا غير"


def test_minor_only() -> None:
    assert tafqeet("0.25", "EGP").text == "فقط خمسة وعشرون قرشًا لا غير"


def test_negative_amounts() -> None:
    assert tafqeet(-250, "EGP").text == "فقط سالب مئتان وخمسون جنيهًا لا غير"


def test_no_wrapper_and_no_minor() -> None:
    assert tafqeet(250, "EGP", wrap=False).text == "مئتان وخمسون جنيهًا"
    assert tafqeet("250.75", "EGP", include_minor=False).text == "فقط مئتان وواحد وخمسون جنيهًا لا غير"


def test_sub_unit_carry_over() -> None:
    # 1.999 with 100 sub-units must carry into 2, not say 1 and 199.
    assert tafqeet("1.999", "EGP").major == 2


def test_every_currency_writes_a_sentence() -> None:
    for code in currency_codes():
        result = tafqeet(1234.5, code)
        assert result.text.startswith("فقط")
        assert result.text.endswith("لا غير")
        assert result.currency.code == code


def test_currency_lookup() -> None:
    assert get_currency("egp").code == "EGP"
    with pytest.raises(KeyError):
        get_currency("XYZ")
    assert "EGP" in CURRENCIES


def test_words_for_plain_numbers() -> None:
    assert words(0) == "صفر"
    assert words(2000) == "ألفان"
    assert words(-5) == "سالب خمسة"
    with pytest.raises(ValueError):
        words(Decimal("1.5"))


def test_to_decimal_accepts_what_callers_pass() -> None:
    assert to_decimal("1,234.50") == Decimal("1234.50")
    assert to_decimal(Decimal("0.1")) + to_decimal(Decimal("0.2")) == Decimal("0.3")
    assert to_decimal(0.1) == Decimal("0.1")
    with pytest.raises(ValueError):
        to_decimal("abc")
    with pytest.raises(TypeError):
        to_decimal(True)
    with pytest.raises(TypeError):
        to_decimal([])  # type: ignore[arg-type]


def test_tafqeet_rejects_bad_options() -> None:
    with pytest.raises(ValueError):
        tafqeet(1, "EGP", decimals=-1)
    with pytest.raises(ValueError):
        tafqeet(1, "EGP", decimals=0)
