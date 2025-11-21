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

        is_renew_planning_item = should_update_item(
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
        sub_cols = {
            "lead",
            "image_code",
            "deliv_temp_type",
        }
        conditional_update_cols = set()
        skip_update_cols: set[str] = set()
        allow = False

        # 更新時
        if prev is not None:
            # is_renew_planning_item が True の場合
            #   全てのcols(main_cols + sub_cols)を更新許可。ただし payload の sub_cols が None の場合は更新しない
            # is_renew_planning_item が False の場合でも
            #  prev の sub_cols が空なら sub_cols のみ更新を許可
            if is_renew_planning_item:
                conditional_update_cols = main_cols.union(sub_cols)
                allow = True

                # sub_cols については payload が None の場合は更新しない
                for col in sub_cols:
                    if payload.get(col) is None:
                        conditional_update_cols.discard(col)

            else:
                # 企画優先度的には更新しないが、
                # prev 側の sub_cols が空なら「その sub_cols だけ」埋めたいケース
                for col in sub_cols:
                    if (
                        payload.get(col) is not None
                        and getattr(prev, col) in (None, "", 0)
                    ):
                        conditional_update_cols.add(col)

                if conditional_update_cols:
                    allow = True

                    # main_cols と、「今回埋めない sub_cols」はスキップ
                    skip_update_cols = (
                        main_cols | (sub_cols - conditional_update_cols)
                    )
                else:
                    allow = False

            # 更新不要の場合は保存済みのものを返す
            if not allow and not conditional_update_cols:
                return prev

        # 実更新
        return await self.upsert_serial(
            payload,
            pk_field="code",
            skip_update_cols=skip_update_cols,
            allow_conditional_update=allow,
            conditional_update_cols=conditional_update_cols,
            flush_on_create=flush_on_create,
            lock_existing=True,
        )
