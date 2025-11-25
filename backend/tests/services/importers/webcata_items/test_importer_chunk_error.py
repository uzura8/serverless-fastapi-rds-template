import pytest
from sqlalchemy.exc import SQLAlchemyError

import app.services.importers.webcata_items.importer as imp_mod
from app.services.importers.webcata_items.importer import WebcataItemsImporter


class _FakeSession:
    def __init__(self):
        self.begin_count = 0
        self.closed = False
        self.flush_count = 0
        self.added = []
        self._executed = []

    def begin(self):
        sess = self

        class _Mgr:
            async def __aenter__(self_inner):
                sess.begin_count += 1
                return sess

            async def __aexit__(self_inner, exc_type, exc, tb):
                return False

        return _Mgr()

    async def flush(self, *args, **kwargs):
        self.flush_count += 1

    async def close(self):
        self.closed = True


class _FakeEngine:
    def __init__(self):
        self.disposed = False

    async def dispose(self):
        self.disposed = True


@pytest.mark.asyncio
async def test_chunk_error_marks_unsaved_and_reraises(tmp_path, monkeypatch):

    # Schema / Mapper を軽量化（model_dump を持つ Stub を使う）
    class SchemaStub:
        def __init__(self, **kw):
            # rec.item_code など属性アクセスできるようにする
            self.__dict__.update(kw)

            # テスト入力に catalog_item_code が無いときは item_code を使う
            if "catalog_item_code" not in self.__dict__:
                self.catalog_item_code = self.__dict__.get("item_code")

        def model_dump(self, exclude_none: bool = False):
            d = dict(self.__dict__)
            return {k: v for k, v in d.items() if v is not None} if exclude_none else d

    monkeypatch.setattr(imp_mod, "WebcataItemRecordSchema",
                        SchemaStub, raising=True)

    mapper_name = None
    for name in (
        "to_item_upsert_payload_from_record",
        "map_planning_record_to_item_payload",
    ):
        if hasattr(imp_mod, name):
            mapper_name = name
            break
    assert mapper_name, "mapper function not found in importer.py"

    # 変更後（1引数/3引数どちらで呼ばれてもOKにする）
    def _mapper_stub(rec, *args, **kwargs):
        return {"code": rec.item_code}

    monkeypatch.setattr(imp_mod, mapper_name, _mapper_stub, raising=True)

    # Session / Engine
    fake_sess = _FakeSession()
    fake_engine = _FakeEngine()
    monkeypatch.setattr(imp_mod, "AsyncSessionLocal",
                        lambda: fake_sess, raising=True)
    monkeypatch.setattr(imp_mod, "async_engine", fake_engine, raising=True)

    # フェイク Repositories
    class PlanRepo:
        def __init__(self, s): ...

        async def get_or_create(self, planning_code, *, flush_on_create=False, **_):
            return None  # no-op

    class CatalogRepo:
        def __init__(self, s): ...

        async def get_or_create(self, catalog_code, *, flush_on_create=False, **_):
            return None  # no-op

    class PlanCatRepo:
        def __init__(self, s):
            self._id = 0

        async def get_or_create(self, p, c, *, flush_on_create=False, **_):
            self._id += 1
            return type("PC", (object,), {"id": self._id})()

    class ItemRepo:
        def __init__(self, s): ...

        async def upsert_from_payload(self, payload, *, lock_existing=True, skip_update_cols=None, flush_on_create=False):
            return type("I", (object,), {"code": payload["code"]})()

    # 2 チャンク目で落とす
    class PlanCatItemRepo:
        def __init__(self, s):
            self.calls = 0

        async def upsert(self, data, *, lock_existing=True, skip_update_cols=None, flush_on_create=False):
            self.calls += 1
            if self.calls >= 3:
                from sqlalchemy.exc import SQLAlchemyError
                raise SQLAlchemyError("boom")

    class PlanItemRepo:
        def __init__(self, s):
            ...

        async def upsert_from_payload(
            self,
            payload,
            *,
            lock_existing=True,
            skip_update_cols=None,
            flush_on_create=False,
        ):
            # このテストでは挙動に影響しないので no-op でOK
            return None

    # 差し替え
    monkeypatch.setattr(imp_mod, "PlanningRepository", PlanRepo, raising=True)
    monkeypatch.setattr(imp_mod, "CatalogRepository",
                        CatalogRepo, raising=True)
    monkeypatch.setattr(imp_mod, "PlanningCatalogRepository",
                        PlanCatRepo, raising=True)
    monkeypatch.setattr(imp_mod, "ItemRepository", ItemRepo, raising=True)
    monkeypatch.setattr(imp_mod, "PlanningCatalogItemRepository",
                        PlanCatItemRepo, raising=True)
    monkeypatch.setattr(imp_mod, "PlanningItemRepository",
                        PlanItemRepo, raising=True)  # ← これ追加

    imp = WebcataItemsImporter(file_path=tmp_path / "dummy.csv", chunk_size=2)
    imp.session = fake_sess  # セッション注入
    imp._set_repos()         # これで plan_repo/cat_repo 等を初期化

    records = [
        {"planning_code": "P", "catalog_code": "C",
            "item_code": "X1", "catalog_item_code": "X1"},
        {"planning_code": "P", "catalog_code": "C",
            "item_code": "X2", "catalog_item_code": "X2"},
        {"planning_code": "P", "catalog_code": "C",
            "item_code": "X3", "catalog_item_code": "X3"},
        {"planning_code": "P", "catalog_code": "C",
            "item_code": "X4", "catalog_item_code": "X4"},
    ]

    with pytest.raises(SQLAlchemyError):
        await imp._import_in_chunks(records)
    # _run_async() 経由でないので cleanup は自動では走らない
    await imp._cleanup()  # 後始末（close/dispose を期待どおりに）

    # 失敗したチャンクが _unsaved に入る
    assert {r["item_code"] for r in imp._unsaved} == {"X3", "X4"}

    # cleanup 済み
    assert fake_sess.closed is True
    assert fake_engine.disposed is True
