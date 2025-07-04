from typing import Optional
import unicodedata


def to_singlebyte(text: str) -> str:
    """
    マルチバイト文字（主に全角英数字・記号・空白）を
    シングルバイト文字（半角）に変換する。
    """
    return unicodedata.normalize('NFKC', text)


def parse_zero_filled(v: str, width: int) -> Optional[str]:
    """
    文字列 v を strip して、空文字なら None、
    それ以外は width 桁にゼロ埋めして返す。
    例: parse_zero_filled("2", 3) -> "002"
    """
    s = v.strip()
    if not s:
        return None
    return s.zfill(width)


def append_suffix(v: str, suffix: str) -> Optional[str]:
    """
    空文字はそのまま None、それ以外は文字列の末尾に suffix を追加。
    """
    s = v.strip()
    if not s:
        return None
    return s + suffix
