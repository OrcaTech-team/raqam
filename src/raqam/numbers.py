"""Integers to Arabic words, with the counted-noun grammar.

The rules this module implements, because they are the ones that make a cheque
wrong when they are missed:

* 1 takes the singular, 2 takes the dual, 3-10 take the plural,
  11-99 take the accusative singular, 100 and above take the singular again.
* A scale word that is exactly 2 (2000, two million) is dual, and a scale word
  followed by a counted noun drops its final noon: ``ألفا جنيه``, not ``ألفان جنيه``.
* Numbers are read right to left in groups of three, joined with ``و``.
"""

from __future__ import annotations

__all__ = [
    "ONES",
    "TEENS",
    "TENS",
    "HUNDREDS",
    "SCALES",
    "int_to_words",
    "scale_word",
]

ONES: tuple[str, ...] = ("صفر", "واحد", "اثنان", "ثلاثة", "أربعة", "خمسة", "ستة", "سبعة", "ثمانية", "تسعة")

TEENS: tuple[str, ...] = (
    "عشرة",
    "أحد عشر",
    "اثنا عشر",
    "ثلاثة عشر",
    "أربعة عشر",
    "خمسة عشر",
    "ستة عشر",
    "سبعة عشر",
    "ثمانية عشر",
    "تسعة عشر",
)

TENS: dict[int, str] = {
    2: "عشرون",
    3: "ثلاثون",
    4: "أربعون",
    5: "خمسون",
    6: "ستون",
    7: "سبعون",
    8: "ثمانون",
    9: "تسعون",
}

HUNDREDS: dict[int, str] = {
    1: "مئة",
    2: "مئتان",
    3: "ثلاثمئة",
    4: "أربعمئة",
    5: "خمسمئة",
    6: "ستمئة",
    7: "سبعمئة",
    8: "ثمانمئة",
    9: "تسعمئة",
}


class Scale:
    """One scale word (thousand, million, ...) with its four grammatical forms."""

    __slots__ = ("value", "singular", "dual", "plural", "accusative")

    def __init__(self, value: int, singular: str, dual: str, plural: str, accusative: str) -> None:
        self.value = value
        self.singular = singular
        self.dual = dual
        self.plural = plural
        self.accusative = accusative


SCALES: tuple[Scale, ...] = (
    Scale(1_000_000_000_000, "تريليون", "تريليونان", "تريليونات", "تريليونا"),
    Scale(1_000_000_000, "مليار", "ملياران", "مليارات", "مليارا"),
    Scale(1_000_000, "مليون", "مليونان", "ملايين", "مليونا"),
    Scale(1_000, "ألف", "ألفان", "آلاف", "ألفا"),
)


def _below_hundred(value: int) -> str:
    """1..99 without any scale."""
    if value == 0:
        return ""
    if value < 10:
        return ONES[value]
    if value < 20:
        return TEENS[value - 10]
    tens, ones = divmod(value, 10)
    if ones == 0:
        return TENS[tens]
    return f"{ONES[ones]} و{TENS[tens]}"


def _below_thousand(value: int) -> str:
    """1..999, the group that carries the hundreds."""
    if value == 0:
        return ""
    hundreds, rest = divmod(value, 100)
    parts: list[str] = []
    if hundreds:
        parts.append(HUNDREDS[hundreds])
    if rest:
        parts.append(_below_hundred(rest))
    return " و".join(parts)


def scale_word(scale: Scale, count: int, *, construct: bool) -> str:
    """The scale word for ``count`` of ``scale``.

    ``construct`` is True when the phrase continues with a counted noun, which
    is when the dual loses its final noon (``ألفا جنيه``).
    """
    if count == 1:
        return scale.singular
    if count == 2:
        return scale.accusative if construct else scale.dual
    if 3 <= count <= 10:
        return scale.plural
    return scale.singular


def int_to_words(value: int, *, construct_last: bool = False) -> str:
    """An integer in Arabic words, 0 to just under a quadrillion.

    ``construct_last`` is for the caller that will put a counted noun right
    after the number: it turns a lone dual scale word into its construct form
    (``ألفا`` for ``ألفان``), which is what "ألفا جنيه" needs. A dual that is
    followed by another number keeps its dual form: 2005 is "ألفان وخمسة".
    """
    if not isinstance(value, int):
        raise TypeError("int_to_words takes an int")
    if value < 0:
        raise ValueError("negative values are handled by raqam.amount, not here")
    if value == 0:
        return ONES[0]
    if value >= 1_000 * SCALES[0].value:
        raise ValueError(f"{value} is too large: the largest scale is {SCALES[0].singular}")

    groups: list[tuple[Scale, int]] = []
    remainder = value
    for scale in SCALES:
        count, remainder = divmod(remainder, scale.value)
        if count:
            groups.append((scale, count))

    parts: list[str] = []
    for scale, count in groups:
        # Only a lone dual scale word directly in front of the noun is in
        # construct state: 2000 -> ألفا جنيه, but 2005 -> ألفان وخمسة.
        alone = count == 2 and not remainder and len(groups) == 1
        construct = construct_last and alone
        head = _below_thousand(count) if count < 1000 else int_to_words(count)
        if count in (1, 2):
            parts.append(scale_word(scale, count, construct=construct))
        else:
            parts.append(f"{head} {scale_word(scale, count, construct=construct)}")
    if remainder:
        parts.append(_below_thousand(remainder))
    return " و".join(parts)
