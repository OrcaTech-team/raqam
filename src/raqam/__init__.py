"""raqam: Arabic numbers in words, with the counted-noun grammar right."""

from __future__ import annotations

from .amount import Tafqeet, tafqeet, to_decimal, words
from .currencies import CURRENCIES, Currency, Noun, currency_codes, get_currency
from .numbers import int_to_words, scale_word

__version__ = "1.0.0"

__all__ = [
    "CURRENCIES",
    "Currency",
    "Noun",
    "Tafqeet",
    "__version__",
    "currency_codes",
    "get_currency",
    "int_to_words",
    "scale_word",
    "tafqeet",
    "to_decimal",
    "words",
]
