# Strategy Analysis Report: Canine-Commandment's Polymarket Engine

## 1. Executive Summary
This report analyzes the trading strategy of "Canine-Commandment" (0x1d0034134e339a309700ff2d34e99fa2d48b031), who achieved over $193K in profit on Polymarket. Our reverse-engineering reveals a **High-Frequency Momentum Scalping** strategy primarily focused on ultra-short-term Crypto Binary Options (5-15 minute intervals).

## 2. Trading Profile
- **Primary Markets:** Bitcoin/Ethereum/Solana "Up or Down" (Interval based).
- **Trade Volume:** 5,000+ trades (indicates high automation/bot usage).
- **Activity Window:** Highly active around 04:00 UTC.
- **Side Bias:** 78% BUY, 22% SELL. The trader tends to hold positions to resolution or aggressively enter positions.

## 3. Strategy Identification
The trader does not bet on long-term political or news events. Instead, they exploit micro-inefficiencies in short-term crypto price predictions.

**Key Hypothesis:**
The trader uses a low-latency execution engine to bridge the gap between spot exchange prices (Binance/Coinbase) and Polymarket CLOB (Central Limit Order Book) prices.

## 4. Backtesting Results
Our backtest against 1-minute BTC/USDT data showed that a simple "5-minute momentum follow" only has a **2.21% correlation** with the trader's entries.

**Conclusion from Backtest:**
The strategy is **not** simple trend following. It is likely a **latency-arbitrage** or **order-book imbalance** strategy that operates on a sub-minute timescale, which is not captured by 1-minute aggregated candles.

## 5. Technical Recommendations
To replicate this strategy, a developer would need:
1. **Polymarket CLOB API access** with low-latency WebSocket connection.
2. **Real-time order book monitoring** of major spot exchanges.
3. **Automated execution** capable of placing trades within <1 second of price movements.

## 6. Project Setup & Reproducibility
The provided tool (`polymarket_engine`) allows users to:
- Fetch full trade history via Polymarket Data API.
- Fetch correlated market data from Binance.
- Run the backtesting engine locally on Windows/Linux/macOS.

=====================================================================
# Strategy Mechanism & Execution Flow (v2.7.0)

This document outlines the operational flow and technical mechanics of the PolymarketScope trading engine.

## 1. High-Level Operational Cycle
The engine operates on a continuous loop, synchronized with Polymarket's 5-minute Bitcoin price prediction cycles.

### Phase I: Synchronization & Settlement
- **Window Alignment:** Calculates the exact start and end of the current 5-minute market window.
- **Pending Settlement Check:** Queries the Gamma API for the resolution status of previous trades stored in `last_trade.json`.
- **Notification:** Alerts the operator via console if a market has resolved and is ready for manual claim.

### Phase II: Market Discovery
- **Gamma API Polling:** Searches for active "Will Bitcoin be above X at Y?" markets.
- **Token Identification:** Dynamically maps outcomes (e.g., "Yes" = UP, "No" = DOWN) and extracts the relevant `conditionId` and `tokenID`.

### Phase III: Real-Time Analysis (The "Scalp" Window)
- **Data Ingestion:** Streams real-time BTC-USD price data from Coinbase.
- **Momentum Detection:** Calculates price change relative to the `momentum_threshold` (default: 0.04%).
- **Pattern Recognition:** 
    - **Reversal:** Detects exhaustion wicks and resistance/support rejections.
    - **Momentum:** Identifies strong breakouts confirmed by the 3-minute EMA trend filter.

### Phase IV: Order Execution
- **Pre-Flight Checks:** Verifies account balance and ensures no trade has already been executed in the current window.
- **Limit Order Placement:** Places a limit order on the Polymarket CLOB with a predefined price cap (default: $0.55).
- **Verification:** Confirms order placement via trade history reconciliation to handle potential API timeouts safely.

## 2. Strategy Parameters

| Parameter | Default Value | Description |
| :--- | :--- | :--- |
| `Momentum Threshold` | 0.0004 (0.04%) | Minimum price movement required to trigger a signal. |
| `Price Limit` | 0.55 USDC | The maximum price the bot is willing to pay per share. |
| `EMA Filter` | 3-minute | Trend confirmation to avoid counter-trend trades. |
| `Window Lock` | 5-minute | Ensures only one trade is placed per prediction event. |

## 3. Technical Stack
- **API Interactions:** `requests` for RESTful polling (Coinbase, Gamma).
- **Execution Engine:** `py-clob-client` for secure order signing and execution.
- **State Management:** JSON-based persistent storage for cross-session continuity.

---
*Documentation updated for PolymarketScope Production Release v2.7.0.*
