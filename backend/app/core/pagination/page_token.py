from __future__ import annotations

from app.utils.encoding import b64u_encode, b64u_decode, Base64UrlDecodeError


class PageTokenError(ValueError):
    pass


def encode_page_token(last_id: int) -> str:
    if last_id < 1:
        raise PageTokenError("last_id must be >= 1")
    nbytes = (last_id.bit_length() + 7) // 8
    return b64u_encode(last_id.to_bytes(nbytes, "big"))


def decode_page_token(token: str) -> int:
    try:
        raw = b64u_decode(token)
        last_id = int.from_bytes(raw, "big")
        if last_id < 1:
            raise PageTokenError("invalid pageToken")
        return last_id
    except Base64UrlDecodeError as e:
        raise PageTokenError("invalid pageToken") from e
