import pytest
import typer
from pydantic import BaseModel

import app.services.importers.webcata_items.importer as imp_mod
from app.services.importers.webcata_items.importer import WebcataItemsImporter


def test_validate_records_ok(tmp_path, monkeypatch):
    class PassSchema(BaseModel):
        # 何でも通す
        a: object | None = None
        b: object | None = None

    monkeypatch.setattr(imp_mod, "WebcataItemRecordSchema",
                        PassSchema, raising=True)

    imp = WebcataItemsImporter(file_path=tmp_path / "dummy.csv", chunk_size=2)
    imp._validate_records([{"a": 1}, {"b": "x"}])  # 例外が出なければOK


def test_validate_records_collect_and_exit(tmp_path, monkeypatch):
    # 2件目で型不一致(=ValidationError)を自然発生させる
    class DummySchema(BaseModel):
        x: int  # int を要求

    monkeypatch.setattr(imp_mod, "WebcataItemRecordSchema",
                        DummySchema, raising=True)

    imp = WebcataItemsImporter(file_path=tmp_path / "dummy.csv", chunk_size=2)

    # 1件目: OK、2件目: "oops" で ValidationError、3件目: OK
    with pytest.raises(typer.Exit) as e:
        imp._validate_records([{"x": 1}, {"x": "oops"}, {"x": 3}])

    assert e.value.exit_code == 1
