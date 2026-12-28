"""The currencies raqam knows, and their grammatical forms.

Every currency carries four forms of the main unit and four of the sub-unit,
because the counted-noun rule needs all of them: singular, dual, plural and
accusative singular. The sub-unit count is the number of minor units in one
major unit (100 for a pound, 1000 for a dinar).
"""

from __future__ import annotations

from dataclasses import dataclass

__all__ = ["Noun", "Currency", "CURRENCIES", "get_currency", "currency_codes"]


@dataclass(frozen=True, slots=True)
class Noun:
    """One counted noun in its four forms."""

    singular: str
    dual: str
    plural: str
    accusative: str

    def for_count(self, count: int) -> str:
        """The form the grammar asks for, given the count it follows."""
        if count == 1:
            return self.singular
        if count == 2:
            return self.dual
        # The rule looks at the last two digits: 3-10 plural, 11-99 accusative,
        # and 100, 1000, 1,000,000 back to the singular ("مئة جنيه", "ألف جنيه").
        last_two = count % 100
        if 3 <= last_two <= 10:
            return self.plural
        if 11 <= last_two <= 99:
            return self.accusative
        return self.singular


@dataclass(frozen=True, slots=True)
class Currency:
    """A currency with its Arabic name, unit forms and sub-unit forms."""

    code: str
    name: str
    unit: Noun
    sub: Noun | None = None
    sub_units: int = 100

    def unit_for(self, count: int) -> str:
        return self.unit.for_count(count)

    def sub_for(self, count: int) -> str | None:
        return self.sub.for_count(count) if self.sub else None


CURRENCIES: dict[str, Currency] = {
    "EGP": Currency(
        code="EGP",
        name="الجنيه المصري",
        unit=Noun("جنيه", "جنيهان", "جنيهات", "جنيهًا"),
        sub=Noun("قرش", "قرشان", "قروش", "قرشًا"),
    ),
    "SAR": Currency(
        code="SAR",
        name="الريال السعودي",
        unit=Noun("ريال", "ريالان", "ريالات", "ريالًا"),
        sub=Noun("هللة", "هللتان", "هللات", "هللة"),
    ),
    "AED": Currency(
        code="AED",
        name="الدرهم الإماراتي",
        unit=Noun("درهم", "درهمان", "دراهم", "درهمًا"),
        sub=Noun("فلس", "فلسان", "فلوس", "فلسًا"),
    ),
    "KWD": Currency(
        code="KWD",
        name="الدينار الكويتي",
        unit=Noun("دينار", "ديناران", "دنانير", "دينارًا"),
        sub=Noun("فلس", "فلسان", "فلوس", "فلسًا"),
        sub_units=1000,
    ),
    "QAR": Currency(
        code="QAR",
        name="الريال القطري",
        unit=Noun("ريال", "ريالان", "ريالات", "ريالًا"),
        sub=Noun("درهم", "درهمان", "دراهم", "درهمًا"),
    ),
    "BHD": Currency(
        code="BHD",
        name="الدينار البحريني",
        unit=Noun("دينار", "ديناران", "دنانير", "دينارًا"),
        sub=Noun("فلس", "فلسان", "فلوس", "فلسًا"),
        sub_units=1000,
    ),
    "OMR": Currency(
        code="OMR",
        name="الريال العماني",
        unit=Noun("ريال", "ريالان", "ريالات", "ريالًا"),
        sub=Noun("بيسة", "بيستان", "بيسات", "بيسة"),
        sub_units=1000,
    ),
    "JOD": Currency(
        code="JOD",
        name="الدينار الأردني",
        unit=Noun("دينار", "ديناران", "دنانير", "دينارًا"),
        sub=Noun("قرش", "قرشان", "قروش", "قرشًا"),
        sub_units=1000,
    ),
    "USD": Currency(
        code="USD",
        name="الدولار الأمريكي",
        unit=Noun("دولار", "دولاران", "دولارات", "دولارًا"),
        sub=Noun("سنت", "سنتان", "سنتات", "سنتًا"),
    ),
    "EUR": Currency(
        code="EUR",
        name="اليورو",
        unit=Noun("يورو", "يوروان", "يوروات", "يوروًا"),
        sub=Noun("سنت", "سنتان", "سنتات", "سنتًا"),
    ),
    "GBP": Currency(
        code="GBP",
        name="الجنيه الإسترليني",
        unit=Noun("جنيه", "جنيهان", "جنيهات", "جنيهًا"),
        sub=Noun("بنس", "بنسان", "بنسات", "بنسًا"),
    ),
}


def get_currency(code: str) -> Currency:
    """Look a currency up by code, case-insensitively, with a helpful error."""
    key = code.strip().upper()
    if key not in CURRENCIES:
        raise KeyError(f"unknown currency {code!r}; known: {', '.join(sorted(CURRENCIES))}")
    return CURRENCIES[key]


def currency_codes() -> list[str]:
    return sorted(CURRENCIES)
