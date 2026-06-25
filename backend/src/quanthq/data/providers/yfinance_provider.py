from datetime import UTC, datetime
from zoneinfo import ZoneInfo

import pandas as pd
import yfinance as yf

from quanthq.core.exceptions import DataProviderError
from quanthq.data.providers.base import DataProvider
from quanthq.data.transforms.resample import resample_ohlcv
from quanthq.database.models import Exchange, Timeframe

IST = ZoneInfo("Asia/Kolkata")

YFINANCE_INTERVALS: dict[Timeframe, str] = {
    Timeframe.D: "1d",
    Timeframe.H1: "1h",
    Timeframe.M15: "15m",
}


def to_yfinance_symbol(ticker: str, exchange: Exchange) -> str:
    suffix = ".NS" if exchange == Exchange.NSE else ".BO"
    return f"{ticker}{suffix}"


class YFinanceProvider:
    def fetch_ohlcv(
        self,
        symbol: str,
        exchange: Exchange,
        timeframe: Timeframe,
        start: datetime,
        end: datetime,
    ) -> pd.DataFrame:
        yf_symbol = to_yfinance_symbol(symbol, exchange)

        if timeframe == Timeframe.H4:
            hourly = self._fetch_raw(yf_symbol, "1h", start, end)
            return resample_ohlcv(hourly, "4h")

        interval = YFINANCE_INTERVALS.get(timeframe)
        if interval is None:
            raise DataProviderError(f"Unsupported timeframe: {timeframe}")

        return self._fetch_raw(yf_symbol, interval, start, end)

    def _fetch_raw(
        self,
        yf_symbol: str,
        interval: str,
        start: datetime,
        end: datetime,
    ) -> pd.DataFrame:
        try:
            ticker = yf.Ticker(yf_symbol)
            df = ticker.history(start=start, end=end, interval=interval, auto_adjust=False)
        except Exception as exc:
            raise DataProviderError(f"Failed to fetch {yf_symbol}: {exc}") from exc

        if df.empty:
            raise DataProviderError(f"No data returned for {yf_symbol}")

        df = df.rename(
            columns={
                "Open": "open",
                "High": "high",
                "Low": "low",
                "Close": "close",
                "Volume": "volume",
            }
        )
        df = df[["open", "high", "low", "close", "volume"]].copy()

        if df.index.tz is None:
            df.index = df.index.tz_localize(IST)
        df.index = df.index.tz_convert(UTC)
        df.index.name = "timestamp"

        return df


def get_default_provider() -> DataProvider:
    return YFinanceProvider()
