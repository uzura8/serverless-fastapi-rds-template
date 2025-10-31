def format_planning_label(code: str, is_short: bool = False) -> str:
    """
    planning_code (例: "20250450") からラベルを生成します。

    Args:
        code (str): 企画コード（末尾に'0'付与済み）
        is_short (bool): True の場合は短縮ラベルを、False の場合はフルラベルを返す

    Returns:
        str: フルラベルまたは短縮ラベル

    Examples:
        >>> format_planning_label("20250450")
        '2025年4月5回'
        >>> format_planning_label("20250450", is_short=True)
        '4月5回'
    """
    s = code.strip()
    if len(s) < 7:
        raise ValueError(f"planning code は少なくとも7文字必要です: {code!r}")

    year = s[0:4]
    month_num = int(s[4:6])  # '04' -> 4
    cycle = s[6]            # '5' -> 5回目

    full_label = f"{year}年{month_num}月{cycle}回"
    short_label = f"{month_num}月{cycle}回"
    return short_label if is_short else full_label


def expand_planning_format(short: str, base: str) -> str:
    """
    短縮形の企画回(short) と基準となる通常の企画回(base) から、
    拡張した通常の企画回 (YYYYMMWW) を返す。

    - short: 3桁 (MMW) の文字列
        MM = 01～12 の月
        W  = 1～5 の回数インデックス（第何回か）
        例: "051" → 5月第1回, "053" → 5月第3回
    - base: 8桁 (YYYYMMWW) の文字列
        YYYY = 西暦年
        MM   = 01～12 の月
        WW   = 10,20,30,40,50 の回数コード
        例: "20251220" → 2025年12月第2回

    年の補完ルール:
    1. 基本的に base と同じ年を使う
    2. short の月が 01～03 かつ base の月が 10～12 の場合は、base の翌年を使う
    """
    # バリデーション
    if not (isinstance(short, str) and len(short) == 3 and short.isdigit()):
        raise ValueError(f"short は3桁の数字文字列 (MMW) である必要があります: {short!r}")
    if not (isinstance(base, str) and len(base) == 8 and base.isdigit()):
        raise ValueError(f"base は8桁の数字文字列 (YYYYMMWW) である必要があります: {base!r}")

    base_year = int(base[0:4])
    base_month = int(base[4:6])
    short_month = int(short[0:2])
    week_idx = int(short[2])  # 1～5

    # 年の決定
    if 1 <= short_month <= 3 and 10 <= base_month <= 12:
        year = base_year + 1
    else:
        year = base_year

    # 週コード(WW) に展開 (1→10, 2→20, …, 5→50)
    week_code = week_idx * 10

    return f"{year:04d}{short_month:02d}{week_code:02d}"


def catalog_priority(code: str | int) -> int:
    """
    カタログコードの優先順位を数値化。
    """
    code = int(code) if isinstance(code, str) else code
    if code == 2:
        return 3
    if code == 3:
        return 2
    return 1


def should_update_item(
    prev_planning_code: str,
    prev_catalog_code: str,
    incoming_planning_code: str,
    incoming_catalog_code: str
) -> bool:
    prev_pl = int(prev_planning_code or 0)
    prev_cat = int(prev_catalog_code or 0)
    inc_pl = int(incoming_planning_code or 0)
    inc_cat = int(incoming_catalog_code or 0)
    if inc_pl <= 0:
        return False
    if inc_pl > prev_pl:
        return True
    return (
        inc_pl == prev_pl
        and catalog_priority(inc_cat) > catalog_priority(prev_cat)
    )
