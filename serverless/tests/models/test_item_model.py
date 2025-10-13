import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.db.base import Base
from app.models.item import ItemModel
from app.models.enums import DelivTempType

# In-memory SQLite でテスト用セッションを用意


@pytest.fixture(scope="module")
def db_session():
    engine = create_engine("sqlite:///:memory:", echo=False)
    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine)
    sess = Session()
    yield sess
    sess.close()
    Base.metadata.drop_all(engine)


def test_normalize_label_validates_and_sets_label(db_session):
    # 全角アルファベット／数字を混ぜた文字列を渡す
    item = ItemModel(
        code="00000001",
        label="dummy",  # 初期値（後で上書きされる）
        label_for_printing="ＡＢＣ１２３"
    )
    # flush() を呼ぶと validates デコレータがトリガーされる
    db_session.add(item)
    db_session.flush()

    # label_for_printing はそのまま
    assert item.label_for_printing == "ＡＢＣ１２３"
    # label は to_singlebyte が効いて半角化
    assert item.label == "ABC123"


def test_default_deliv_temp_type(db_session):
    # deliv_temp_type に何も渡さなければデフォルト NORMAL になる
    item = ItemModel(
        code="00000002",
        label="X",
        label_for_printing="Y"
    )
    db_session.add(item)
    db_session.flush()
    assert item.deliv_temp_type == DelivTempType.NORMAL
