import pytest
from app.utils.string import to_singlebyte, to_doublebyte, parse_zero_filled, append_suffix


def test_to_singlebyte_with_fullwidth_characters():
    text = "１２３ＡＢＣａｂｃ！＠＃　"
    # 全角数字・英字・記号・空白が半角に
    assert to_singlebyte(text) == "123ABCabc!@# "
    # ASCII はそのまま
    ascii_text = "Hello World!"
    assert to_singlebyte(ascii_text) == ascii_text


def test_to_doublebyte_with_halfwidth_characters():
    text = "123ABCabc!@# "
    # 半角数字・英字・記号・空白が全角に
    assert to_doublebyte(text) == "１２３ＡＢＣａｂｃ！＠＃　"
    # 全角はそのまま
    fullwidth_text = "１２３ＡＢＣ！＠＃　"
    assert to_doublebyte(fullwidth_text) == fullwidth_text


@pytest.mark.parametrize(
    "input_str, width, expected",
    [
        ("2", 3, "002"),           # 通常の数字
        (" 2 ", 3, "002"),        # 前後の空白除去
        ("0001", 4, "0001"),      # すでに幅以上
        ("abc", 5, "00abc"),      # 数字以外もゼロ埋め
        ("   ", 5, None),           # 空文字は None
        ("", 3, None),              # 空文字は None
    ],
)
def test_parse_zero_filled(input_str, width, expected):
    assert parse_zero_filled(input_str, width) == expected


@pytest.mark.parametrize(
    "value, suffix, expected",
    [
        ("abc", "_s", "abc_s"),    # 通常ケース
        (" abc ", "0", "abc0"),    # 空白除去
        ("", "x", None),             # 空文字 -> None
        ("   ", "y", None),          # 空白のみ -> None
    ],
)
def test_append_suffix(value, suffix, expected):
    assert append_suffix(value, suffix) == expected
