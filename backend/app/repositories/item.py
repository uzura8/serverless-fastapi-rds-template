from typing import Any, Tuple
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import aliased
from app.schemas.payloads.item import ItemUpsertPayload
from app.models import ItemModel
from app.utils.service import should_update_item
from app.schemas.common.pagination import Order
from app.schemas.item import SortKey
from .base import BaseRepository


class ItemRepository(BaseRepository[ItemModel]):
    _UNIQUE = ("code",)

    def __init__(self, session: AsyncSession):
        super().__init__(ItemModel, session, computed_fields={"label"})

    def build_list_query(
        self,
        *,
        sort: SortKey = "code",
        order: Order = "asc",
    ):
        i = aliased(ItemModel)

        stmt = (
            select(
                i.code.label("code"),
                i.label.label("label"),
                i.label_for_printing.label("label_for_printing"),
                i.lead.label("lead"),
                i.image_code.label("image_code"),
                i.deliv_temp_type.label("deliv_temp_type"),
                i.price_inc_tax.label("price_inc_tax"),
                i.price_ex_tax.label("price_ex_tax"),
                i.last_planning_code.label("last_planning_code"),
                i.last_catalog_code.label("last_catalog_code"),
                i.last_catalog_item_code.label("last_catalog_item_code"),
            )
            .select_from(i)
        )

        column_map: dict[SortKey, Any] = {
            "code": i.code,
        }
        if sort in column_map:
            col = column_map[sort]
            stmt = stmt.order_by(col.desc() if order == "desc" else col.asc())
        return stmt

    async def upsert_from_payload(
        self,
        data: ItemUpsertPayload,
        *,
        flush_on_create: bool = False
    ) -> Tuple[ItemModel, bool]:
        """
        PK 'code' をキーに Item を upsert する。

        挙動:
        - code が存在しない場合: INSERT（新規作成）
        - code が存在する場合: 企画優先度や空欄補完ルールに従い UPDATE（または無更新）

        Args:
            data: upsert 用の payload
            flush_on_create: 新規作成時に flush するかどうか

        Returns:
            tuple[ItemModel, bool]:
                - ItemModel: upsert 後の Item
                - created: 今回の呼び出しで **新規作成(INSERT)** された場合 True。
                           既存行の UPDATE / 無更新 の場合は False。

        Notes:
            - created は「今回 INSERT されたかどうか」だけを表す（更新されたかどうかは表さない）。
            - label 系は常に更新対象外（印刷用ラベルは別ロジックで決定する想定）。
            - last_* は should_update_item の判定で条件更新する。
        """
        payload = self._filter_payload(data)
        code = payload.get("code")

        prev = await self.session.get(ItemModel, code) if code is not None else None

        if prev is None:
            res = await self.save(
                payload,
                identify="code",
                lock_existing=True,
                flush_on_create=flush_on_create,
            )
            return res.obj, True

        # 企画優先度の比較（prev が無ければ True 扱いでOK）
        is_renew = should_update_item(
            incoming_planning_code=payload.get("last_planning_code"),
            incoming_catalog_code=payload.get("last_catalog_code"),
            prev_planning_code=prev.last_planning_code if prev else None,
            prev_catalog_code=prev.last_catalog_code if prev else None,
        )

        main_cols = {
            "label_for_printing",
            "last_planning_code",
            "last_catalog_code",
            "last_catalog_item_code",
            "price_inc_tax",
            "price_ex_tax",
        }
        sub_cols = {"lead", "image_code", "deliv_temp_type"}

        # 更新対象カラムの決定
        update_cols: set[str] = set()

        update_cols: set[str] = set()
        if is_renew:
            # main + sub を原則更新。ただし sub は payload が None なら更新しない
            update_cols = main_cols | {
                c for c in sub_cols if payload.get(c) is not None}
        else:
            # 優先度的には更新しないが、prev 側の sub が空欄なら埋めたい
            for c in sub_cols:
                if payload.get(c) is not None and getattr(prev, c) in (None, "", 0):
                    update_cols.add(c)

        if not update_cols:
            return prev, False  # 無更新

        res = await self.save(
            payload,
            identify="code",
            if_exists="update_only",
            update_cols=update_cols,
            null_policy="ignore",
            lock_existing=True,
            flush_on_create=flush_on_create,
        )
        return res.obj, False  # UpsertResult が欲しければ res を返してOK
