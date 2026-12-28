from __future__ import annotations

import pytest

from raqam.numbers import SCALES, int_to_words, scale_word


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        (0, "صفر"),
        (1, "واحد"),
        (2, "اثنان"),
        (10, "عشرة"),
        (11, "أحد عشر"),
        (12, "اثنا عشر"),
        (20, "عشرون"),
        (21, "واحد وعشرون"),
        (99, "تسعة وتسعون"),
        (100, "مئة"),
        (101, "مئة وواحد"),
        (200, "مئتان"),
        (999, "تسعمئة وتسعة وتسعون"),
        (1000, "ألف"),
        (2000, "ألفان"),
        (3000, "ثلاثة آلاف"),
        (11000, "أحد عشر ألف"),
        (100000, "مئة ألف"),
        (1000000, "مليون"),
        (2000000, "مليونان"),
        (3000000, "ثلاثة ملايين"),
        (1000000000, "مليار"),
    ],
)
def test_integers(value: int, expected: str) -> None:
    assert int_to_words(value) == expected


def test_construct_last_only_touches_a_lone_dual() -> None:
    assert int_to_words(2000, construct_last=True) == "ألفا"
    assert int_to_words(2005, construct_last=True) == "ألفان وخمسة"
    assert int_to_words(2_000_000, construct_last=True) == "مليونا"


def test_groups_are_joined_with_waw() -> None:
    assert int_to_words(1234) == "ألف ومئتان وأربعة وثلاثون"
    assert int_to_words(1000001) == "مليون وواحد"
    assert int_to_words(2005) == "ألفان وخمسة"


def test_the_dual_scale_loses_its_noon_in_construct_state() -> None:
    # 2000 alone is dual; 2000 followed by a counted noun is accusative.
    assert int_to_words(2000) == "ألفان"
    assert scale_word(SCALES[3], 2, construct=True) == "ألفا"
    assert scale_word(SCALES[3], 2, construct=False) == "ألفان"


def test_scale_forms() -> None:
    thousand = SCALES[3]
    assert scale_word(thousand, 1, construct=True) == "ألف"
    assert scale_word(thousand, 3, construct=True) == "آلاف"
    assert scale_word(thousand, 11, construct=True) == "ألف"


def test_refuses_what_it_cannot_read() -> None:
    with pytest.raises(ValueError):
        int_to_words(-1)
    with pytest.raises(TypeError):
        int_to_words(1.5)  # type: ignore[arg-type]
    with pytest.raises(ValueError):
        int_to_words(10**16)
