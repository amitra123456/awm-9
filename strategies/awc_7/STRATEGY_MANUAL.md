# AWC-7 (All-Weather Core 7) — Complete Strategy Manual

## 1. Strategy Objective & Architecture
**AWC-7** is a streamlined, lower-turnover (`~148%–163%/yr`), strictly **1x unleveraged** 7-ETF retirement strategy. Compared to **AWM-9**, it keeps a **larger permanent `40% VOO` S&P 500 anchor** in `GREEN` bull markets (limiting single-factor concentration to `35%`), uses intermediate-duration Treasuries (**`IEF`** instead of `TLT`) in its defensive sleeve, and uses **`20% VOO / 15% VTV`** as its bear-market equity floor—prioritizing simplicity, lower turnover, and balanced core exposure.

```mermaid
flowchart TD
    A["Month-End Close (Last Trading Day, 16:00 ET)<br/>Compute SPY vs SMA200, 10M Return, 20D Vol, Factor Scores & Defensive Trends"] --> B{"Step 1: Macro Regime Gate<br/>(With Hysteresis)"}

    B -->|"GREEN: Bull<br/>SPY >= SMA200 & Vol20 <= 28%"| C["100% EQUITIES<br/>40% VOO Core Anchor<br/>+ 35% Rank #1 + 25% Rank #2 of {QQQM, VUG, VTV}"]

    B -->|"YELLOW: Caution<br/>Not RED, & (SPY < SMA200 or Vol20 > 28%)"| D["60% EQUITIES / 40% DEFENSIVE<br/>30% VOO + 30% Rank #1<br/>+ 40% All-Weather Defensive Sleeve (SGOV/GLDM/IEF)"]

    B -->|"RED: Confirmed Bear<br/>SPY < 0.98*SMA200 & 10M Ret < 0%<br/>(Exits RED only if SPY > 1.01*SMA200)"| E["35% EQUITIES / 65% DEFENSIVE<br/>20% VOO + 15% VTV<br/>+ 65% All-Weather Defensive Sleeve (SGOV/GLDM/IEF)"]

    C --> F["Step 2: Turnover Deadband (+/-5%)<br/>Trade ONLY if Regime Changed OR Max Drift >= 5%"]
    D --> F
    E --> F
    F --> G["Step 3: Next-Day Execution<br/>Marketable Limit Orders 09:35-10:00 ET (t+1)"]
```

---

## 2. ETF Universe (7 Ultra-Low-Cost ETFs)

| Role | Ticker | Exposure | Expense Ratio |
| :--- | :---: | :--- | :---: |
| Core Equity | `VOO` | Vanguard S&P 500 ETF | `0.03%` |
| Offensive Factors | `QQQM` | Invesco NASDAQ-100 ETF | `0.15%` |
| Offensive Factors | `VUG` | Vanguard US Large-Cap Growth ETF | `0.04%` |
| Offensive / Floor | `VTV` | Vanguard US Large-Cap Value ETF | `0.04%` |
| All-Weather Defensive | `SGOV` | iShares 0–3 Month Treasury Bond ETF | `0.09%` |
| All-Weather Defensive | `GLDM` | SPDR Gold MiniShares Trust | `0.10%` |
| All-Weather Defensive | `IEF` | iShares 7–10 Year Treasury Bond ETF | `0.15%` |

---

## 3. Exact Entry, Rebalance, and Exit Rules

### A. Signal Cadence (Strict End-of-Month Only)
* Evaluate signals **strictly after 16:00 ET on the last trading day of each calendar month**.

### B. Regime Entry & Exit Rules (Hysteresis State Machine)
Let `TR = SPY_Close / SMA200(SPY)`, `M10 = SPY 210-day return`, and `Vol20 = 20-day annualized realized volatility of SPY`:
1. **Entering `RED` (Confirmed Bear):** `TR < 0.98` **AND** `M10 < 0%`.
2. **Exiting `RED` (Hysteresis Re-Entry):** Remains `RED` until `TR > 1.01` **OR** (`TR > 0.99` and `M10 > +2.0%`). Exits to `YELLOW` if `Vol20 > 28%`, else `GREEN`.
3. **Entering `YELLOW` (Caution):** Not `RED`, and (`TR < 1.00` **OR** `Vol20 > 28%`).
4. **Entering `GREEN` (Bull):** `TR >= 1.00` **AND** `Vol20 <= 28%`.

### C. Equity Factor Ranking & Allocation
Score each of `{QQQM, VUG, VTV}`:
$$\text{Score}(f) = \frac{0.5 \times \text{Ret}_{126\text{d}}(f) + 0.5 \times \text{Ret}_{252\text{d}}(f)}{\max(\text{Vol}_{126\text{d}}(f),\ 0.08)}$$
* `GREEN` (`100%`): `40% VOO` + `35%` Rank #1 + `25%` Rank #2
* `YELLOW` (`60%`): `30% VOO` + `30%` Rank #1
* `RED` (`35%`): `20% VOO` + `15% VTV`

### D. All-Weather Defensive Sleeve Rules (`40%` in `YELLOW`, `65%` in `RED`)
The defensive sleeve does **not** forecast inflation, CPI, or Fed policy—it lets actual bond and gold prices determine which safe haven is working. **`SGOV` (0–3M T-Bills) is always the permanent floor (`50%–100%` of the defensive sleeve)**, while **`IEF`** and **`GLDM`** are trend-filtered add-ons evaluated individually at month-end against two yes/no tests:
1. **`Price > SMA200`** *(is the safe haven in an uptrend?)*
2. **`126-Day (6M) Return > SGOV 126-Day Return`** *(is it actually beating risk-free T-Bills?)*

* **Both `GLDM` and `IEF` pass:** Split defensive budget **1/3 `SGOV` / 1/3 `GLDM` / 1/3 `IEF`**
* **Only 1 passes:** Split defensive budget **50% `SGOV` / 50% qualifying ETF**
* **Neither passes:** **100% `SGOV`**

#### How This Automatically Adapts Across Bear-Market Types
| Bear-Market Type | Price Behavior of `IEF` & `GLDM` | Passes Both Tests? | Automatic Defensive Allocation |
| :--- | :--- | :---: | :--- |
| **Deflationary Crash (`2008`, `2020`)** | Rates fall / flight to safety $\rightarrow$ `IEF` rises above `SMA200` and beats `SGOV` | **`IEF` = YES** (`GLDM` optional) | **50% `SGOV` / 50% `IEF`** *(or 1/3 each if `GLDM` also passes)* |
| **Inflation / Rate-Hike Bear (`2022`)** | Rates rise $\rightarrow$ `IEF` drops below `SMA200` (`0%` instantly); `GLDM` holds up or rallies | **`IEF` = NO** · `GLDM` = YES/NO | **50% `SGOV` / 50% `GLDM`** *(or **100% `SGOV`** if gold also lags)* |
| **Liquidity Squeeze / High-Rate Chop** | Both `IEF` and `GLDM` are below `SMA200` or lagging T-Bills | **Both = NO** | **100% `SGOV`** *(earns short-term T-Bill yield with zero duration risk)* |

### E. Rebalance Deadband & Execution
* **Deadband (`±5%`):** Skip trading if the regime did not change and no ETF drifted `>= 5.0%` from target (`~5` trades/year average).
* **Execution Timing:** Place marketable limit orders between **09:35–10:00 ET** on the next trading day (`t+1`).

---

## 4. Backtest Summary (`$800,000` Start)

| Audit Window | End Value | CAGR | Max DD | Sharpe | Beta | CAPM Alpha ($t$-stat) | Annual Turnover |
| :--- | ---: | ---: | ---: | ---: | ---: | :---: | ---: |
| **`2000–2026` (`3 bps` RT)** | **\$11,140,332** | **10.36%** | **-25.19%** | **0.63** | 0.62 | **+4.18%** (`t = +2.85`) | **147.9%** |
| `2000–2026` (`3x`: `9 bps` RT) | \$10,875,659 | 10.26% | -25.27% | 0.63 | 0.62 | +4.09% (`t = +2.79`) | 147.9% |
| **`2006–2026` (`3 bps` RT)** | **\$7,489,739** | **11.21%** | **-25.19%** | **0.69** | 0.65 | **+3.39%** (`t = +2.18`) | **162.5%** |
| `2006–2026` (`3x`: `9 bps` RT) | \$7,336,082 | 11.10% | -25.27% | 0.68 | 0.65 | +3.30% (`t = +2.11`) | 162.5% |
| `100% SPY` (`2000–2026`) | \$6,508,527 | 8.07% | -55.19% | 0.40 | 1.00 | 0.00% | 0.0% |

---

## 5. Year-by-Year Backtest Results (`2000–2026`, `3 bps` RT)

| Year | AWC-7 Return | `100% SPY` B&H | Active Spread (Alpha) |
| :---: | ---: | ---: | ---: |
| `2000*` | +1.36% | -5.18% | **+6.54%** |
| `2001` | -0.85% | -11.76% | **+10.91%** |
| `2002` | -1.42% | -21.58% | **+20.16%** |
| `2003` | +27.88% | +28.18% | -0.30% |
| `2004` | +11.76% | +10.70% | **+1.06%** |
| `2005` | +4.88% | +4.83% | **+0.05%** |
| `2006` | +16.12% | +15.85% | **+0.27%** |
| `2007` | +9.12% | +5.15% | **+3.97%** |
| `2008` | -11.69% | -36.80% | **+25.11%** |
| `2009` | +22.00% | +26.35% | -4.35% |
| `2010` | +15.77% | +15.06% | **+0.71%** |
| `2011` | -3.65% | +1.90% | -5.55% |
| `2012` | +13.55% | +15.99% | -2.44% |
| `2013` | +33.19% | +32.31% | **+0.88%** |
| `2014` | +13.75% | +13.46% | **+0.29%** |
| `2015` | -2.28% | +1.23% | -3.51% |
| `2016` | +7.79% | +12.00% | -4.21% |
| `2017` | +23.10% | +21.71% | **+1.39%** |
| `2018` | -3.87% | -4.57% | **+0.70%** |
| `2019` | +21.61% | +31.22% | -9.61% |
| `2020` | +23.67% | +18.33% | **+5.34%** |
| `2021` | +24.06% | +28.73% | -4.67% |
| `2022` | -14.76% | -18.18% | **+3.42%** |
| `2023` | +23.29% | +26.18% | -2.89% |
| `2024` | +22.12% | +24.89% | -2.77% |
| `2025` | +16.13% | +17.72% | -1.59% |
| `2026` | +3.64% | +2.88% | **+0.76%** |

*Beat `SPY` in `16 / 27` years (`59.3%`), including `6 / 6` (`100%`) of `SPY` down years.*
