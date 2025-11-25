from types import SimpleNamespace
import pytest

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
async def test_chunk_commit_and_caching(tmp_path, monkeypatch):
    # schema / mapper は軽量化
    class PassSchema:
        def __init__(self, **kw):
            self.__dict__.update(kw)
            # テスト入力に catalog_item_code が無い場合は item_code を使う
            if "catalog_item_code" not in self.__dict__:
                self.catalog_item_code = self.__dict__.get("item_code")

        def model_dump(self, exclude_none=False):
            return dict(self.__dict__)

    monkeypatch.setattr(imp_mod, "WebcataItemRecordSchema",
                        PassSchema, raising=True)

    # 置換：mapper の monkeypatch
    mapper_name = None
    for name in (
        "to_item_upsert_payload_from_record",
        "map_planning_record_to_item_payload",
        "map_from_planning_catalog_item",  # 万一残っていれば
    ):
        if hasattr(imp_mod, name):
            mapper_name = name
            break
    assert mapper_name, "mapper function not found in importer.py"

    # 3引数（または可変長）で受ける
    monkeypatch.setattr(
        imp_mod,
        mapper_name,
        lambda rec, *args, **kwargs: {"code": rec.item_code, "dummy": 1},
        raising=True,
    )

    # Session / Engine 差し替え
    fake_sess = _FakeSession()
    fake_engine = _FakeEngine()
    monkeypatch.setattr(imp_mod, "AsyncSessionLocal",
                        lambda: fake_sess, raising=True)
    monkeypatch.setattr(imp_mod, "async_engine", fake_engine, raising=True)

    # Repo フェイク（呼び回数を記録）
    plan_calls, cat_calls, pc_calls, item_calls, pci_calls = [], [], [], [], []

    class PlanRepo:
        def __init__(self, s): ...

        async def get_or_create(self, p, *, flush_on_create=False, **_):
            plan_calls.append(p)

    class CatRepo:
        def __init__(self, s): ...

        async def get_or_create(self, c, *, flush_on_create=False, **_):
            cat_calls.append(c)

    class PlanCatRepo:
        def __init__(self, s):
            self.ids = {}
            self.next_id = 1

        async def get_or_create(self, p, c, *, flush_on_create=False, **_):
            key = (p, c)
            if key not in self.ids:
                self.ids[key] = self.next_id
                self.next_id += 1
            pc_calls.append(key)
            return SimpleNamespace(id=self.ids[key])

    class ItemRepo:
        def __init__(self, s): ...

        async def upsert_from_payload(
            self, payload, *, lock_existing=True, skip_update_cols=None, **kwargs
        ):
            item_calls.append((payload["code"], tuple(skip_update_cols or ())))
            return SimpleNamespace(code=payload["code"])

    class PlanCatItemRepo:
        def __init__(self, s): ...

        async def upsert(
            self, payload, *, lock_existing=True, skip_update_cols=None, **kwargs
        ):
            pci_calls.append(
                (payload["planning_catalog_id"], payload["item_code"]))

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

    monkeypatch.setattr(imp_mod, "PlanningRepository", PlanRepo, raising=True)
    monkeypatch.setattr(imp_mod, "CatalogRepository", CatRepo, raising=True)
    monkeypatch.setattr(imp_mod, "PlanningCatalogRepository",
                        PlanCatRepo, raising=True)
    monkeypatch.setattr(imp_mod, "PlanningCatalogItemRepository",
                        PlanCatItemRepo, raising=True)
    monkeypatch.setattr(imp_mod, "ItemRepository", ItemRepo, raising=True)
    monkeypatch.setattr(imp_mod, "PlanningItemRepository",
                        PlanItemRepo, raising=True)

    # データ: p/c の重複を混ぜてキャッシュ動作を見る
    records = [
        {"planning_code": "20250450", "catalog_code": "002",
            "item_code": "A01", "catalog_item_code": "A01"},
        {"planning_code": "20250450", "catalog_code": "002",
            "item_code": "A02", "catalog_item_code": "A02"},
        {"planning_code": "20250450", "catalog_code": "003",
            "item_code": "B01", "catalog_item_code": "B01"},
        {"planning_code": "20250451", "catalog_code": "002",
            "item_code": "C01", "catalog_item_code": "C01"},
    ]

    imp = WebcataItemsImporter(file_path=tmp_path / "dummy.csv", chunk_size=2)
    imp.session = fake_sess  # ★コレが必要
    imp._set_repos()
    await imp._import_in_chunks(records)
    await imp._cleanup()

    # チャンクごとに begin（2件×2チャンク）
    assert fake_sess.begin_count == 2

    # planning_code はユニーク毎に1回
    assert set(plan_calls) == {"20250450", "20250451"}
    # catalog_code もユニーク毎に1回
    assert set(cat_calls) == {"002", "003"}

    # (p,c) 組は 3 種
    assert len({tuple(x) for x in pc_calls}) == 3

    # item / pc_item は全行分
    assert len(item_calls) == 4
    assert len(pci_calls) == 4

    # cleanup 済
    assert fake_engine.disposed is True
    assert fake_sess.closed is True
