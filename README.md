# QuantHQ Labs

Professional algorithmic trading research platform for Indian markets (NSE/BSE).

QuantHQ detects Demand/Supply zones, scores trades using TS methodology, backtests strategies realistically, and paper trades autonomously — with every trade fully explainable.

## Architecture

```
Market Data → Zone Detection → TS Scoring → Signal Generator
    → Trade Manager → Broker Interface → Portfolio → Analytics → Dashboard
```

Strategy logic is broker-agnostic. Only the execution layer changes between backtesting, paper trading, and live trading.

## Tech Stack

| Layer | Stack |
|-------|-------|
| Backend | Python 3.12, FastAPI, SQLAlchemy, Alembic, Pandas |
| Frontend | Next.js, TypeScript, Tailwind CSS |
| Database | PostgreSQL 16 |
| Cache | Redis 7 |
| Market Data | yfinance (bootstrap; provider-agnostic interface) |

## Quick Start (Docker)

```bash
cp .env.example .env
docker compose up --build
```

| Service | URL |
|---------|-----|
| Frontend | http://localhost:3000 |
| API | http://localhost:8000 |
| API Docs | http://localhost:8000/docs |

Migrations run automatically on backend startup.

## Local Development

### Backend

```bash
cd backend
pip install -e ".[dev]"
alembic upgrade head
uvicorn quanthq.api.main:app --reload --port 8000
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

### Seed Symbols & Ingest Data

```bash
# Seed NIFTY50 symbols
python -m quanthq.data.cli seed --universe NIFTY50

# Ingest daily candles for one symbol (last 365 days)
python -m quanthq.data.cli ingest --ticker RELIANCE --timeframe D --days 365

# Ingest via API
curl -X POST http://localhost:8000/api/v1/symbols/seed \
  -H "Content-Type: application/json" \
  -d '{"universe": "NIFTY50"}'

curl -X POST http://localhost:8000/api/v1/data/ingest \
  -H "Content-Type: application/json" \
  -d '{
    "tickers": ["RELIANCE", "TCS", "INFY"],
    "timeframe": "D",
    "start": "2024-01-01T00:00:00Z",
    "end": "2025-01-01T00:00:00Z"
  }'
```

## yfinance Data Limitations

| Timeframe | yfinance Interval | History Limit |
|-----------|-------------------|---------------|
| Daily (D) | `1d` | Full history (reliable) |
| 1 Hour (1H) | `1h` | ~730 days |
| 4 Hour (4H) | `1h` resampled | ~730 days (derived) |
| 15 Min (15M) | `15m` | ~60 days |

4H candles are produced by resampling 1H data. The data layer is provider-agnostic — swap `YFinanceProvider` for a paid API without changing strategy code.

## API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| GET | `/api/v1/health` | Service health |
| GET | `/api/v1/health/db` | Database health |
| GET | `/api/v1/symbols` | List symbols |
| POST | `/api/v1/symbols/seed` | Seed NIFTY50/100 |
| POST | `/api/v1/data/ingest` | Ingest OHLCV data |
| GET | `/api/v1/data/candles` | Query candles |
| GET | `/api/v1/data/ingestion-runs` | Ingestion audit log |

## Testing

```bash
make test          # Run backend tests
make lint          # Lint backend + frontend
```

## Project Status

See [docs/tasks.md](docs/tasks.md) for the full roadmap.

| Phase | Status |
|-------|--------|
| 1 — Infrastructure | Complete |
| 2 — Market Data | Complete |
| 3 — Zone Detection | Pending |
| 4 — TS Engine | Pending |
| 5 — Backtesting | Pending |

## Documentation

- [skill.md](docs/skill.md) — Core methodology and rules
- [requirements.md](docs/requirements.md) — Functional requirements
- [architecture.md](docs/architecture.md) — System design
- [trading-rules.md](docs/trading-rules.md) — Trading constraints
