import csv
from datetime import UTC, datetime
from pathlib import Path

from sqlalchemy import select
from sqlalchemy.orm import Session

from quanthq.data.providers.yfinance_provider import to_yfinance_symbol
from quanthq.database.models import Exchange, Symbol, Universe

SYMBOLS_DIR = Path(__file__).parent / "symbols"


class SymbolService:
    def __init__(self, session: Session) -> None:
        self._session = session

    def list_symbols(self, universe: Universe | None = None) -> list[Symbol]:
        stmt = select(Symbol).where(Symbol.is_active.is_(True))
        if universe is not None:
            stmt = stmt.where(Symbol.universe == universe)
        return list(self._session.scalars(stmt.order_by(Symbol.ticker)).all())

    def get_by_ticker(self, ticker: str, exchange: Exchange = Exchange.NSE) -> Symbol | None:
        stmt = select(Symbol).where(Symbol.ticker == ticker, Symbol.exchange == exchange)
        return self._session.scalars(stmt).first()

    def seed_universe(self, universe: Universe) -> int:
        filename = "nifty50.csv" if universe == Universe.NIFTY50 else "nifty100.csv"
        path = SYMBOLS_DIR / filename
        now = datetime.now(UTC)
        count = 0

        with path.open(encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                exchange = Exchange(row["exchange"])
                ticker = row["ticker"]
                existing = self.get_by_ticker(ticker, exchange)
                if existing:
                    existing.name = row["name"]
                    existing.universe = universe
                    existing.yf_symbol = to_yfinance_symbol(ticker, exchange)
                    existing.is_active = True
                    existing.seeded_at = now
                else:
                    self._session.add(
                        Symbol(
                            ticker=ticker,
                            exchange=exchange,
                            yf_symbol=to_yfinance_symbol(ticker, exchange),
                            name=row["name"],
                            universe=universe,
                            is_active=True,
                            seeded_at=now,
                        )
                    )
                count += 1

        self._session.commit()
        return count
