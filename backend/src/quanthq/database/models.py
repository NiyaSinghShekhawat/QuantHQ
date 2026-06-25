from datetime import datetime
from decimal import Decimal
from enum import StrEnum

from sqlalchemy import (
    BigInteger,
    Boolean,
    DateTime,
    Enum,
    ForeignKey,
    Index,
    Integer,
    Numeric,
    String,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    pass


class Exchange(StrEnum):
    NSE = "NSE"
    BSE = "BSE"


class Universe(StrEnum):
    NIFTY50 = "NIFTY50"
    NIFTY100 = "NIFTY100"


class Timeframe(StrEnum):
    D = "D"
    H4 = "4H"
    H1 = "1H"
    M15 = "15M"


class IngestionStatus(StrEnum):
    PENDING = "PENDING"
    RUNNING = "RUNNING"
    SUCCESS = "SUCCESS"
    FAILED = "FAILED"


class Symbol(Base):
    __tablename__ = "symbols"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    ticker: Mapped[str] = mapped_column(String(32), nullable=False)
    exchange: Mapped[Exchange] = mapped_column(Enum(Exchange), nullable=False)
    yf_symbol: Mapped[str] = mapped_column(String(64), nullable=False)
    name: Mapped[str] = mapped_column(String(256), nullable=False)
    universe: Mapped[Universe] = mapped_column(Enum(Universe), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    seeded_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False
    )

    candles: Mapped[list["Candle"]] = relationship(back_populates="symbol")
    ingestion_runs: Mapped[list["IngestionRun"]] = relationship(back_populates="symbol")

    __table_args__ = (
        UniqueConstraint("ticker", "exchange", name="uq_symbols_ticker_exchange"),
        Index("ix_symbols_universe", "universe"),
    )


class Candle(Base):
    __tablename__ = "candles"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    symbol_id: Mapped[int] = mapped_column(ForeignKey("symbols.id"), nullable=False)
    timeframe: Mapped[Timeframe] = mapped_column(Enum(Timeframe), nullable=False)
    timestamp: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    open: Mapped[Decimal] = mapped_column(Numeric(18, 4), nullable=False)
    high: Mapped[Decimal] = mapped_column(Numeric(18, 4), nullable=False)
    low: Mapped[Decimal] = mapped_column(Numeric(18, 4), nullable=False)
    close: Mapped[Decimal] = mapped_column(Numeric(18, 4), nullable=False)
    volume: Mapped[int] = mapped_column(BigInteger, nullable=False)

    symbol: Mapped["Symbol"] = relationship(back_populates="candles")

    __table_args__ = (
        UniqueConstraint("symbol_id", "timeframe", "timestamp", name="uq_candles_symbol_tf_ts"),
        Index("ix_candles_symbol_timeframe_timestamp", "symbol_id", "timeframe", "timestamp"),
    )


class IngestionRun(Base):
    __tablename__ = "ingestion_runs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    symbol_id: Mapped[int] = mapped_column(ForeignKey("symbols.id"), nullable=False)
    timeframe: Mapped[Timeframe] = mapped_column(Enum(Timeframe), nullable=False)
    status: Mapped[IngestionStatus] = mapped_column(Enum(IngestionStatus), nullable=False)
    rows_inserted: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    started_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    finished_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    error_message: Mapped[str | None] = mapped_column(Text, nullable=True)

    symbol: Mapped["Symbol"] = relationship(back_populates="ingestion_runs")

    __table_args__ = (Index("ix_ingestion_runs_symbol_timeframe", "symbol_id", "timeframe"),)
