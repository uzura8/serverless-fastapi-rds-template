# app/schemas/common/query.py
from enum import IntEnum
from typing import Annotated
from fastapi import Query, Depends


class WithDetail(IntEnum):
    off = 0
    on = 1


def with_detail_flag_dep(*, description: str = "1 のとき詳細情報を含める"):
    async def _dep(
        with_detail: Annotated[
            # int,
            WithDetail,
            Query(
                alias="withDetail",
                description=description,
                examples=[1],
                ge=0,
                le=1,
            ),
        ] = WithDetail.off,
    ) -> bool:
        return with_detail == WithDetail.on

    return Depends(_dep)


# description を上書きしない場合はこちらを使う
WithDetailFlag = with_detail_flag_dep()
