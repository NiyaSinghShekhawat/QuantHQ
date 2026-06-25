"""Initial schema: symbols, candles, ingestion_runs."""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "001_initial"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "symbols",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("ticker", sa.String(length=32), nullable=False),
        sa.Column("exchange", sa.Enum("NSE", "BSE", name="exchange"), nullable=False),
        sa.Column("yf_symbol", sa.String(length=64), nullable=False),
        sa.Column("name", sa.String(length=256), nullable=False),
        sa.Column(
            "universe",
            sa.Enum("NIFTY50", "NIFTY100", name="universe"),
            nullable=False,
        ),
        sa.Column("is_active", sa.Boolean(), nullable=False),
        sa.Column("seeded_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("ticker", "exchange", name="uq_symbols_ticker_exchange"),
    )
    op.create_index("ix_symbols_universe", "symbols", ["universe"], unique=False)

    op.create_table(
        "candles",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("symbol_id", sa.Integer(), nullable=False),
        sa.Column(
            "timeframe",
            sa.Enum("D", "4H", "1H", "15M", name="timeframe"),
            nullable=False,
        ),
        sa.Column("timestamp", sa.DateTime(timezone=True), nullable=False),
        sa.Column("open", sa.Numeric(precision=18, scale=4), nullable=False),
        sa.Column("high", sa.Numeric(precision=18, scale=4), nullable=False),
        sa.Column("low", sa.Numeric(precision=18, scale=4), nullable=False),
        sa.Column("close", sa.Numeric(precision=18, scale=4), nullable=False),
        sa.Column("volume", sa.BigInteger(), nullable=False),
        sa.ForeignKeyConstraint(["symbol_id"], ["symbols.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint(
            "symbol_id", "timeframe", "timestamp", name="uq_candles_symbol_tf_ts"
        ),
    )
    op.create_index(
        "ix_candles_symbol_timeframe_timestamp",
        "candles",
        ["symbol_id", "timeframe", "timestamp"],
        unique=False,
    )

    op.create_table(
        "ingestion_runs",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("symbol_id", sa.Integer(), nullable=False),
        sa.Column(
            "timeframe",
            sa.Enum("D", "4H", "1H", "15M", name="timeframe", create_type=False),
            nullable=False,
        ),
        sa.Column(
            "status",
            sa.Enum("PENDING", "RUNNING", "SUCCESS", "FAILED", name="ingestionstatus"),
            nullable=False,
        ),
        sa.Column("rows_inserted", sa.Integer(), nullable=False),
        sa.Column("started_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("finished_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("error_message", sa.Text(), nullable=True),
        sa.ForeignKeyConstraint(["symbol_id"], ["symbols.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        "ix_ingestion_runs_symbol_timeframe",
        "ingestion_runs",
        ["symbol_id", "timeframe"],
        unique=False,
    )


def downgrade() -> None:
    op.drop_index("ix_ingestion_runs_symbol_timeframe", table_name="ingestion_runs")
    op.drop_table("ingestion_runs")
    op.drop_index("ix_candles_symbol_timeframe_timestamp", table_name="candles")
    op.drop_table("candles")
    op.drop_index("ix_symbols_universe", table_name="symbols")
    op.drop_table("symbols")
    op.execute("DROP TYPE IF EXISTS ingestionstatus")
    op.execute("DROP TYPE IF EXISTS timeframe")
    op.execute("DROP TYPE IF EXISTS universe")
    op.execute("DROP TYPE IF EXISTS exchange")
