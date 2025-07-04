# app/cli/db_seeds/catalogs.py
from typing import Sequence
from app.models.catalog import CatalogModel

SEED_DATA: Sequence[tuple[str, str]] = [
    ("001", "yumyumいっしょごはん"),
    ("002", "コトコト"),
    ("003", "きなり"),
    ("004", "ぷれーんぺいじ"),
    ("005", "タベソダ"),
    ("006", "乾物屋さん"),
    ("007", "ネットショップ"),
    ("008", "3日分の時短ごはんセット（2人分）"),
    ("009", "3日分の時短ごはんセット（3人分）"),
    ("010", "わが家の常備菜セット"),
    ("011", "献立CHOICE"),
    ("012", "つくりおき肉魚菜菜セット"),
    ("013", "がんばらない平日ごはん"),
    ("999", "媒体なし"),
]


async def seed_catalogs(session):
    for code, label in SEED_DATA:
        if await session.get(CatalogModel, code) is None:
            session.add(CatalogModel(code=code, label=label))
