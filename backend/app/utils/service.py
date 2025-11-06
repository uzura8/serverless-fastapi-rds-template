from typing import Optional, Callable


def make_planning_code_normalizer() -> Callable[[str], str | None]:
    """
    許可:
      - 8桁かつ末尾 '0' → そのまま返す
      - 7桁の数字       → 末尾に '0' を付与して 8桁化
    例外:
      - 8桁だが末尾 '0' 以外、または 7/8 桁以外の純数字 → ValueError
    無指定扱い:
      - 空文字/空白のみ/非数字 → None
    """
    def _cast(v: str) -> str | None:
        s = v.strip()
        if not s:
            return None
        if not s.isdigit():
            return None

        n = len(s)
        if n == 7:
            return s + "0"
        if n == 8:
            if not s.endswith("0"):
                raise ValueError(
                    "planning_code must end with '0' when 8 digits.")
            return s

        raise ValueError(
            "planning_code must be 7 or 8 digits (8 must end with '0').")
    return _cast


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


def catalog_priority(code: Optional[str | int]) -> int:
    """
    コトコト(2)=3 > Kinari(3)=2 > その他=1、None/空=0
    """
    if code in (None, ""):
        return 0
    try:
        n = int(code)
    except (TypeError, ValueError):
        return 1  # 不明コードは「その他」扱い
    return 3 if n == 2 else 2 if n == 3 else 1  # 2 > 3 > その他


def should_update_item(
    *,
    incoming_planning_code: Optional[str],
    incoming_catalog_code: Optional[str],
    prev_planning_code: Optional[str],
    prev_catalog_code: Optional[str],
) -> bool:
    # 1) 企画回が新しければ更新
    ip = incoming_planning_code or ""
    pp = prev_planning_code or ""
    if ip != pp:
        return ip > pp  # 8桁固定なら辞書順でOK

    # 2) 企画回が同じなら、カタログ優先度でのみ判定
    in_pri = catalog_priority(incoming_catalog_code)
    prev_pri = catalog_priority(prev_catalog_code)
    return in_pri > prev_pri
