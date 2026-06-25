from dataclasses import dataclass, field

import pandas as pd


@dataclass
class ValidationResult:
    passed: bool
    issues: list[str] = field(default_factory=list)


class ValidationPipeline:
    def validate(self, df: pd.DataFrame) -> ValidationResult:
        issues: list[str] = []

        if df.empty:
            return ValidationResult(passed=False, issues=["No candles in batch"])

        issues.extend(self._check_completeness(df))
        issues.extend(self._check_ohlc_integrity(df))
        issues.extend(self._check_ordering(df))
        issues.extend(self._check_duplicates(df))
        issues.extend(self._check_volume(df))

        return ValidationResult(passed=len(issues) == 0, issues=issues)

    def _check_completeness(self, df: pd.DataFrame) -> list[str]:
        cols = ["open", "high", "low", "close", "volume"]
        if df[cols].isnull().any().any():
            return ["Null values found in OHLCV columns"]
        return []

    def _check_ohlc_integrity(self, df: pd.DataFrame) -> list[str]:
        issues: list[str] = []
        invalid_high = df["high"] < df[["open", "close"]].max(axis=1)
        invalid_low = df["low"] > df[["open", "close"]].min(axis=1)
        if invalid_high.any():
            issues.append("High is less than max(open, close) for some candles")
        if invalid_low.any():
            issues.append("Low is greater than min(open, close) for some candles")
        return issues

    def _check_ordering(self, df: pd.DataFrame) -> list[str]:
        if not df.index.is_monotonic_increasing:
            return ["Timestamps are not strictly ascending"]
        return []

    def _check_duplicates(self, df: pd.DataFrame) -> list[str]:
        if df.index.duplicated().any():
            return ["Duplicate timestamps found in batch"]
        return []

    def _check_volume(self, df: pd.DataFrame) -> list[str]:
        if (df["volume"] < 0).any():
            return ["Negative volume found"]
        return []
