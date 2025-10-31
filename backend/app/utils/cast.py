from typing import Optional, Callable
from functools import partial
from app.utils.string import (
    parse_zero_filled,
    append_suffix,
)


def parse_optional_int(v: str) -> Optional[int]:
    v = v.strip()
    if not v:
        return None
    return int(v)


def parse_optional_bool(v: str) -> Optional[bool]:
    v = v.strip()
    if not v:
        return None
    # "0"→False, "1"→True と仮定
    return bool(int(v))


def parse_optional_float(v: str) -> Optional[float]:
    v = v.strip()
    if not v:
        return None
    return float(v)


def make_zero_filler(width: int) -> Callable[[str], Optional[str]]:
    """
    width 桁でゼロ埋めする関数を返すファクトリ
    """
    return partial(parse_zero_filled, width=width)


def make_suffix_appender(suffix: str) -> Callable[[str], Optional[str]]:
    return partial(append_suffix, suffix=suffix)
