from dataclasses import dataclass
from datetime import UTC, datetime
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.orm import Session

from quanthq.core.exceptions import SymbolNotFoundError, ValidationError
from quanthq.data.providers.base import DataProvider
from quanthq.data.providers.yfinance_provider import get_default_provider
from quanthq.data.symbol_service import SymbolService
from quanthq.data.validation import ValidationPipeline
from quanthq.database.models import (
    Candle,
    IngestionRun,
    IngestionStatus,
    Symbol,
    Timeframe,
    Universe,
)


@dataclass
class IngestionResult:
    symbol: str
    timeframe: Timeframe
    status: IngestionStatus
    rows_inserted: int
    error_message: str | None = None


class IngestionService:
    def __init__(
        self,
        session: Session,
        provider: DataProvider | None = None,
        validator: ValidationPipeline | None = None,
    ) -> None:
        self._session = session
        self._provider = provider or get_default_provider()
        self._validator = validator or ValidationPipeline()
        self._symbols = SymbolService(session)

    def ingest_symbol(
        self,
        ticker: str,
        timeframe: Timeframe,
        start: datetime,
        end: datetime,
    ) -> IngestionResult:
        symbol = self._symbols.get_by_ticker(ticker)
        if symbol is None:
            raise SymbolNotFoundError(f"Symbol not found: {ticker}")

        run = IngestionRun(
            symbol_id=symbol.id,
            timeframe=timeframe,
            status=IngestionStatus.RUNNING,
            started_at=datetime.now(UTC),
        )
        self._session.add(run)
        self._session.flush()

        try:
            df = self._provider.fetch_ohlcv(symbol.ticker, symbol.exchange, timeframe, start, end)
            validation = self._validator.validate(df)
            if not validation.passed:
                raise ValidationError("; ".join(validation.issues))

            rows = self._upsert_candles(symbol, timeframe, df)
            run.status = IngestionStatus.SUCCESS
            run.rows_inserted = rows
            run.finished_at = datetime.now(UTC)
            self._session.commit()
            return IngestionResult(
                symbol=ticker,
                timeframe=timeframe,
                status=IngestionStatus.SUCCESS,
                rows_inserted=rows,
            )
        except Exception as exc:
            run.status = IngestionStatus.FAILED
            run.error_message = str(exc)
            run.finished_at = datetime.now(UTC)
            self._session.commit()
            return IngestionResult(
                symbol=ticker,
                timeframe=timeframe,
                status=IngestionStatus.FAILED,
                rows_inserted=0,
                error_message=str(exc),
            )

    def ingest_universe(
        self,
        universe: Universe,
        timeframe: Timeframe,
        start: datetime,
        end: datetime,
    ) -> list[IngestionResult]:
        symbols = self._symbols.list_symbols(universe=universe)
        return [self.ingest_symbol(s.ticker, timeframe, start, end) for s in symbols]

    def get_candles(
        self,
        ticker: str,
        timeframe: Timeframe,
        start: datetime | None = None,
        end: datetime | None = None,
    ) -> list[Candle]:
        symbol = self._symbols.get_by_ticker(ticker)
        if symbol is None:
            raise SymbolNotFoundError(f"Symbol not found: {ticker}")

        stmt = (
            select(Candle)
            .where(Candle.symbol_id == symbol.id, Candle.timeframe == timeframe)
            .order_by(Candle.timestamp)
        )
        if start is not None:
            stmt = stmt.where(Candle.timestamp >= start)
        if end is not None:
            stmt = stmt.where(Candle.timestamp <= end)

        return list(self._session.scalars(stmt).all())

    def list_ingestion_runs(
        self,
        ticker: str | None = None,
        timeframe: Timeframe | None = None,
        limit: int = 50,
    ) -> list[IngestionRun]:
        stmt = select(IngestionRun).order_by(IngestionRun.started_at.desc()).limit(limit)
        if ticker is not None:
            symbol = self._symbols.get_by_ticker(ticker)
            if symbol is None:
                raise SymbolNotFoundError(f"Symbol not found: {ticker}")
            stmt = stmt.where(IngestionRun.symbol_id == symbol.id)
        if timeframe is not None:
            stmt = stmt.where(IngestionRun.timeframe == timeframe)
        return list(self._session.scalars(stmt).all())

    def _upsert_candles(self, symbol: Symbol, timeframe: Timeframe, df) -> int:
        rows_inserted = 0
        for ts, row in df.iterrows():
            ts_utc = ts.to_pydatetime()
            if ts_utc.tzinfo is None:
                ts_utc = ts_utc.replace(tzinfo=UTC)

            existing = self._session.scalars(
                select(Candle).where(
                    Candle.symbol_id == symbol.id,
                    Candle.timeframe == timeframe,
                    Candle.timestamp == ts_utc,
                )
            ).first()

            values = {
                "open": Decimal(str(row["open"])),
                "high": Decimal(str(row["high"])),
                "low": Decimal(str(row["low"])),
                "close": Decimal(str(row["close"])),
                "volume": int(row["volume"]),
            }

            if existing:
                for key, value in values.items():
                    setattr(existing, key, value)
            else:
                self._session.add(
                    Candle(
                        symbol_id=symbol.id,
                        timeframe=timeframe,
                        timestamp=ts_utc,
                        **values,
                    )
                )
            rows_inserted += 1

        return rows_inserted
