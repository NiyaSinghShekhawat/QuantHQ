# SKILL.md

# Project: QuantHQ (Working Name)

## Vision

Build a professional-grade algorithmic trading research and paper-trading platform for Indian markets (NSE/BSE).

The goal is NOT to create a "magic AI trading bot."

The goal is to create a complete research ecosystem that:

1. Detects Demand/Supply Zones automatically.
2. Scores opportunities using DST methodology.
3. Backtests strategies realistically.
4. Simulates portfolio performance.
5. Paper trades autonomously.
6. Produces analytics and insights.
7. Can later connect to real brokers without changing strategy code.

The platform should behave exactly like a real trading system except that no real money is used initially.

---

# Core Philosophy

The strategy layer should NEVER know whether it is:

* Backtesting
* Paper Trading
* Live Trading

Only the execution layer changes.

Example:

Strategy
→ Signal Generator
→ Trade Manager
→ Broker Interface

Broker Interface implementations:

* BacktestBroker
* PaperBroker
* ZerodhaBroker (future)
* UpstoxBroker (future)
* AngelBroker (future)

---

# Primary Market

Indian Markets

Supported Exchanges:

* NSE
* BSE

Initial Universe:

* NIFTY50
* NIFTY100

Future:

* Midcaps
* Smallcaps
* F&O

---

# Initial Objective

Start with:

* Historical Backtesting

Then:

* Paper Trading

Then:

* Strategy Research

Only after proving profitability:

* Real Broker Integration

---

# Core Trading Methodology

Demand & Supply Trading (DST)

The system must be rules-based first.

Avoid ML-based predictions initially.

The strategy should be explainable.

Every trade must have a reason.

---

# Zone Types

Detect:

## Demand Zones

DBR

Drop → Base → Rally

RBR

Rally → Base → Rally

---

## Supply Zones

RBD

Rally → Base → Drop

DBD

Drop → Base → Drop

---

# Zone Detection Output

Every detected zone should return:

```python
{
    "symbol": "RELIANCE",
    "zone_type": "DBR",
    "upper": 2450,
    "lower": 2420,
    "base_candles": 3,
    "freshness": 3,
    "strength": 2,
    "score": 9
}
```

---

# Trading Score (TS)

This is the heart of the strategy.

Maximum score is derived from:

Freshness = 3

Strength = 2

Time At Base = 2

Sector Support = 2

20 EMA = 1

Crossover = 1

Gaps = 1

Candlestick Patterns = 1

RSI/Stochastic = 1

Reference: DST Day 20 TS summary.

---

# Freshness Rules

Highest priority factor.

Example implementation:

0 Retests = 3

1 Retest = 1.5

2+ Retests = 0

Fresh zones are preferred.

Reference: DST methodology.

---

# Strength Rules

Evaluate:

* Exciting candles
* Strong leg-out
* Gap-supported movement

Strong departure from zone increases score.

Reference: DST notes and TS system.

---

# Time At Base Rules

Ideal:

1-3 base candles

Acceptable:

4-5 base candles

Poor:

6+ base candles

Short consolidations preferred.

---

# Sector Analysis

Sector Support = +2 TS

Before taking any stock trade:

Evaluate sector behavior.

Conditions:

* Sector in Demand Zone
* Sector respecting Demand Zone
* Sector supporting stock direction

Reference: Sectorial Analysis section.

---

# Multi-Timeframe Analysis

Mandatory.

Timeframes:

Monthly
Weekly
Daily
4H
1H
15M

Trading logic should follow Top-Down Analysis.

Examples:

Weekly DZ supporting Daily DZ

Higher confidence trade.

Reference: Golden Rules and Price Action sections.

---

# 20 EMA Logic

20 EMA is an aggressive confirmation signal.

Important observations:

* Breakouts often occur near 20 EMA.
* Zones closing above 20 EMA can create strong breakout setups.
* 20 EMA contributes +1 TS.

Reference: Day 15 notes.

---

# Breakout Logic

Supported methods:

1. Range Break

2. Consolidation Break

3. Range-Breaking Candle

Requirements:

* Good zone
* HTF support
* 20 EMA confirmation

Reference: Day 15 breakout section.

---

# Candlestick Pattern Engine

Patterns formed after entry can increase probability.

Add +1 TS.

Patterns:

Bullish Harami
Bearish Harami

Bullish Engulfing
Bearish Engulfing

Morning Star
Evening Star

Hammer
Inverted Hammer

Bullish Shooting Star
Bearish Shooting Star

Reference: Day 16.

---

# Gap Engine

Gap detection required.

Types:

Inside Gap
Outside Gap

Novice Gap
Pro Gap

Rules:

Non-filled gaps attract price.

Reference: Day 17.

---

# High Probability Gap Combinations

Increase TS.

Examples:

Novice Gap into Zone

Pro Gap from Zone

Novice Gap into Pro Gap Zone

Novice Gap into Pro Gap Zone with Pro Gap Leaving

Reference: Day 17 gap combinations.

---

# Window Gap Logic

Special entry mechanism.

No additional TS.

Reference: Day 17 Window Gap.

---

# LOTL Engine

Level Over The Level.

Definition:

Two adjacent Demand Zones or Supply Zones treated as one larger zone when separation is small.

No extra TS.

Alternative entry method.

Reference: Day 19 LOTL.

---

# Trap Detection

Required.

Bearish Trap

Range break downward while ignoring nearby Demand Zone.

Bullish Trap

Range break upward while ignoring nearby Supply Zone.

Reference: Day 19 Traps.

---

# Stop Loss Trailing

When price approaches ATH:

Move stop loss below newly formed Demand Zones.

Continue until quality zone breaks.

Reference: Day 19 SL Trailing.

---

# Golden Rules

Always evaluate:

1. Authenticity

2. Origin

3. Sector

4. Top-Down Analysis

5. Consolidation At Base

6. Trap Detection

Reference: Day 20 Golden Rules.

---

# Backtesting Requirements

Must avoid:

* Look-ahead bias
* Repainting
* Future candle leakage
* Perfect fills

Backtests should simulate candle-by-candle execution.

Use realistic SL and target fills.

---

# Portfolio Simulator

Starting Capital:

Configurable

Example:

₹100,000

Track:

cash

positions

realized_pnl

unrealized_pnl

equity

drawdown

win_rate

profit_factor

The system should behave exactly like a brokerage account.

---

# Autonomous Paper Trading

Trading cycle:

1. Fetch market data

2. Detect zones

3. Calculate TS

4. Generate signals

5. Execute paper trades

6. Update portfolio

7. Log reasoning

---

# Explainability Requirement

Every trade must store:

Reason

Zone

TS breakdown

Sector support

HTF support

Gap details

Entry

SL

Target

Example:

BUY TCS

TS = 9

Freshness = 3

Strength = 2

TimeAtBase = 2

Sector = 2

Reason:

Weekly Demand Zone + Daily Confirmation

---

# Dashboard

Pages:

Overview

Portfolio

Open Trades

Closed Trades

Signals

Backtests

Research Lab

AI Insights

Settings

---

# Research Lab

Critical feature.

Allow experimentation:

TS >= 6

TS >= 7

TS >= 8

TS >= 9

Compare:

Win Rate

Drawdown

Profit Factor

Expectancy

This turns the platform into a strategy research system.

---

# Future AI Roadmap

Version 1

Rule-Based DST Trader

Version 2

AI-Assisted Research

Version 3

Self-Learning Research Platform

Future AI should answer:

Which TS factors matter most?

Does Sector Support improve results?

Do Gaps improve profitability?

Which zone types perform best?

AI is a research assistant, not a signal generator.

---

# Recommended Tech Stack

Frontend:

Next.js
TypeScript
Tailwind
TradingView Charts

Backend:

Python
FastAPI

Data:

PostgreSQL

Analytics:

Pandas
NumPy
VectorBT

Task Queue:

Celery

Cache:

Redis

Deployment:

Docker
Railway
VPS

---

# Success Criteria

A successful Version 1 should:

✓ Detect zones automatically

✓ Score trades automatically

✓ Backtest strategies

✓ Simulate portfolio performance

✓ Execute paper trades

✓ Produce analytics

✓ Explain every trade

✓ Require zero real money

Only after meeting all criteria should real broker integration be considered.
