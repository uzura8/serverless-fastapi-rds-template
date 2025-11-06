import pytest

from app.utils.service import (
    make_planning_code_normalizer,
    format_planning_label,
    expand_planning_format,
    catalog_priority,
    should_update_item,
)


def test_returns_callable():
    caster = make_planning_code_normalizer()
    assert callable(caster)


@pytest.mark.parametrize(
    "raw, expected",
    [
        # 8桁かつ末尾0 → そのまま
        ("20250450", "20250450"),
        (" 20250450 ", "20250450"),
    ],
)
def test_valid_8digits_tail0_ok(raw, expected):
    caster = make_planning_code_normalizer()
    assert caster(raw) == expected


@pytest.mark.parametrize(
    "raw, expected",
    [
        # 7桁 → 末尾に '0' を付与
        ("2025045", "20250450"),
        ("0000000", "00000000"),
        (" 0202504 ", "02025040"),
    ],
)
def test_valid_7digits_appends_zero(raw, expected):
    caster = make_planning_code_normalizer()
    assert caster(raw) == expected


@pytest.mark.parametrize(
    "raw",
    [
        # 8桁だが末尾が0以外 → ValueError
        "20250451",
        # 7/8桁以外の純数字 → ValueError
        "202511",      # 6桁
        "0",           # 1桁
        "202504500",   # 9桁
        "202504501",   # 9桁(末尾1)
    ],
)
def test_numeric_but_invalid_format_raises_value_error(raw):
    caster = make_planning_code_normalizer()
    with pytest.raises(ValueError):
        caster(raw)


@pytest.mark.parametrize(
    "raw",
    [
        "", "   ", "abc", "20-250450",
    ],
)
def test_non_digit_or_empty_returns_none(raw):
    caster = make_planning_code_normalizer()
    assert caster(raw) is None


def test_format_planning_label_full():
    # 正常系: フルラベル
    assert format_planning_label("20250450") == "2025年4月5回"


def test_format_planning_label_short():
    # 正常系: 短縮ラベル
    assert format_planning_label("20250450", is_short=True) == "4月5回"


def test_format_planning_label_invalid_length():
    # 異常系: 長さ不足
    with pytest.raises(ValueError):
        format_planning_label("123")


# expand_planning_format のテスト
@pytest.mark.parametrize(
    "short, base, expected",
    [
        ("051", "20251220", "20250510"),  # 同年5月第1回
        ("053", "20251220", "20250530"),  # 同年5月第3回
        ("023", "20250640", "20250230"),  # 同年2月第3回
        ("103", "20250640", "20251030"),  # 同年10月第3回
        ("012", "20251220", "20260120"),  # 翌年1月第2回
    ],
)
def test_expand_planning_format_valid(short, base, expected):
    assert expand_planning_format(short, base) == expected


def test_expand_planning_format_invalid_short():
    # 異常系: short の形式不正
    with pytest.raises(ValueError):
        expand_planning_format("05", "20251220")


def test_expand_planning_format_invalid_base():
    # 異常系: base の形式不正
    with pytest.raises(ValueError):
        expand_planning_format("051", "2025122")


# catalog_priority のテスト
def test_catalog_priority_for_code_2_and_3():
    assert catalog_priority("2") == 3
    assert catalog_priority(2) == 3
    assert catalog_priority("3") == 2
    assert catalog_priority(3) == 2


def test_catalog_priority_default():
    for code in ["1", 1, "4", 5, 0]:
        assert catalog_priority(code) == 1


# should_update_item のテスト
@pytest.mark.parametrize(
    "incoming_planning_code,incoming_catalog_code,prev_planning_code,prev_catalog_code,expected",
    [
        # 1) 企画回が新しい → 更新
        ("20250450", "001", "20250350", "001", True),
        # 2) 企画回が古い → 更新しない
        ("20250350", "001", "20250450", "001", False),

        # 3) 企画回が同じ → カタログ優先度で判定
        #   ルール: 002(=コトコト)が最優先、003(Kinari)が次、その他は低優先
        ("20250450", "002", "20250450", "003", True),   # 高 > 低 → 更新
        ("20250450", "003", "20250450", "002", False),  # 低 < 高 → 更新しない
        ("20250450", "001", "20250450", "001", False),  # 同点 → 更新しない

        # 4) prev_planning_code が None → 文字列比較で "" 扱い、incoming があれば更新
        ("20250110", "001", None, "001", True),

        # 5) 両方 None（企画回同点）→ カタログ優先度のみで判定
        (None, "002", None, "003", True),   # 高 > 低
        (None, "003", None, "002", False),  # 低 < 高
        (None, "001", None, "001", False),  # 同点

        # 6) カタログが None の扱い（最低優先 ＝ 1 想定）
        ("20250450", None, "20250450", "003", False),  # 1 < 2 → 更新しない
        ("20250450", "002", "20250450", None, True),   # 3 > 1 → 更新
    ],
)
def test_should_update_item(incoming_planning_code, incoming_catalog_code,
                            prev_planning_code, prev_catalog_code, expected):
    got = should_update_item(
        incoming_planning_code=incoming_planning_code,
        incoming_catalog_code=incoming_catalog_code,
        prev_planning_code=prev_planning_code,
        prev_catalog_code=prev_catalog_code,
    )
    assert got == expected
