import pytest
from datetime import datetime, timezone, timedelta

from app.utils.datetime import utcnow, to_utc


def test_utcnow_returns_timezone_aware_datetime(monkeypatch):
    # モックで特定の時刻を返すように設定
    fixed = datetime(2025, 7, 1, 0, 0, 0, tzinfo=timezone.utc)

    class DummyDateTime:
        @classmethod
        def now(cls, tz=None):
            assert tz == timezone.utc
            return fixed
    # datetime モジュールをモンキーパッチ
    monkeypatch.setattr('app.utils.datetime.datetime', DummyDateTime)

    result = utcnow()
    assert isinstance(result, datetime)
    assert result is fixed
    assert result.tzinfo == timezone.utc


def test_to_utc_with_naive_datetime():
    # naive datetime が UTC に設定されることを確認
    naive = datetime(2025, 7, 1, 12, 34, 56)
    # nxt 関数は isoformat を返す

    def nxt(dt: datetime) -> str:
        # dt はタイムゾーン付きUTCになっているはず
        assert isinstance(dt, datetime)
        assert dt.tzinfo == timezone.utc
        # 時刻は同じ値で tzinfo が追加されている
        assert dt.year == 2025 and dt.month == 7 and dt.day == 1
        assert dt.hour == 12 and dt.minute == 34 and dt.second == 56
        return dt.isoformat()

    result = to_utc(naive, nxt)
    assert result == "2025-07-01T12:34:56+00:00"


def test_to_utc_with_existing_timezone():
    # すでに tzinfo がある場合も replace で UTC に置き換えられる
    original = datetime(2025, 7, 1, 21, 0, 0,
                        tzinfo=timezone(timedelta(hours=9)))  # JST
    captured = {}

    def nxt(dt: datetime) -> str:
        # 受け取る datetime は UTC に変換済み
        assert dt.tzinfo == timezone.utc
        # 時刻は元の21時、JST が UTC として解釈される
        assert dt.hour == 21 and dt.tzinfo == timezone.utc
        captured['dt'] = dt
        return "ok"

    result = to_utc(original, nxt)
    assert result == "ok"
    assert 'dt' in captured
    # 元の値を replace しただけなので、timestamp は異なるが replace 挙動をテスト
    assert captured['dt'].year == 2025
    assert captured['dt'].month == 7
    assert captured['dt'].day == 1
    assert captured['dt'].hour == 21
    assert captured['dt'].tzinfo == timezone.utc
