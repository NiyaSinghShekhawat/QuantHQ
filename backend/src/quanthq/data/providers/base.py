from datetime import datetime
from typing import Protocol

import pandas as pd

from quanthq.database.models import Exchange, Timeframe


class DataProvider(Protocol):
    def fetch_ohlcv(
        self,
        symbol: str,
        exchange: Exchange,
        timeframe: Timeframe,
        start: datetime,
        end: datetime,
    ) -> pd.DataFrame:
        """Fetch OHLCV data. Returns DataFrame with UTC datetime index."""
        ...
