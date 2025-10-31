# import pytest
# import pytest_asyncio
# from unittest.mock import AsyncMock, MagicMock
#
# import app.repositories.planning_catalog_item as repo_mod
# from app.repositories.planning_catalog_item import PlanningCatalogItemRepository
#
#
# class DummyPCI:
#    """
#    Simple dummy for PlanningCatalogItemModel
#    """
#
#    def __init__(self, **kwargs):
#        for k, v in kwargs.items():
#            setattr(self, k, v)
#
#
# class DummyMapper:
#    """Dummy mapper to bypass SQLAlchemy inspection"""
#
#    def __init__(self):
#        class CA:
#            def __init__(self, key): self.key = key
#
#        class Mapper:
#            column_attrs = [CA('planning_catalog_id'), CA('item_code')]
#        self.mapper = Mapper()
#
#
# class DummySelect:
#    """
#    Dummy select replacement that captures where criteria.
#    """
#
#    def __init__(self, model):
#        self.model = model
#        self._where_args = []
#
#    def where(self, *criteria):
#        self._where_args.extend(criteria)
#        return self
#
#    def __str__(self):
#        # represent criteria names
#        return 'WHERE ' + ','.join(str(c) for c in self._where_args)
#
#
# @pytest_asyncio.fixture
# async def fake_session():
#    sess = MagicMock()
#    sess.execute = AsyncMock()
#    sess.add = MagicMock()
#    return sess
#
#
# @pytest.mark.asyncio
# async def test_upsert_creates_new_record(monkeypatch, fake_session):
#    # モデル, inspect, select を差し替え
#    monkeypatch.setattr(repo_mod, 'PlanningCatalogItemModel', DummyPCI)
#    import app.repositories.base as base_mod
#    monkeypatch.setattr(base_mod, 'inspect', lambda model: DummyMapper())
#    monkeypatch.setattr(repo_mod, 'select', lambda model: DummySelect(model))
#
#    # execute で結果が None を返す
#    fake_result = MagicMock()
#    fake_result.scalar_one_or_none.return_value = None
#    fake_session.execute.return_value = fake_result
#
#    # _filter_payload は入力をそのまま返す
#    monkeypatch.setattr(PlanningCatalogItemRepository,
#                        '_filter_payload', lambda self, data: data)
#
#    data = {'planning_catalog_id': 1, 'item_code': 'X123', 'extra': 'value'}
#    repo = PlanningCatalogItemRepository(session=fake_session)
#    pci = await repo.upsert(data)
#
#    # 新規作成なので add が呼ばれる
#    fake_session.add.assert_called_once_with(pci)
#    # 生成されたインスタンスの属性が payload と一致
#    assert isinstance(pci, DummyPCI)
#    assert pci.planning_catalog_id == 1
#    assert pci.item_code == 'X123'
#    assert pci.extra == 'value'
#
#
# @pytest.mark.asyncio
# async def test_upsert_updates_existing_record(monkeypatch, fake_session):
#    monkeypatch.setattr(repo_mod, 'PlanningCatalogItemModel', DummyPCI)
#    import app.repositories.base as base_mod
#    monkeypatch.setattr(base_mod, 'inspect', lambda model: DummyMapper())
#    monkeypatch.setattr(repo_mod, 'select', lambda model: DummySelect(model))
#
#    # 既存インスタンスを返す
#    existing = DummyPCI(planning_catalog_id=2, item_code='Y456', foo='old')
#    fake_result = MagicMock()
#    fake_result.scalar_one_or_none.return_value = existing
#    fake_session.execute.return_value = fake_result
#
#    monkeypatch.setattr(PlanningCatalogItemRepository,
#                        '_filter_payload', lambda self, data: data)
#
#    data = {'planning_catalog_id': 2,
#            'item_code': 'Y456', 'foo': 'new', 'baz': 999}
#    repo = PlanningCatalogItemRepository(session=fake_session)
#    pci = await repo.upsert(data)
#
#    # 既存レコードを返す
#    assert pci is existing
#    # session.add は呼ばれない
#    fake_session.add.assert_not_called()
#    # 全ての data キーで属性が更新される
#    assert existing.foo == 'new'
#    assert existing.baz == 999
#
#
# @pytest.mark.asyncio
# async def test_execute_called_with_select_statement(monkeypatch, fake_session):
#    monkeypatch.setattr(repo_mod, 'PlanningCatalogItemModel', DummyPCI)
#    import app.repositories.base as base_mod
#    monkeypatch.setattr(base_mod, 'inspect', lambda model: DummyMapper())
#    # monkeypatch select
#    monkeypatch.setattr(repo_mod, 'select', lambda model: DummySelect(model))
#
#    fake_result = MagicMock()
#    fake_result.scalar_one_or_none.return_value = None
#    fake_session.execute.return_value = fake_result
#    monkeypatch.setattr(PlanningCatalogItemRepository,
#                        '_filter_payload', lambda self, data: data)
#
#    data = {'planning_catalog_id': 3, 'item_code': 'Z789'}
#    repo = PlanningCatalogItemRepository(session=fake_session)
#    await repo.upsert(data)
#
#    # execute が呼ばれること
#    assert fake_session.execute.await_count >= 1
#    # 引数は DummySelect インスタンス
#    called_stmt = fake_session.execute.call_args[0][0]
#    assert isinstance(called_stmt, DummySelect)
#    # where 条件に planning_catalog_id と item_code が含まれている
#    str_stmt = str(called_stmt)
#    assert 'planning_catalog_id' in str_stmt and 'item_code' in str_stmt
#
