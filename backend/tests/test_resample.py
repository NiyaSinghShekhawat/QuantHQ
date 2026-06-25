from datetime import UTC, datetime

import pandas as pd

from quanthq.data.transforms.resample import resample_ohlcv


def test_resample_1h_to_4h() -> None:
    index = pd.date_range(
        start=datetime(2024, 1, 1, 9, 0, tzinfo=UTC),
        periods=8,
        freq="1h",
    )
    df = pd.DataFrame(
        {
            "open": [100, 101, 102, 103, 104, 105, 106, 107],
            "high": [101, 102, 103, 104, 105, 106, 107, 108],
            "low": [99, 100, 101, 102, 103, 104, 105, 106],
            "close": [100.5, 101.5, 102.5, 103.5, 104.5, 105.5, 106.5, 107.5],
            "volume": [1000, 1100, 1200, 1300, 1400, 1500, 1600, 1700],
        },
        index=index,
    )

    result = resample_ohlcv(df, "4h")

    assert len(result) == 3
    assert result.iloc[0]["open"] == 100
    assert result.iloc[0]["high"] == 103
    assert result.iloc[0]["low"] == 99
    assert result.iloc[0]["close"] == 102.5
    assert result.iloc[0]["volume"] == 3300
    assert result.iloc[-1]["open"] == 107


def test_resample_empty_returns_empty() -> None:
    df = pd.DataFrame(columns=["open", "high", "low", "close", "volume"])
    result = resample_ohlcv(df, "4h")
    assert result.empty
