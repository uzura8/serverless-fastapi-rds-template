from sqlalchemy.ext.asyncio import AsyncSession
from app.schemas.payloads.item import ItemUpsertPayload
from app.models import ItemModel
from app.utils.service import should_update_item
from .base import BaseRepository


class ItemRepository(BaseRepository[ItemModel]):
    _UNIQUE = ("code")

    def __init__(self, session: AsyncSession):
        super().__init__(ItemModel, session, computed_fields={"label"})

    async def upsert_from_payload(
        self, data: ItemUpsertPayload, *, flush_on_create: bool = False
    ) -> ItemModel:
        """
        - PK 'code' で探索
        - ラベル系は常にスキップ（印刷用ラベルは別ロジックで決まる想定）
        - 優先度系（last_planning_code / last_catalog_code / last_catalog_item_code）は
          should_update_item の判定に従って条件付きで更新
        """
        payload = self._filter_payload(data)
        code = payload.get("code")

        # 既存の優先度を一度だけ取得（判定用）
        prev = await self.session.get(ItemModel, code) if code is not None else None

        allow = should_update_item(
            incoming_planning_code=payload.get("last_planning_code"),
            incoming_catalog_code=payload.get("last_catalog_code"),
            prev_planning_code=prev.last_planning_code if prev else None,
            prev_catalog_code=prev.last_catalog_code if prev else None,
        )

        # ラベル系は常にスキップ
        # skip_update_cols: Sequence[str] = ("label", "label_for_printing")

        # 優先度系は条件付き
        conditional_update_cols = {
            "label_for_printing",
            "last_planning_code",
            "last_catalog_code",
            "last_catalog_item_code",
            "price_inc_tax",
            "price_ex_tax",
            "lead",
            "image_code",
            "deliv_temp_type",
        }

        # 実更新
        return await self.upsert_serial(
            payload,
            pk_field="code",
            # skip_update_cols=skip_update_cols,
            allow_conditional_update=allow,
            conditional_update_cols=conditional_update_cols,
            flush_on_create=flush_on_create,
            lock_existing=True,
        )
