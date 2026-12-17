# AWM-9 (All-Weather Momentum 9) — Complete Strategy Manual

## 1. Strategy Objective & Architecture
**AWM-9** is a strictly **1x unleveraged, long-only** monthly ETF allocation strategy for tax-advantaged retirement accounts (e.g., `$800,000` IRA). It pairs a **high-conviction `20/60/20` bull-market momentum sleeve** (capable of holding `60%` `QQQM` in confirmed uptrends to match/beat `SPY` even in right-tail `P90` bull markets) with a **strict `SMA200` regime shield** and an **all-weather defensive sleeve** (`SGOV` + trend-filtered `GLDM` / `TLT`) plus a **defensive recession equity floor** (`XLV` + `XLP`).

```mermaid
flowchart TD
    A["Month-End Close (Last Trading Day, 16:00 ET)<br/>Compute SPY vs SMA200, 10M Return, 20D Vol, Factor Scores & Defensive Trends"] --> B{"Step 1: Macro Regime Gate<br/>(With Hysteresis)"}

    B -->|"GREEN: Bull<br/>SPY >= SMA200 & Vol20 <= 28%"| C["100% EQUITIES<br/>20% VOO Core<br/>+ 60% Rank #1 + 20% Rank #2 of {QQQM, VUG, VTV}<br/>(Guard: QQQM must be > QQQM_SMA200 to take #1)"]

    B -->|"YELLOW: Caution<br/>Not RED, & (SPY < SMA200 or Vol20 > 28%)"| D["60% EQUITIES / 40% DEFENSIVE<br/>30% VOO + 30% Rank #1 (Guarded)<br/>+ 40% All-Weather Defensive Sleeve"]

    B -->|"RED: Confirmed Bear<br/>SPY < 0.98*SMA200 & 10M Ret < 0%<br/>(Exits RED only if SPY > 1.01*SMA200)"| E["35% EQUITIES / 65% DEFENSIVE<br/>15% VOO + 10% XLV + 10% XLP<br/>+ 65% All-Weather Defensive Sleeve"]

    C --> F["Step 2: Turnover Deadband (+/-5%)<br/>Trade ONLY if Regime Changed OR Max Drift >= 5%"]
    D --> F
    E --> F
    F --> G["Step 3: Next-Day Execution<br/>Marketable Limit Orders 09:35-10:00 ET (t+1)"]
```

---

## 2. ETF Universe (9 Ultra-Low-Cost ETFs)

| Role | Ticker | Exposure | Expense Ratio |
| :--- | :---: | :--- | :---: |
| Core Equity | `VOO` | Vanguard S&P 500 ETF | `0.03%` |
| Offensive Factors | `QQQM` | Invesco NASDAQ-100 ETF | `0.15%` |
| Offensive Factors | `VUG` | Vanguard US Large-Cap Growth ETF | `0.04%` |
| Offensive Factors | `VTV` | Vanguard US Large-Cap Value ETF | `0.04%` |
| `RED` Bear Equity Floor | `XLV` | Health Care Select Sector SPDR | `0.09%` |
| `RED` Bear Equity Floor | `XLP` | Consumer Staples Select Sector SPDR | `0.09%` |
| All-Weather Defensive | `SGOV` | iShares 0–3 Month Treasury Bond ETF | `0.09%` |
| All-Weather Defensive | `GLDM` | SPDR Gold MiniShares Trust | `0.10%` |
| All-Weather Defensive | `TLT` | iShares 20+ Year Treasury Bond ETF | `0.15%` |

---

## 3. Exact Entry, Rebalance, and Exit Rules

### A. Signal Cadence (Strict End-of-Month Only)
* Evaluate signals **strictly after 16:00 ET on the last trading day of each calendar month**.
* **No mid-month panic triggers** (ablation proved mid-month triggers added whipsaw and reduced CAGR).

### B. Regime Entry & Exit Rules (Hysteresis State Machine)
Let `TR = SPY_Close / SMA200(SPY)`, `M10 = SPY 210-day return`, and `Vol20 = 20-day annualized realized volatility of SPY`:
1. **Entering `RED` (Confirmed Bear Exit from Full Equities):** Triggered if `TR < 0.98` (more than `2%` below `SMA200`) **AND** `M10 < 0%`.
2. **Exiting `RED` (Bear Re-Entry Hysteresis):** Once in `RED`, the portfolio **remains in `RED`** until either `TR > 1.01` (`+1%` above `SMA200`) **OR** (`TR > 0.99` and `M10 > +2.0%`). Upon exiting `RED`, it moves to `YELLOW` if `Vol20 > 28%`, else `GREEN`.
3. **Entering `YELLOW` (Caution Trim):** If not `RED`, triggered if `TR < 1.00` **OR** `Vol20 > 28%`.
4. **Entering `GREEN` (Full Bull):** `TR >= 1.00` **AND** `Vol20 <= 28%`.

### C. Equity Factor Ranking & `QQQM > SMA200` Own-Trend Guard
Score each of `{QQQM, VUG, VTV}` using strictly past total returns:
$$\text{Score}(f) = \frac{0.5 \times \text{Ret}_{126\text{d}}(f) + 0.5 \times \text{Ret}_{252\text{d}}(f)}{\max(\text{Vol}_{126\text{d}}(f),\ 0.08)}$$
* **Own-Trend Guard:** If `QQQM` ranks #1 **but** `QQQM_Close <= SMA200(QQQM)`, `QQQM` is automatically demoted to #2 (preventing `60%` tech concentration in a Nasdaq downtrend).
* **Exact Equity Sleeve Weights:**
  * `GREEN` (`100%`): `20% VOO` + `60%` Rank #1 + `20%` Rank #2
  * `YELLOW` (`60%`): `30% VOO` + `30%` Rank #1
  * `RED` (`35%`): `15% VOO` + `10% XLV` + `10% XLP`

### D. All-Weather Defensive Sleeve Rules (`40%` in `YELLOW`, `65%` in `RED`)
The defensive sleeve does **not** forecast inflation, CPI, or Fed policy—it lets actual bond and gold prices determine which safe haven is working. **`SGOV` (0–3M T-Bills) is always the permanent floor (`50%–100%` of the defensive sleeve)**, while **`TLT`** and **`GLDM`** are trend-filtered add-ons evaluated individually at month-end against two yes/no tests:
1. **`Price > SMA200`** *(is the safe haven in an uptrend?)*
2. **`126-Day (6M) Return > SGOV 126-Day Return`** *(is it actually beating risk-free T-Bills?)*

* **Both `GLDM` and `TLT` pass:** Split defensive budget **1/3 `SGOV` / 1/3 `GLDM` / 1/3 `TLT`**
* **Only 1 passes:** Split defensive budget **50% `SGOV` / 50% qualifying ETF**
* **Neither passes:** **100% `SGOV`**

#### How This Automatically Adapts Across Bear-Market Types
| Bear-Market Type | Price Behavior of `TLT` & `GLDM` | Passes Both Tests? | Automatic Defensive Allocation |
| :--- | :--- | :---: | :--- |
| **Deflationary Crash (`2008`, `2020`)** | Rates fall / flight to safety $\rightarrow$ `TLT` surges above `SMA200` and beats `SGOV` | **`TLT` = YES** (`GLDM` optional) | **50% `SGOV` / 50% `TLT`** *(or 1/3 each if `GLDM` also passes)* |
| **Inflation / Rate-Hike Bear (`2022`)** | Rates rise $\rightarrow$ `TLT` drops below `SMA200` (`0%` instantly); `GLDM` holds up or rallies | **`TLT` = NO** · `GLDM` = YES/NO | **50% `SGOV` / 50% `GLDM`** *(or **100% `SGOV`** if gold also lags)* |
| **Liquidity Squeeze / High-Rate Chop** | Both `TLT` and `GLDM` are below `SMA200` or lagging T-Bills | **Both = NO** | **100% `SGOV`** *(earns short-term T-Bill yield with zero duration risk)* |

### E. Rebalance Deadband & Trade Execution
* **Deadband (`±5%`):** If the regime did **not** change and `max(|TargetWeight - CurrentWeight|) < 5.0%`, **skip trading completely** (`~5–6` trades/year average).
* **Execution Timing:** Place marketable limit orders between **09:35–10:00 ET** on the next trading day (`t+1`), selling reductions first and buying additions second.

---

## 4. Backtest & Monte Carlo Verification Summary

| Audit Window (`$800K` Start) | End Value | CAGR | Max DD | Sharpe | Beta | CAPM Alpha ($t$-stat) | Annual Turnover |
| :--- | ---: | ---: | ---: | ---: | ---: | :---: | ---: |
| **`2000–2026` (`3 bps` RT)** | **\$13,230,999** | **11.12%** | **-24.41%** | **0.68** | 0.57 | **+5.28%** (`t = +2.99`) | 215.1% |
| `2000–2026` (`3x`: `9 bps` RT) | \$12,777,942 | 10.98% | -24.41% | 0.67 | 0.57 | +5.15% (`t = +2.92`) | 215.1% |
| **`2006–2026` (`3 bps` RT)** | **\$8,540,212** | **11.91%** | **-23.16%** | **0.74** | 0.60 | **+4.56%** (`t = +2.41`) | 234.0% |
| `2006–2026` (`3x`: `9 bps` RT) | \$8,290,055 | 11.75% | -23.18% | 0.73 | 0.60 | +4.42% (`t = +2.34`) | 234.0% |
| `100% SPY` (`2000–2026`) | \$6,508,527 | 8.07% | -55.19% | 0.40 | 1.00 | 0.00% | 0.0% |

* **10,000-Path 20-Year Block-Bootstrap Monte Carlo (`2006–2026`, `63`-day blocks, `5 bps` RT):** `P5 = $3.18M`, `P50 = $7.49M`, **`P90 = $14.30M`** (beats `SPY` `P90` of `$14.10M`), Median MaxDD **`-24.57%`** (vs. `-42.85%` `SPY`), Beat `SPY` **`72.0%`** of paths.
* **200-Permutation Placebo Test (`2006–2026`):** Real Sharpe `0.73` vs. placebo median `0.54` ($p = 0.01$); real MaxDD `-23.16%` vs. placebo median `-50.59%` ($p = 0.00$).

---

## 5. Year-by-Year Backtest Results (`2000–2026`, `3 bps` RT)

| Year | AWM-9 Return | `100% SPY` B&H | Active Spread (Alpha) |
| :---: | ---: | ---: | ---: |
| `2000*` | -1.09% | -5.18% | **+4.09%** |
| `2001` | -1.33% | -11.76% | **+10.43%** |
| `2002` | +1.86% | -21.58% | **+23.44%** |
| `2003` | +31.67% | +28.18% | **+3.49%** |
| `2004` | +13.14% | +10.70% | **+2.44%** |
| `2005` | +5.85% | +4.83% | **+1.02%** |
| `2006` | +18.14% | +15.85% | **+2.29%** |
| `2007` | +10.05% | +5.15% | **+4.90%** |
| `2008` | -2.51% | -36.80% | **+34.29%** |
| `2009` | +19.21% | +26.35% | -7.14% |
| `2010` | +16.16% | +15.06% | **+1.10%** |
| `2011` | -3.02% | +1.90% | -4.92% |
| `2012` | +13.57% | +15.99% | -2.42% |
| `2013` | +33.88% | +32.31% | **+1.57%** |
| `2014` | +13.59% | +13.46% | **+0.13%** |
| `2015` | -1.83% | +1.23% | -3.06% |
| `2016` | +5.65% | +12.00% | -6.35% |
| `2017` | +21.98% | +21.71% | **+0.27%** |
| `2018` | -2.69% | -4.57% | **+1.88%** |
| `2019` | +21.14% | +31.22% | -10.08% |
| `2020` | +26.55% | +18.33% | **+8.22%** |
| `2021` | +20.62% | +28.73% | -8.11% |
| `2022` | -12.01% | -18.18% | **+6.17%** |
| `2023` | +22.67% | +26.18% | -3.51% |
| `2024` | +18.54% | +24.89% | -6.35% |
| `2025` | +16.29% | +17.72% | -1.43% |
| `2026` | +7.70% | +2.88% | **+4.82%** |

*Beat `SPY` in `17 / 27` years (`63.0%`), including `6 / 6` (`100%`) of `SPY` down years (avg spread `+13.39%`).*
