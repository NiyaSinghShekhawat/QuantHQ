# QuantHQ Labs Architecture

## Core Philosophy

Strategy logic must never depend on execution logic.

The same strategy should work for:

- Backtesting
- Paper Trading
- Live Trading

Only the broker implementation changes.

---

## System Architecture

Market Data
↓
Zone Detection Engine
↓
TS Scoring Engine
↓
Signal Generator
↓
Trade Manager
↓
Broker Interface
↓
Portfolio Manager
↓
Analytics Engine
↓
Dashboard

---

## Backend Modules

backend/

├── api/
├── broker/
├── data/
├── strategy/
├── backtest/
├── portfolio/
├── analytics/
├── ai/
├── database/

---

## Broker Layer

Broker Interface

Methods:

buy()
sell()
get_positions()
get_balance()

Implementations:

PaperBroker
BacktestBroker

Future:

ZerodhaBroker
AngelBroker
UpstoxBroker

---

## Data Flow

Market Data

↓

Zone Detection

↓

TS Calculation

↓

Signal Generation

↓

Trade Execution

↓

Portfolio Update

↓

Analytics

---

## Guiding Principle

Every trade must be explainable.
No black-box trading decisions.