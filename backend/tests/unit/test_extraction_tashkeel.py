"""The tashkeel set (S-11 round 4; the tashkeel rule of [DOC r31]): each Arabic diacritic in it is removed wherever it
sits, and nothing else is touched: no letter, hamza form, tatweel, digit, punctuation or Latin character. Each case
builds its text from code points, so the source shows which characters it holds; synthetic text only (R-10)."""

import unicodedata

import pytest

from libtool.extraction.tashkeel import TASHKEEL, strip_tashkeel

BEH, TEH = 0x0628, 0x062A


def _text(*codes: int) -> str:
    return "".join(map(chr, codes))


def test_the_set_is_the_tanwin_forms_the_short_vowels_shadda_sukun_and_the_superscript_alef() -> None:
    assert [unicodedata.name(chr(code)) for code in TASHKEEL] == [
        "ARABIC FATHATAN",
        "ARABIC DAMMATAN",
        "ARABIC KASRATAN",
        "ARABIC FATHA",
        "ARABIC DAMMA",
        "ARABIC KASRA",
        "ARABIC SHADDA",
        "ARABIC SUKUN",
        "ARABIC LETTER SUPERSCRIPT ALEF",  # the dagger alef: a vowel sign of category Mn, despite its name
    ]
    assert {unicodedata.category(chr(code)) for code in TASHKEEL} == {"Mn"}


@pytest.mark.parametrize("code", TASHKEEL)
def test_each_mark_is_removed_wherever_it_sits(code: int) -> None:
    assert strip_tashkeel(_text(code, BEH, code, code, TEH, code)) == _text(BEH, TEH)


@pytest.mark.parametrize(
    "kept",
    [
        _text(0x0623, 0x0625, 0x0622, 0x0624, 0x0626, 0x0621),  # the hamza forms, precomposed
        _text(0x0627, 0x0654, 0x0627, 0x0655, 0x0627, 0x0653, 0x0648, 0x0654, 0x064A, 0x0654),  # and decomposed
        _text(BEH, 0x065F, BEH, 0x0656, BEH, 0x065E),  # a wavy hamza below; vowel signs of other orthographies
        _text(0x0649, 0x0629, 0x0671, 0x06BE),  # alef maksura, teh marbuta, alef wasla, heh doachashmee
        _text(BEH, 0x0640, 0x0640, TEH),  # tatweel
        _text(0x0661, 0x0664, 0x0664, 0x0665, 0x0647, 0x0640, 0x0020, 0x060C),  # digits, the Hijri marker, a comma
        "1445 AH / 2024 AD, Title: Café",  # Latin letters, an accent, digits, punctuation
    ],
)
def test_nothing_else_is_touched(kept: str) -> None:
    assert strip_tashkeel(kept) == kept
