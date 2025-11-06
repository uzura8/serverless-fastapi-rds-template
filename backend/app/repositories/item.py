from typing import Sequence
from sqlalchemy.ext.asyncio import AsyncSession
from app.schemas.payloads.item import ItemUpsertPayload
from app.models import ItemModel
from app.utils.service import should_update_item
from .base import BaseRepository


PRIORITY_KEYS = frozenset({
    "last_planning_code",
    "last_catalog_code",
    "last_catalog_item_code",
})
MODEL_COLS = frozenset(ItemModel.__mapper__.c.keys())


class ItemRepository(BaseRepository[ItemModel]):
    def __init__(self, session: AsyncSession):
        super().__init__(ItemModel, session)

    async def upsert_from_payload(
        self,
        data: ItemUpsertPayload,
        *,
        skip_update_cols: Sequence[str] | None = None,
        lock_existing: bool = True,
    ) -> ItemModel:
        """
        Item(code) を upsert。更新は基本「差分があれば反映」。
        ただし last_* は (planning_code, catalog_priority) が“より新しい”時だけ更新。
        - 企画回: 8桁ゼロ埋めの辞書順で判定（CSV側で正規化済み前提）
        - カタログ: コトコト(002) > Kinari(003) > その他、同点は据え置き
        - Tx/rollback は呼び出し側で制御（ここではしない）
        """
        payload = self._filter_payload(data)  # model にあるフィールドのみを抽出
        code = payload.get("code")
        if not code:
            raise ValueError("Item.code is required")

        # 既存取得（必要なら行ロック）
        if lock_existing:
            item = await self.get_one_for_update(ItemModel.code == code)
        else:
            item = await self.session.get(ItemModel, code)

        # 既存なし → 新規（同時挿入は _safe_insert_new が SAVEPOINT で吸収）
        if item is None:
            item = await self._safe_insert_new(payload)
            if item is not None:
                return item
            # 先着が挿入済み。取り直し
            item = await self.session.get(ItemModel, code)
            if item is None:
                raise RuntimeError("race insert failed unexpectedly")

        # 既存あり → 優先度判定して差分更新
        needs_priority_update = should_update_item(
            incoming_planning_code=payload.get("last_planning_code"),
            incoming_catalog_code=payload.get("last_catalog_code"),
            prev_planning_code=item.last_planning_code,
            prev_catalog_code=item.last_catalog_code,
        )

        skip = set(skip_update_cols or ())

        for col in ItemModel.__mapper__.columns:
            key = col.key
            if key == "code":
                continue
            if key in skip:
                continue
            if key not in payload:
                continue

            new_val = payload[key]
            # None で既存値を潰さない方針（消去更新が必要なら別メソッドで）
            if new_val is None:
                continue

            # last_* は「より新しい」時のみ
            if key in PRIORITY_KEYS and not needs_priority_update:
                continue

            if getattr(item, key) != new_val:
                setattr(item, key, new_val)

        # flush/commit/rollback は呼び出し側に任せる
        return item
