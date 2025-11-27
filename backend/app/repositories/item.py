from sqlalchemy.ext.asyncio import AsyncSession
from app.schemas.payloads.item import ItemUpsertPayload
from app.models import ItemModel
from app.utils.service import should_update_item
from .base import BaseRepository


class ItemRepository(BaseRepository[ItemModel]):
    _UNIQUE = ("code",)

    def __init__(self, session: AsyncSession):
        super().__init__(ItemModel, session, computed_fields={"label"})

    async def upsert_from_payload(
        self,
        data: ItemUpsertPayload,
        *,
        flush_on_create: bool = False
    ) -> ItemModel:
        """
        - PK 'code' で探索（identify="code"）
        - label 系は常にスキップ（印刷用ラベルは別ロジックで決まる想定）
        - last_* は should_update_item の判定で条件更新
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
            return res.obj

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
            return prev  # 無更新

        res = await self.save(
            payload,
            identify="code",
            if_exists="update_only",
            update_cols=update_cols,
            null_policy="ignore",
            lock_existing=True,
            flush_on_create=flush_on_create,
        )
        return res.obj  # UpsertResult が欲しければ res を返してOK
