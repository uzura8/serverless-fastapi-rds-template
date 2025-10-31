import pytest

from app.utils.cast import (
    parse_optional_int,
    parse_optional_bool,
    parse_optional_float,
    make_zero_filler,
    make_suffix_appender,
)

# parse_optional_int tests


def test_parse_optional_int_with_valid_int():
    assert parse_optional_int("123") == 123
    assert parse_optional_int("  45 ") == 45


def test_parse_optional_int_empty_or_whitespace():
    assert parse_optional_int("") is None
    assert parse_optional_int("   ") is None


def test_parse_optional_int_invalid_raises():
    with pytest.raises(ValueError):
        parse_optional_int("abc")

# parse_optional_bool tests


def test_parse_optional_bool_with_valid_values():
    assert parse_optional_bool("1") is True
    assert parse_optional_bool("0") is False
    # non-zero also True
    assert parse_optional_bool("2") is True
    assert parse_optional_bool(" 1 ") is True


def test_parse_optional_bool_empty_or_whitespace():
    assert parse_optional_bool("") is None
    assert parse_optional_bool("   ") is None


def test_parse_optional_bool_invalid_raises():
    with pytest.raises(ValueError):
        parse_optional_bool("yes")

# parse_optional_float tests


def test_parse_optional_float_with_valid_float():
    assert parse_optional_float("3.14") == pytest.approx(3.14)
    assert parse_optional_float("  2.0 ") == pytest.approx(2.0)


def test_parse_optional_float_empty_or_whitespace():
    assert parse_optional_float("") is None
    assert parse_optional_float("   ") is None


def test_parse_optional_float_invalid_raises():
    with pytest.raises(ValueError):
        parse_optional_float("abc.def")

# make_zero_filler tests


def test_make_zero_filler_padding_and_none():
    filler = make_zero_filler(4)
    assert filler("1") == "0001"
    assert filler(" 2 ") == "0002"
    assert filler("") is None
    assert filler("   ") is None

# make_suffix_appender tests


def test_make_suffix_appender_appends_and_none():
    appender = make_suffix_appender("_end")
    assert appender("abc") == "abc_end"
    assert appender(" abc ") == "abc_end"
    assert appender("") is None
    assert appender("   ") is None
