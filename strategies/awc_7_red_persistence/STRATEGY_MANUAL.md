# AWC-7-Red-Persistence (`AWC-7-RP`) — Complete Strategy Manual

## 1. Strategy Overview & Why It Exists
**AWC-7-Red-Persistence** (*All-Weather Core 7 + 2-Month RED Persistence*) is a streamlined, **low-turnover (`< 150%/yr`)**, strictly **1x unleveraged** 7-ETF retirement strategy (`$800,000` reference IRA).

It combines the simplicity and balanced **`40% VOO` core anchor** of **[`AWC-7`](../awc_7/STRATEGY_MANUAL.md)** with the **`2-Month RED Persistence`** anti-whipsaw rule from **[`AWM-9-Red-Persistence`](../awm_9_red_persistence/STRATEGY_MANUAL.md)**:
* On the **1st consecutive month-end** where raw `RED` triggers (`SPY < 0.98 × SMA200` and `10M < 0%`), the portfolio holds at **`YELLOW` (`60%` Equities / `40%` Defensives)** instead of dumping straight to `35%`.
* Only on the **2nd consecutive month-end** in raw `RED` does it step down to **`RED` (`35%` Equities / `65%` Defensives)**.
* If Month 2 recovers to `YELLOW` or `GREEN`, the `RED` streak resets to `0/2`.

Remarkably, this 7-ETF core strategy (`149.0%/yr` turnover) matches standard `AWM-9`'s 20-year CAGR (`11.95%` vs. `11.97%`) while cutting turnover by **`85%/yr`** and keeping only 7 ETFs (`IEF` instead of `TLT`, no `XLV`/`XLP`, and a `40% VOO` core in `GREEN`).

```mermaid
flowchart TD
    A["Month-End Close (Last Trading Day, 16:00 ET)<br/>Compute Raw AWC-7 Regime: SPY vs SMA200, 10M Return, 20D Vol"] --> B{"Raw Regime?"}

    B -->|"GREEN<br/>SPY >= SMA200 & Vol20 <= 28%"| G["Reset RED Streak = 0/2<br/>100% EQUITIES<br/>40% VOO Core + 35% #1 + 25% #2 of {QQQM, VUG, VTV}"]

    B -->|"YELLOW<br/>Not RED & (SPY < SMA200 or Vol20 > 28%)"| Y["Reset RED Streak = 0/2<br/>60% EQUITIES / 40% DEFENSIVE<br/>30% VOO + 30% #1 + 40% SGOV / GLDM / IEF"]

    B -->|"Raw RED<br/>SPY < 0.98*SMA200 & 10M < 0%"| S{"Consecutive RED<br/>Month-Ends?"}

    S -->|"Month 1 (Streak 1/2)"| Y1["Hold at YELLOW (60% / 40%)<br/>30% VOO + 30% #1 + 40% SGOV / GLDM / IEF"]

    S -->|"Month 2+ (Streak >= 2/2)"| R["Enter RED (35% / 65%)<br/>20% VOO + 15% VTV + 65% SGOV / GLDM / IEF<br/>(Exits RED only if SPY > 1.01*SMA200)"]

    G --> D["Turnover Deadband (+/-5%)<br/>Trade ONLY if Effective Regime Changed OR Max Drift >= 5%"]
    Y --> D
    Y1 --> D
    R --> D
    D --> E["Execute Next Trading Day (t+1)<br/>Marketable Limit Orders 09:35-10:00 ET"]
```

---

## 2. ETF Universe (7 Ultra-Low-Cost ETFs)

| Role | Ticker | Exposure | Expense Ratio |
| :--- | :---: | :--- | :---: |
| Core Equity Anchor | `VOO` | Vanguard S&P 500 ETF | `0.03%` |
| Offensive Factors | `QQQM` | Invesco NASDAQ-100 ETF | `0.15%` |
| Offensive Factors | `VUG` | Vanguard US Large-Cap Growth ETF | `0.04%` |
| Offensive / Floor | `VTV` | Vanguard US Large-Cap Value ETF | `0.04%` |
| All-Weather Defensive | `SGOV` | iShares 0–3 Month Treasury Bond ETF *(permanent floor)* | `0.09%` |
| All-Weather Defensive | `GLDM` | SPDR Gold MiniShares Trust *(trend-filtered)* | `0.10%` |
| All-Weather Defensive | `IEF` | iShares 7–10 Year Treasury Bond ETF *(trend-filtered)* | `0.15%` |

---

## 3. Exact Entry, Rebalance, and Exit Rules

1. **Strict End-of-Month (EOM):** Evaluate strictly after `16:00 ET` on the last trading day of each calendar month.
2. **2-Month `RED` Persistence:** Compute raw regime (`RED` if `SPY < 0.98 × SMA200` and `10M < 0%`; `YELLOW` if `SPY < SMA200` or `Vol20 > 28%`; else `GREEN`). Require `red_streak >= 2` consecutive raw-`RED` month-ends to enter `RED` (`35/65`); Month 1 stays in `YELLOW` (`60/40`). Exiting `RED` requires `SPY > 1.01 × SMA200` (or `> 0.99 × SMA200` and `10M > +2%`).
3. **Factor Ranking (`{QQQM, VUG, VTV}`):** `Score(f) = (0.5 × Ret_126d + 0.5 × Ret_252d) / max(Vol_126d, 0.08)`.
   * `GREEN`: `40% VOO / 35% #1 / 25% #2`
   * `YELLOW`: `30% VOO / 30% #1`
   * `RED`: `20% VOO / 15% VTV`
4. **All-Weather Defensive Sleeve (`40%` in `YELLOW`, `65%` in `RED`):** `SGOV` is the permanent floor. `GLDM` and `IEF` each qualify **only if** `Price > SMA200` **and** `126d Return > SGOV 126d Return` (both pass $\rightarrow$ `1/3` each; one passes $\rightarrow$ `50% SGOV / 50%` passing; neither $\rightarrow$ `100% SGOV`).
5. **Deadband & Execution:** Skip trading if `Effective Regime` did not change and `max(|Target - Current|) < 5.0%`. Place marketable limit orders `09:35–10:00 ET` on `t+1`.

---

## 4. Backtest & Monte Carlo Summary (`$800,000` Start, Through `2026-12-17`)

| Audit Window | End Value | CAGR | Max DD | Sharpe | Beta | CAPM Alpha ($t$-stat) | Annual Turnover |
| :--- | ---: | ---: | ---: | ---: | ---: | :---: | ---: |
| **`2000–2026` (`3 bps` RT)** | **\$12,788,977** | **10.93%** | -25.65% | **0.67** | 0.63 | **+4.56%** (`t = +3.16`) | **137.3%** |
| `2000–2026` (`3x`: `9 bps` RT) | \$12,506,266 | 10.84% | -25.75% | 0.66 | 0.63 | +4.48% (`t = +3.10`) | 137.3% |
| **`2006–2026` (`3 bps` RT)** | **\$8,603,553** | **11.95%** | -25.65% | **0.73** | 0.67 | **+3.85%** (`t = +2.52`) | **149.0%** |
| `2006–2026` (`3x`: `9 bps` RT) | \$8,441,291 | 11.85% | -25.75% | 0.72 | 0.67 | +3.76% (`t = +2.47`) | 149.0% |
| *Ref: Standard `AWC-7` (`2000–2026`)* | \$11,266,447 | 10.40% | **-25.19%** | 0.64 | 0.62 | +4.16% (`t = +2.84`) | 147.9% |
| *Ref: `100% SPY` (`2000–2026`)* | \$6,674,616 | 8.17% | -55.19% | 0.41 | 1.00 | 0.00% | 0.0% |

* **10,000-Path Paired Block-Bootstrap Monte Carlo (`2006–2026`, `63`-day blocks, `5 bps` RT):** `P5 = $3.22M`, `P50 = $7.67M`, **`P90 = $14.80M`** (beats `SPY` `P90` of `$14.60M`), Median MaxDD **`-25.28%`**, Beat `SPY` **`75.1%`**, Paired `Prob(AWC-7-RP > AWC-7 CAGR) = 99.2%`.
* **Honest Caveat:** Shares the same `13` differing months (`~8` crisis episodes) as `AWM-9-RP` over 27 years (`< 20` events = modest sample), and MaxDD widened slightly by `0.46%` (`-25.19%` $\rightarrow$ `-25.65%`) due to holding `60%` equities on Month 1 of raw `RED`.

---

## 5. Year-by-Year Backtest Results (`2000–2026`, `3 bps` RT)

| Year | **`AWC-7-RP`** | Standard `AWC-7` | `100% SPY` B&H | **`AWC-7-RP` vs `SPY`** |
| :---: | ---: | ---: | ---: | ---: |
| `2000*` | +1.64% | +1.36% | -5.18% | **+6.82%** |
| `2001` | -1.19% | -0.85% | -11.76% | **+10.57%** |
| `2002` | -1.42% | -1.42% | -21.58% | **+20.16%** |
| `2003` | +27.88% | +27.88% | +28.18% | -0.30% |
| `2004` | +11.76% | +11.76% | +10.70% | **+1.06%** |
| `2005` | +4.88% | +4.88% | +4.83% | **+0.05%** |
| `2006` | +16.12% | +16.12% | +15.85% | **+0.27%** |
| `2007` | +9.12% | +9.12% | +5.15% | **+3.97%** |
| `2008` | -12.23% | -11.69% | -36.79% | **+24.56%** |
| `2009` | +22.00% | +22.00% | +26.35% | -4.35% |
| `2010` | +15.77% | +15.77% | +15.06% | **+0.71%** |
| `2011` | **-1.85%** | -3.65% | +1.89% | -3.74% |
| `2012` | **+18.06%** | +13.55% | +15.99% | **+2.07%** |
| `2013` | +33.19% | +33.19% | +32.31% | **+0.88%** |
| `2014` | +13.75% | +13.75% | +13.46% | **+0.29%** |
| `2015` | **+0.73%** | -2.28% | +1.23% | -0.50% |
| `2016` | +7.40% | +7.79% | +12.00% | -4.60% |
| `2017` | +23.10% | +23.10% | +21.71% | **+1.39%** |
| `2018` | -3.87% | -3.87% | -4.57% | **+0.70%** |
| `2019` | **+22.50%** | +21.61% | +31.22% | -8.72% |
| `2020` | **+27.29%** | +23.67% | +18.33% | **+8.96%** |
| `2021` | +24.06% | +24.06% | +28.73% | -4.67% |
| `2022` | **-14.27%** | -14.76% | -18.18% | **+3.91%** |
| `2023` | **+24.21%** | +23.29% | +26.18% | -1.97% |
| `2024` | +22.12% | +22.12% | +24.89% | -2.77% |
| `2025` | +16.13% | +16.13% | +17.72% | -1.59% |
| `2026` | +4.81% | +4.81% | +5.51% | -0.70% |

*Beat `SPY` in `16 / 27` years (`59.3%`), including `6 / 6` (`100%`) of `SPY` down years.*
