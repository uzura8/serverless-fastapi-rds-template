# app/api/tags/_validators.py
from app.core.errors import UnprocessableEntity
from app.models import TagModel


def assert_tag_planning_code_in_range(
    tag: TagModel,
    planning_code: str,
    *,
    message: str = "Tag is not available for the specified planningCode",
) -> None:
    """
    planning_code が tag の期間内、または期間未指定(from/to 両方NULL)であることを保証する。
    期間外なら UnprocessableEntity を投げる。

    - from/to 両方NULL: OK
    - 片方NULL: 下限/上限なしとして扱う（00000000/99999999）
    """
    if tag.planning_code_from is None and tag.planning_code_to is None:
        return

    start = tag.planning_code_from or "00000000"
    end = tag.planning_code_to or "99999999"

    if not (start <= planning_code <= end):
        raise UnprocessableEntity(
            message,
            details={
                "tagId": tag.id,
                "planningCode": planning_code,
                "planningCodeFrom": tag.planning_code_from,
                "planningCodeTo": tag.planning_code_to,
            },
        )
