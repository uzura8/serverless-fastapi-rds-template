from pathlib import Path
import csv
import pytest
import typer  # ★ 追加：typer.Exit を捕まえるため


import app.services.importers.webcata_items.importer as imp_mod
from app.services.importers.webcata_items.importer import WebcataItemsImporter


def test_load_and_cast_happy_path(tmp_path: Path, monkeypatch):
    # テスト用マッピング: 0..= planning_code, catalog_code, item_code, price, label
    monkeypatch.setattr(imp_mod, "COLUMN_MAP",
                        ["planning_code", "catalog_code", "item_code", "price", "label"], raising=False)

    # price キャスト: 数値なら float、失敗時は例外→ importer 側で None になる
    def cast_price(v: str) -> float:
        return float(v)
    monkeypatch.setattr(imp_mod, "CAST_MAP", {
                        "price": cast_price}, raising=False)

    p = tmp_path / "webcata.csv"
    rows = [
        ["H", "E", "A", "D", "ER"],  # ヘッダ（_load_and_cast で1行スキップ）
        ["20250450", "002", "A0000001", "120.5", "Apple"],
        ["", "", "", "", ""],  # 空行 → スキップ
        ["20250450", "002", "00000000", "999", "SkipMe"],  # 00000000 → スキップ
        ["20250450", "003", "A0000002", "not_a_number", "Banana"],  # キャスト失敗→None
    ]
    with open(p, "w", encoding="cp932", newline="") as f:
        w = csv.writer(f, delimiter=",")
        w.writerows(rows)

    imp = WebcataItemsImporter(file_path=p, chunk_size=100)
    imp._cat_codes = {"002", "003"}  # DBに存在する体でセット
    recs = imp._load_and_cast()

    assert len(recs) == 2
    r1, r2 = recs
    assert r1["planning_code"] == "20250450"
    assert r1["catalog_code"] == "002"
    assert r1["item_code"] == "A0000001"
    assert r1["price"] == 120.5
    assert r1["label"] == "Apple"

    assert r2["planning_code"] == "20250450"
    assert r2["catalog_code"] == "003"
    assert r2["item_code"] == "A0000002"
    assert r2["price"] is None  # キャスト失敗は None


def test_load_and_cast_file_not_found(tmp_path: Path):
    imp = WebcataItemsImporter(
        file_path=tmp_path / "missing.csv", chunk_size=10)
    # ★ typer.Exit（= click.exceptions.Exit）を捕まえる
    with pytest.raises(typer.Exit) as e:
        imp._load_and_cast()

    # ★ Exit のコードは exit_code で取れる
    assert e.value.exit_code == 1
