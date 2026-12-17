# AWM-9-Red-Persistence — Complete Strategy Manual

## 1. Strategy Overview & Why It Exists
**AWM-9-Red-Persistence** (*All-Weather Momentum 9 + 2-Month RED Persistence*) is a strictly **1x unleveraged, long-only** monthly ETF allocation strategy designed for long-horizon retirement accounts (`$800,000` reference IRA).

It is identical to **[`AWM-9`](../awm_9/STRATEGY_MANUAL.md)** except for **one anti-whipsaw rule** designed to fix the single biggest weakness of trend-following strategies—sideways chop (`2011–2012`, `2015–2016`) and 1-month flash crashes (`March 2020`):
* **Standard `AWM-9`:** Drops immediately from `GREEN` (`100%`) $\rightarrow$ `RED` (`35%`) on the **1st** month-end below `0.98 × SMA200` with negative 10M return.
* **`AWM-9-Red-Persistence`:** Requires **2 consecutive month-end closes** in raw `RED` before dropping to `RED` (`35% / 65%`). On **Month 1**, it steps down to **`YELLOW` (`60% / 40%`)** instead. If Month 2 recovers back above `0.98 × SMA200` or positive 10M return, the `RED` streak resets to `0/2` and the portfolio avoids selling at the bottom of a single-month V-crash.

### Economic Rationale
Real structural bear markets (`2000–2002`, `2008`, `2022`) persist below `SMA200` for **many consecutive months**, so confirming on Month 2 still protects the portfolio through the core of the crash. Single-month panic breaks (`2011`, `2015`, `March 2020`) frequently snap right back on Month 2—so stepping down to `60/40` on Month 1 cuts risk immediately without overreacting to false breakouts.

```mermaid
flowchart TD
    A["Month-End Close (Last Trading Day, 16:00 ET)<br/>Compute Raw AWM-9 Regime: SPY vs SMA200, 10M Return, 20D Vol"] --> B{"Raw Regime?"}

    B -->|"GREEN<br/>SPY >= SMA200 & Vol20 <= 28%"| G["Reset RED Streak = 0/2<br/>100% EQUITIES<br/>20% VOO + 60% #1 + 20% #2 of {QQQM, VUG, VTV}<br/>(Guard: QQQM > QQQM_SMA200 for #1)"]

    B -->|"YELLOW<br/>Not RED & (SPY < SMA200 or Vol20 > 28%)"| Y["Reset RED Streak = 0/2<br/>60% EQUITIES / 40% DEFENSIVE<br/>30% VOO + 30% #1 (Guarded)<br/>+ 40% SGOV / GLDM / TLT"]

    B -->|"Raw RED<br/>SPY < 0.98*SMA200 & 10M < 0%"| S{"Consecutive RED<br/>Month-Ends?"}

    S -->|"Month 1 (Streak 1/2)<br/>Unconfirmed Drop"| Y1["Hold at YELLOW (60% / 40%)<br/>30% VOO + 30% #1 (Guarded)<br/>+ 40% SGOV / GLDM / TLT"]

    S -->|"Month 2+ (Streak >= 2/2)<br/>Confirmed Bear Market"| R["Enter RED (35% / 65%)<br/>15% VOO + 10% XLV + 10% XLP<br/>+ 65% SGOV / GLDM / TLT<br/>(Exits RED only if SPY > 1.01*SMA200)"]

    G --> D["Turnover Deadband (+/-5%)<br/>Trade ONLY if Effective Regime Changed OR Max Drift >= 5%"]
    Y --> D
    Y1 --> D
    R --> D
    D --> E["Execute Next Trading Day (t+1)<br/>Marketable Limit Orders 09:35-10:00 ET"]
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
* Evaluate signals **strictly after 16:00 ET on the last trading day of each calendar month**. No mid-month triggers.

### B. 2-Month `RED` Persistence State Machine
Let `TR = SPY_Close / SMA200(SPY)`, `M10 = SPY 210-day return`, and `Vol20 = 20-day annualized realized volatility of SPY`:
1. **Compute Raw Regime** (relative to prior effective regime `prev_eff`):
   * If `prev_eff == RED`: stays `Raw RED` until `TR > 1.01` **OR** (`TR > 0.99` and `M10 > +2.0%`). Otherwise `YELLOW` if `Vol20 > 28%`, else `GREEN`.
   * If `prev_eff != RED`: `Raw RED` if `TR < 0.98` **AND** `M10 < 0%`; else `YELLOW` if `TR < 1.00` **OR** `Vol20 > 28%`; else `GREEN`.
2. **Apply 2-Month Persistence Filter:**
   * If `Raw Regime == RED`: increment `red_streak += 1`.
     * If `red_streak == 1`: **`Effective Regime = YELLOW` (`60% / 40%`)**
     * If `red_streak >= 2`: **`Effective Regime = RED` (`35% / 65%`)**
   * Else (`GREEN` or `YELLOW`): reset `red_streak = 0`, **`Effective Regime = Raw Regime`**.

### C. Equity Factor Ranking & `QQQM > SMA200` Own-Trend Guard
Score each of `{QQQM, VUG, VTV}`:
$$\text{Score}(f) = \frac{0.5 \times \text{Ret}_{126\text{d}}(f) + 0.5 \times \text{Ret}_{252\text{d}}(f)}{\max(\text{Vol}_{126\text{d}}(f),\ 0.08)}$$
* **Own-Trend Guard:** If `QQQM` ranks #1 **but** `QQQM_Close <= SMA200(QQQM)`, `QQQM` is automatically demoted to #2.
* `GREEN` (`100%`): `20% VOO` + `60%` #1 + `20%` #2
* `YELLOW` (`60%`): `30% VOO` + `30%` #1
* `RED` (`35%`): `15% VOO` + `10% XLV` + `10% XLP`

### D. All-Weather Defensive Sleeve (`40%` in `YELLOW`, `65%` in `RED`)
No macro/CPI/Fed forecasting. **`SGOV` is the permanent safe-haven floor (`50%–100%` of the defensive sleeve)**. `GLDM` and `TLT` qualify individually **only if** **(1) `Price > SMA200`** **AND** **(2) `126d Return > SGOV 126d Return`**:
* **Both pass:** `1/3 SGOV / 1/3 GLDM / 1/3 TLT`
* **Only 1 passes:** `50% SGOV / 50% qualifying ETF` (`TLT` in deflationary crashes like `2008`; `GLDM` in inflationary bears like `2022`)
* **Neither passes:** `100% SGOV`

### E. Rebalance Deadband & Execution
* **Deadband (`±5%`):** Skip trading if `Effective Regime` did not change and `max(|TargetWeight - CurrentWeight|) < 5.0%`.
* **Execution:** Marketable limit orders between **09:35–10:00 ET** on the next trading day (`t+1`), sells before buys.

---

## 4. Backtest Summary (`$800,000` Start, Through `2026-12-17`)

| Audit Window | End Value | CAGR | Max DD | Sharpe | Beta | CAPM Alpha ($t$-stat) | Annual Turnover |
| :--- | ---: | ---: | ---: | ---: | ---: | :---: | ---: |
| **`2000–2026` (`3 bps` RT)** | **\$15,781,170** | **11.86%** | **-24.41%** | **0.72** | 0.59 | **+5.78%** (`t = +3.33`) | **209.0%** |
| `2000–2026` (`3x`: `9 bps` RT) | \$15,255,640 | 11.72% | -24.41% | 0.71 | 0.59 | +5.65% (`t = +3.25`) | 209.0% |
| **`2006–2026` (`3 bps` RT)** | **\$10,183,784** | **12.85%** | **-23.16%** | **0.79** | 0.62 | **+5.16%** (`t = +2.80`) | **226.3%** |
| `2006–2026` (`3x`: `9 bps` RT) | \$9,895,069 | 12.70% | -23.18% | 0.78 | 0.62 | +5.02% (`t = +2.72`) | 226.3% |
| *Ref: Standard `AWM-9` (`2000–2026`)* | \$13,369,159 | 11.17% | -24.41% | 0.68 | 0.57 | +5.27% (`t = +2.98`) | 215.1% |
| *Ref: `100% SPY` (`2000–2026`)* | \$6,662,789 | 8.16% | -55.19% | 0.41 | 1.00 | 0.00% | 0.0% |

### Honest Risk & Due-Diligence Caveats
1. **In-Sample Selection Warning:** Because `2-Month RED Persistence` was selected after inspecting `2011–2012` and `2015–2016` whipsaw lag, `2000–2026` is in-sample for this rule (count of trials = 4 anti-whipsaw mechanisms tested).
2. **Month-1 Crash Exposure Tradeoff:** Staying at `60%` equities (`YELLOW`) during Month 1 of a raw `RED` signal instead of dropping straight to `35%` increases exposure during the first month of a severe crash (`2008` calendar year was `-3.49%` vs. `-2.51%` for standard `AWM-9`).

---

## 5. Year-by-Year Backtest Results (`2000–2026`, `3 bps` RT)

| Year | **AWM-9-Red-Persistence** | Standard `AWM-9` | `100% SPY` B&H | **RP vs `SPY` Spread** |
| :---: | ---: | ---: | ---: | ---: |
| `2000*` | -0.68% | -1.09% | -5.18% | **+4.50%** |
| `2001` | -1.71% | -1.33% | -11.76% | **+10.05%** |
| `2002` | +1.86% | +1.86% | -21.58% | **+23.44%** |
| `2003` | +31.67% | +31.67% | +28.18% | **+3.49%** |
| `2004` | +13.14% | +13.14% | +10.70% | **+2.44%** |
| `2005` | +5.85% | +5.85% | +4.83% | **+1.02%** |
| `2006` | +18.14% | +18.14% | +15.85% | **+2.29%** |
| `2007` | +10.05% | +10.05% | +5.15% | **+4.90%** |
| `2008` | -3.49% | -2.51% | -36.79% | **+33.30%** |
| `2009` | +19.21% | +19.21% | +26.35% | -7.14% |
| `2010` | +16.16% | +16.16% | +15.06% | **+1.10%** |
| `2011` | **-0.83%** | -3.02% | +1.89% | -2.72% |
| `2012` | **+19.25%** | +13.57% | +15.99% | **+3.26%** |
| `2013` | +33.88% | +33.88% | +32.31% | **+1.57%** |
| `2014` | +13.59% | +13.59% | +13.46% | **+0.13%** |
| `2015` | **+0.65%** | -1.83% | +1.23% | -0.58% |
| `2016` | +5.68% | +5.65% | +12.00% | -6.32% |
| `2017` | +21.98% | +21.98% | +21.71% | **+0.27%** |
| `2018` | -2.69% | -2.69% | -4.57% | **+1.88%** |
| `2019` | **+22.47%** | +21.14% | +31.22% | -8.75% |
| `2020` | **+31.60%** | +26.55% | +18.33% | **+13.27%** |
| `2021` | +20.62% | +20.62% | +28.73% | -8.11% |
| `2022` | **-10.89%** | -12.01% | -18.18% | **+7.29%** |
| `2023` | **+24.73%** | +22.67% | +26.18% | -1.45% |
| `2024` | +18.54% | +18.54% | +24.89% | -6.35% |
| `2025` | +16.29% | +16.29% | +17.72% | -1.43% |
| `2026` | +8.82% | +8.82% | +5.32% | **+3.50%** |

*Beat `SPY` in **`18 / 27` years (`66.7%`)**, including `6 / 6` (`100%`) of `SPY` down years.*
