from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict

from quanthq.database.models import Exchange, IngestionStatus, Timeframe, Universe


class SymbolResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    ticker: str
    exchange: Exchange
    yf_symbol: str
    name: str
    universe: Universe
    is_active: bool
    seeded_at: datetime | None


class SeedRequest(BaseModel):
    universe: Universe


class SeedResponse(BaseModel):
    universe: Universe
    symbols_seeded: int


class IngestRequest(BaseModel):
    tickers: list[str] | None = None
    universe: Universe | None = None
    timeframe: Timeframe
    start: datetime
    end: datetime


class IngestResultResponse(BaseModel):
    symbol: str
    timeframe: Timeframe
    status: IngestionStatus
    rows_inserted: int
    error_message: str | None = None


class IngestResponse(BaseModel):
    results: list[IngestResultResponse]


class CandleResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    timestamp: datetime
    open: Decimal
    high: Decimal
    low: Decimal
    close: Decimal
    volume: int


class CandlesQueryResponse(BaseModel):
    symbol: str
    timeframe: Timeframe
    candles: list[CandleResponse]


class IngestionRunResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    symbol_id: int
    timeframe: Timeframe
    status: IngestionStatus
    rows_inserted: int
    started_at: datetime
    finished_at: datetime | None
    error_message: str | None
