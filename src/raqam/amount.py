"""Amounts in words: the part that makes a cheque or an invoice line correct.

``tafqeet`` takes a decimal amount and returns the sentence a clerk would write:
the major unit in its grammatical form, the sub-unit when there is one, and the
wrapping ``فقط ... لا غير`` that a cheque needs. The currency decides the words,
the grammar decides their form, and ``Decimal`` decides that 0.1 + 0.2 is 0.3.
"""

from __future__ import annotations

from dataclasses import dataclass
from decimal import ROUND_HALF_UP, Decimal, InvalidOperation

from .currencies import Currency, get_currency
from .numbers import int_to_words

__all__ = ["Tafqeet", "tafqeet", "words", "to_decimal"]


def to_decimal(value: Decimal | int | float | str) -> Decimal:
    """Turn anything numeric into a Decimal, refusing floats that lost precision."""
    if isinstance(value, Decimal):
        return value
    if isinstance(value, bool):
        raise TypeError("a boolean is not an amount")
    if isinstance(value, int):
        return Decimal(value)
    if isinstance(value, float):
        # repr() is the shortest string that round-trips, so 0.1 stays 0.1.
        return Decimal(repr(value))
    if isinstance(value, str):
        cleaned = value.strip().replace(",", "").replace("\u066c", "").replace("\u060c", "")
        try:
            return Decimal(cleaned)
        except InvalidOperation as exc:
            raise ValueError(f"{value!r} is not a number") from exc
    raise TypeError(f"cannot read {type(value).__name__} as an amount")


def words(value: Decimal | int | float | str) -> str:
    """A plain number in Arabic words, without a currency."""
    number = to_decimal(value)
    if number != number.to_integral_value():
        raise ValueError("words() takes whole numbers; use tafqeet() for amounts with decimals")
    if number < 0:
        return f"سالب {int_to_words(int(-number))}"
    return int_to_words(int(number))


@dataclass(frozen=True, slots=True)
class Tafqeet:
    """An amount written out, with the pieces kept separate for a template."""

    amount: Decimal
    currency: Currency
    major: int
    minor: int
    text: str

    def as_dict(self) -> dict[str, str | int]:
        return {
            "text": self.text,
            "currency": self.currency.code,
            "major": self.major,
            "minor": self.minor,
            "amount": str(self.amount),
        }


def tafqeet(
    value: Decimal | int | float | str,
    currency: str | Currency = "EGP",
    *,
    decimals: int | None = None,
    include_minor: bool = True,
    wrap: bool = True,
    negative_prefix: str = "سالب",
) -> Tafqeet:
    """Write an amount in Arabic words.

    ``decimals`` is how many minor digits the currency is written with. Left
    unset it comes from the currency: 2 for a pound, 3 for a dinar.
    ``include_minor=False`` rounds to the major unit and leaves the sub-unit out.
    """
    unit = get_currency(currency) if isinstance(currency, str) else currency
    if decimals is None:
        # A dinar is written with three minor digits, a pound with two.
        decimals = 3 if unit.sub_units == 1000 else 2
    if decimals < 0:
        raise ValueError("decimals cannot be negative")
    if include_minor and decimals == 0:
        raise ValueError("decimals=0 leaves no room for a sub-unit; pass include_minor=False")
    if not include_minor:
        decimals = 0

    number = to_decimal(value)
    negative = number < 0
    number = abs(number)

    quantum = Decimal(1).scaleb(-decimals)
    number = number.quantize(quantum, rounding=ROUND_HALF_UP)

    major = int(number)
    minor = int((number - major) * (10**decimals)) if decimals else 0
    if minor and minor >= unit.sub_units:
        major += 1
        minor = 0

    parts: list[str] = []
    if major:
        # 1 and 2 are carried by the noun itself: "جنيه", "جنيهان".
        parts.append(
            unit.unit_for(major)
            if major in (1, 2)
            else f"{int_to_words(major, construct_last=True)} {unit.unit_for(major)}"
        )
    if minor and unit.sub is not None:
        parts.append(
            unit.sub.for_count(minor) if minor in (1, 2) else f"{int_to_words(minor)} {unit.sub.for_count(minor)}"
        )

    if not parts:
        # Zero, or a value that rounded to zero.
        parts.append(f"{int_to_words(0)} {unit.unit.singular}")

    body = " و".join(parts)
    if negative:
        body = f"{negative_prefix} {body}"
    if wrap:
        body = f"فقط {body} لا غير"
    return Tafqeet(amount=number if not negative else -number, currency=unit, major=major, minor=minor, text=body)
