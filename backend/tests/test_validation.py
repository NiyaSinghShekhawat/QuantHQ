from datetime import UTC, datetime

import pandas as pd
import pytest

from quanthq.data.validation import ValidationPipeline


@pytest.fixture
def validator() -> ValidationPipeline:
    return ValidationPipeline()


def _make_df(rows: list[dict], index: list[datetime] | None = None) -> pd.DataFrame:
    df = pd.DataFrame(rows)
    if index is None:
        index = [datetime(2024, 1, i + 1, tzinfo=UTC) for i in range(len(rows))]
    df.index = pd.DatetimeIndex(index)
    return df


def test_valid_candles_pass(validator: ValidationPipeline) -> None:
    df = _make_df(
        [
            {"open": 100, "high": 105, "low": 99, "close": 104, "volume": 1000},
            {"open": 104, "high": 108, "low": 103, "close": 107, "volume": 1200},
        ]
    )
    result = validator.validate(df)
    assert result.passed
    assert result.issues == []


def test_empty_batch_fails(validator: ValidationPipeline) -> None:
    result = validator.validate(pd.DataFrame())
    assert not result.passed
    assert "No candles" in result.issues[0]


def test_null_values_fail(validator: ValidationPipeline) -> None:
    df = _make_df([{"open": None, "high": 105, "low": 99, "close": 104, "volume": 1000}])
    result = validator.validate(df)
    assert not result.passed
    assert any("Null" in issue for issue in result.issues)


def test_invalid_high_fails(validator: ValidationPipeline) -> None:
    df = _make_df([{"open": 100, "high": 99, "low": 98, "close": 101, "volume": 1000}])
    result = validator.validate(df)
    assert not result.passed
    assert any("High" in issue for issue in result.issues)


def test_invalid_low_fails(validator: ValidationPipeline) -> None:
    df = _make_df([{"open": 100, "high": 105, "low": 102, "close": 101, "volume": 1000}])
    result = validator.validate(df)
    assert not result.passed
    assert any("Low" in issue for issue in result.issues)


def test_unordered_timestamps_fail(validator: ValidationPipeline) -> None:
    index = [
        datetime(2024, 1, 2, tzinfo=UTC),
        datetime(2024, 1, 1, tzinfo=UTC),
    ]
    df = _make_df(
        [
            {"open": 100, "high": 105, "low": 99, "close": 104, "volume": 1000},
            {"open": 104, "high": 108, "low": 103, "close": 107, "volume": 1200},
        ],
        index=index,
    )
    result = validator.validate(df)
    assert not result.passed
    assert any("ascending" in issue for issue in result.issues)


def test_duplicate_timestamps_fail(validator: ValidationPipeline) -> None:
    ts = datetime(2024, 1, 1, tzinfo=UTC)
    df = _make_df(
        [
            {"open": 100, "high": 105, "low": 99, "close": 104, "volume": 1000},
            {"open": 104, "high": 108, "low": 103, "close": 107, "volume": 1200},
        ],
        index=[ts, ts],
    )
    result = validator.validate(df)
    assert not result.passed
    assert any("Duplicate" in issue for issue in result.issues)


def test_negative_volume_fails(validator: ValidationPipeline) -> None:
    df = _make_df([{"open": 100, "high": 105, "low": 99, "close": 104, "volume": -1}])
    result = validator.validate(df)
    assert not result.passed
    assert any("volume" in issue.lower() for issue in result.issues)
