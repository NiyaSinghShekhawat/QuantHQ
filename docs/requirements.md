# Functional Requirements

## Market Data

System shall:

- Fetch NSE/BSE historical data
- Support Daily timeframe
- Support 4H timeframe
- Support 1H timeframe
- Support 15M timeframe

---

## Zone Detection

Detect:

- DBR
- RBR
- DBD
- RBD

Store:

- Zone boundaries
- Freshness
- Strength
- Time at base

---

## TS Engine

Calculate score based on:

Freshness
Strength
TimeAtBase
Sector
EMA
Gap
Candlestick
RSI

Return:

Score
Score Breakdown

---

## Backtesting

System shall:

- Simulate trades candle-by-candle
- Avoid look-ahead bias
- Support configurable date ranges
- Support configurable capital

---

## Portfolio Simulator

Track:

Cash
Open Positions
Closed Positions
Realized PnL
Unrealized PnL
Drawdown

---

## Paper Trading

System shall:

- Auto detect setups
- Generate trades
- Simulate execution
- Update portfolio

---

## Analytics

Calculate:

Win Rate
Profit Factor
Expectancy
Sharpe Ratio
Max Drawdown

---

## Explainability

Every trade must contain:

Reason
TS Breakdown
Entry
Stop Loss
Target