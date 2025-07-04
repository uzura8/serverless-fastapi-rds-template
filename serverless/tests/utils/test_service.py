import pytest

from app.utils.service import (
    format_planning_label,
    expand_planning_format,
    catalog_priority,
    should_update_item,
)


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

def test_should_update_item_incoming_nonpositive():
    # incoming_pl <= 0 の場合は False
    assert not should_update_item("20250110", "1", "0", "1")
    assert not should_update_item("20250110", "1", "", "1")


def test_should_update_item_higher_planning():
    # inc_pl > prev_pl により True
    assert should_update_item("20250110", "1", "20250210", "1")


def test_should_update_item_same_planning_higher_catalog_priority():
    # 同一企画回かつ incoming カタログ優先度高い場合 True
    # prev_catalog=3(priority=2), incoming_catalog=2(priority=3)
    assert should_update_item("20250120", "3", "20250120", "2")


def test_should_update_item_same_planning_lower_or_equal_catalog_priority():
    # 同一企画回だが incoming カタログ優先度低いか同等 -> False
    assert not should_update_item("20250120", "2", "20250120", "3")
    assert not should_update_item("20250120", "1", "20250120", "1")
