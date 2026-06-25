from datetime import UTC, datetime, timedelta
from unittest.mock import MagicMock

import pandas as pd
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from quanthq.data.ingestion_service import IngestionService
from quanthq.data.symbol_service import SymbolService
from quanthq.database.models import IngestionStatus, Timeframe, Universe


def _sample_ohlcv() -> pd.DataFrame:
    index = pd.date_range(
        start=datetime(2024, 1, 1, tzinfo=UTC),
        periods=5,
        freq="1d",
    )
    return pd.DataFrame(
        {
            "open": [100.0, 101.0, 102.0, 103.0, 104.0],
            "high": [105.0, 106.0, 107.0, 108.0, 109.0],
            "low": [99.0, 100.0, 101.0, 102.0, 103.0],
            "close": [104.0, 105.0, 106.0, 107.0, 108.0],
            "volume": [1000, 1100, 1200, 1300, 1400],
        },
        index=index,
    )


def test_seed_and_list_symbols(db_session: Session) -> None:
    service = SymbolService(db_session)
    count = service.seed_universe(Universe.NIFTY50)
    assert count > 0

    symbols = service.list_symbols(universe=Universe.NIFTY50)
    assert len(symbols) == count
    assert any(s.ticker == "RELIANCE" for s in symbols)


def test_ingestion_round_trip(db_session: Session) -> None:
    symbol_service = SymbolService(db_session)
    symbol_service.seed_universe(Universe.NIFTY50)

    mock_provider = MagicMock()
    mock_provider.fetch_ohlcv.return_value = _sample_ohlcv()

    ingestion = IngestionService(db_session, provider=mock_provider)
    end = datetime.now(UTC)
    start = end - timedelta(days=30)

    result = ingestion.ingest_symbol("RELIANCE", Timeframe.D, start, end)
    assert result.status == IngestionStatus.SUCCESS
    assert result.rows_inserted == 5

    candles = ingestion.get_candles("RELIANCE", Timeframe.D)
    assert len(candles) == 5
    assert float(candles[0].open) == 100.0


def test_ingestion_rejects_invalid_data(db_session: Session) -> None:
    symbol_service = SymbolService(db_session)
    symbol_service.seed_universe(Universe.NIFTY50)

    bad_df = _sample_ohlcv()
    bad_df.loc[bad_df.index[0], "high"] = 50.0

    mock_provider = MagicMock()
    mock_provider.fetch_ohlcv.return_value = bad_df

    ingestion = IngestionService(db_session, provider=mock_provider)
    end = datetime.now(UTC)
    start = end - timedelta(days=30)

    result = ingestion.ingest_symbol("TCS", Timeframe.D, start, end)
    assert result.status == IngestionStatus.FAILED
    assert result.error_message is not None


def test_health_endpoints(client: TestClient) -> None:
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"

    response = client.get("/api/v1/health/db")
    assert response.status_code == 200
    assert response.json()["database"] == "connected"


def test_symbols_seed_api(client: TestClient) -> None:
    response = client.post("/api/v1/symbols/seed", json={"universe": "NIFTY50"})
    assert response.status_code == 200
    data = response.json()
    assert data["symbols_seeded"] > 0

    response = client.get("/api/v1/symbols?universe=NIFTY50")
    assert response.status_code == 200
    assert len(response.json()) > 0


def test_candles_api_after_ingest(client: TestClient, db_session: Session) -> None:
    symbol_service = SymbolService(db_session)
    symbol_service.seed_universe(Universe.NIFTY50)

    mock_provider = MagicMock()
    mock_provider.fetch_ohlcv.return_value = _sample_ohlcv()
    ingestion = IngestionService(db_session, provider=mock_provider)

    end = datetime.now(UTC)
    start = end - timedelta(days=30)
    ingestion.ingest_symbol("INFY", Timeframe.D, start, end)

    response = client.get("/api/v1/data/candles?symbol=INFY&timeframe=D")
    assert response.status_code == 200
    data = response.json()
    assert data["symbol"] == "INFY"
    assert len(data["candles"]) == 5
