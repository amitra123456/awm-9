# AWM-9 Family: 20-Year All-Weather IRA Portfolio Strategies

Four strictly **1x unleveraged**, ultra-low-cost (`~0.06%–0.08%` weighted ER) monthly ETF allocation engines designed for long-horizon retirement accounts (`$800,000` reference capital), built with zero leverage, zero options, zero lookahead, and institutional due-diligence verification.

---

## Strategy Family Comparison

| Metric (`$800,000` Start, `3 bps` RT, through `2026-12-17`) | **`AWM-9-RP`** *(Mom + 2M RED)* | **`AWM-9`** *(Mom)* | **`AWC-7-RP`** *(Core + 2M RED)* | **`AWC-7`** *(Core)* | **`100% SPY`** | **MS (`Net 1.11%`)** |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **ETFs** | 9 (`TLT`, `XLV/XLP`) | 9 | 7 (`IEF`, `40% VOO`) | 7 | `SPY` | `40/30/30` |
| **`RED` Entry** | **2-Mo** persist | 1-Mo | **2-Mo** persist | 1-Mo | None | None |
| **`2000–2026` End (`26.75y`)** | **\$15.79M** (`11.86%`) | \$13.38M (`11.17%`) | \$12.79M (`10.93%`) | \$11.27M (`10.40%`) | \$6.67M (`8.17%`) | \$5.18M (`7.20%`) |
| **`2000–2026` MaxDD / Shp** | **-24.41%** / **0.72** | **-24.41%** / 0.68 | -25.65% / 0.67 | -25.19% / 0.64 | -55.19% / 0.41 | -55.60% / 0.36 |
| **`2006–2026` End (`20.9y`)** | **\$10.19M** (`12.85%`) | \$8.64M (`11.97%`) | \$8.60M (`11.95%`) | \$7.57M (`11.27%`) | \$6.66M (`10.58%`) | \$5.47M (`9.56%`) |
| **`2006–2026` MaxDD / Shp** | **-23.16%** / **0.79** | **-23.16%** / 0.74 | -25.65% / 0.73 | -25.19% / 0.69 | -55.19% / 0.53 | -55.60% / 0.48 |
| **`2006–2026` Turnover/yr** | `226.3%` | `234.0%` | **`149.0%`** | `162.5%` | `0.0%` | `2.8%` |
| **Manual** | [`Manual`](strategies/awm_9_red_persistence/STRATEGY_MANUAL.md) | [`Manual`](strategies/awm_9/STRATEGY_MANUAL.md) | [`Manual`](strategies/awc_7_red_persistence/STRATEGY_MANUAL.md) | [`Manual`](strategies/awc_7/STRATEGY_MANUAL.md) | — | — |

---

## Equity Curves & Year-by-Year Alpha Charts (`2000–2026`)

![Equity Curve and Drawdowns](charts/awm9_vs_awc7_equity_2000_2026.png)

![Year-by-Year Returns and Active Spread](charts/awm9_vs_awc7_vs_spy_yearly.png)

---

## Year-by-Year Backtest Results (`2000–2026`, `3 bps` RT)

*`2000` is a partial year starting `2000-03-15` (after 12M `QQQ` warmup). Complete CSV saved in [`data/yearly_backtest_results.csv`](data/yearly_backtest_results.csv).*

| Year | **AWM-9** | **AWC-7** | **100% `SPY`** | **MS (`Net 1.11%`)** | **AWM-9 vs `SPY`** | **AWC-7 vs `SPY`** |
| :---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `2000*` | -1.09% | +1.36% | -5.18% | -4.95% | **+4.09%** | **+6.54%** |
| `2001` | -1.33% | -0.85% | -11.76% | -12.98% | **+10.43%** | **+10.91%** |
| `2002` | +1.86% | -1.42% | -21.58% | -22.77% | **+23.44%** | **+20.16%** |
| `2003` | +31.67% | +27.88% | +28.18% | +27.34% | **+3.49%** | -0.30% |
| `2004` | +13.14% | +11.76% | +10.70% | +9.93% | **+2.44%** | **+1.06%** |
| `2005` | +5.85% | +4.88% | +4.83% | +4.45% | **+1.02%** | **+0.05%** |
| `2006` | +18.14% | +16.12% | +15.85% | +14.46% | **+2.29%** | **+0.27%** |
| `2007` | +10.05% | +9.12% | +5.15% | +4.54% | **+4.90%** | **+3.97%** |
| `2008` | -2.51% | -11.69% | -36.80% | -37.50% | **+34.29%** | **+25.11%** |
| `2009` | +19.21% | +22.00% | +26.35% | +26.01% | -7.14% | -4.35% |
| `2010` | +16.16% | +15.77% | +15.06% | +14.36% | **+1.10%** | **+0.71%** |
| `2011` | -3.02% | -3.65% | +1.90% | +0.53% | -4.92% | -5.55% |
| `2012` | +13.57% | +13.55% | +15.99% | +14.79% | -2.42% | -2.44% |
| `2013` | +33.88% | +33.19% | +32.31% | +31.20% | **+1.57%** | **+0.88%** |
| `2014` | +13.59% | +13.75% | +13.46% | +11.96% | **+0.13%** | **+0.29%** |
| `2015` | -1.83% | -2.28% | +1.23% | +0.09% | -3.06% | -3.51% |
| `2016` | +5.65% | +7.79% | +12.00% | +10.63% | -6.35% | -4.21% |
| `2017` | +21.98% | +23.10% | +21.71% | +20.80% | **+0.27%** | **+1.39%** |
| `2018` | -2.69% | -3.87% | -4.57% | -5.45% | **+1.88%** | **+0.70%** |
| `2019` | +21.14% | +21.61% | +31.22% | +29.87% | -10.08% | -9.61% |
| `2020` | +26.55% | +23.67% | +18.33% | +18.28% | **+8.22%** | **+5.34%** |
| `2021` | +20.62% | +24.06% | +28.73% | +26.36% | -8.11% | -4.67% |
| `2022` | -12.01% | -14.76% | -18.18% | -19.30% | **+6.17%** | **+3.42%** |
| `2023` | +22.67% | +23.29% | +26.18% | +25.48% | -3.51% | -2.89% |
| `2024` | +18.54% | +22.12% | +24.89% | +23.22% | -6.35% | -2.77% |
| `2025` | +16.29% | +16.13% | +17.72% | +16.54% | -1.43% | -1.59% |
| `2026` | +7.70% | +3.64% | +2.88% | +2.96% | **+4.82%** | **+0.76%** |

---

## Quickstart

```bash
pip install -r requirements.txt

# 1. Reproduce full 2000-2026 & 2006-2026 backtests, CSVs, and charts
python run_backtests.py

# 2. Generate live monthly target weights & share counts (run after 16:00 ET on month-end)
python strategies/awm_9_red_persistence/live_rebalance.py --refresh --capital 800000
python strategies/awm_9/live_rebalance.py --refresh --capital 800000
python strategies/awc_7_red_persistence/live_rebalance.py --refresh --capital 800000
python strategies/awc_7/live_rebalance.py --refresh --capital 800000
```

## Methodology & Proxy Transparency
* **Strictly Causal Execution:** All regime, momentum, and defensive trend signals are computed strictly from `Close[<= t]` and executed at **`Open[t+1]`** with explicit round-trip transaction costs (`3 bps` base and `9 bps` 3x stress).
* **Pre-ETF Total-Return Proxies (No Manufactured Data):** `VOO` $\leftarrow$ `SPY` (pre-Sep 2010), `QQQM` $\leftarrow$ `QQQ` (pre-Oct 2020), `VUG` $\leftarrow$ `VIGRX` (pre-Jan 2004), `VTV` $\leftarrow$ `VIVAX` (pre-Jan 2004), `IEF` $\leftarrow$ `VFITX` (pre-Jul 2002), `TLT` $\leftarrow$ `VUSTX` (pre-Jul 2002), `GLDM` $\leftarrow$ `GLD` $\leftarrow$ `GC=F` (pre-Jun 2018), `SGOV` $\leftarrow$ `^IRX` minus `0.09%` ER (pre-Jun 2020). `XLV`, `XLP`, `SPY`, and `QQQ` are 100% live from `1999-03-10`.
