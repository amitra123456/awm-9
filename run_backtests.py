"""
Master Reproducible Backtest Runner: AWM-9 vs. AWC-7 vs. 100% SPY & Morgan Stanley (Net 1.11%).

Runs strictly causal t-close -> t+1-open simulations over both:
  - 26.75-Year Full Cycle (2000-03-15 to present, incl. 2000-2002 Dot-Com Crash)
  - 20.9-Year Main Window (2006-01-03 to present)
Exports:
  - data/yearly_backtest_results.csv (calendar year returns & active spreads 2000-2026)
  - data/summary_metrics.json
  - charts/awm9_vs_awc7_equity_2000_2026.png
  - charts/awm9_vs_awc7_vs_spy_yearly.png
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
import numpy as np
import pandas as pd

REPO_ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(REPO_ROOT))

from shared.data_loader import DATA_DIR, load_market_data
from shared.simulator import calendar_year_returns, compute_metrics, simulate_static_benchmark
from strategies.awm_9.engine import backtest_awm9
from strategies.awm_9_red_persistence.engine import backtest_awm9_red_persistence
from strategies.awc_7.engine import backtest_awc7
from strategies.awc_7_red_persistence.engine import backtest_awc7_red_persistence

CHARTS_DIR = REPO_ROOT / "charts"
CHARTS_DIR.mkdir(parents=True, exist_ok=True)

INITIAL_CAPITAL = 800_000.0


def run_window(close_df, open_df, rf_daily, start_date: str):
    spy_ret = close_df["SPY"].pct_change().fillna(0.0)
    r_awm9 = backtest_awm9(close_df, open_df, start_date=start_date, initial_capital=INITIAL_CAPITAL, rt_cost_bps=3.0)
    r_awm9_9bps = backtest_awm9(close_df, open_df, start_date=start_date, initial_capital=INITIAL_CAPITAL, rt_cost_bps=9.0)
    r_rp = backtest_awm9_red_persistence(close_df, open_df, start_date=start_date, initial_capital=INITIAL_CAPITAL, rt_cost_bps=3.0)
    r_rp_9bps = backtest_awm9_red_persistence(close_df, open_df, start_date=start_date, initial_capital=INITIAL_CAPITAL, rt_cost_bps=9.0)
    r_awc7 = backtest_awc7(close_df, open_df, start_date=start_date, initial_capital=INITIAL_CAPITAL, rt_cost_bps=3.0)
    r_awc7_9bps = backtest_awc7(close_df, open_df, start_date=start_date, initial_capital=INITIAL_CAPITAL, rt_cost_bps=9.0)
    r_a7rp = backtest_awc7_red_persistence(close_df, open_df, start_date=start_date, initial_capital=INITIAL_CAPITAL, rt_cost_bps=3.0)
    r_a7rp_9bps = backtest_awc7_red_persistence(close_df, open_df, start_date=start_date, initial_capital=INITIAL_CAPITAL, rt_cost_bps=9.0)
    r_spy = simulate_static_benchmark(close_df, open_df, {"SPY": 1.0}, "100% SPY B&H", start_date, INITIAL_CAPITAL, rebalance_freq=None, rt_cost_bps=3.0)
    r_ms = simulate_static_benchmark(close_df, open_df, {"VOO": 0.40, "VUG": 0.30, "VTV": 0.30}, "Morgan Stanley 30/30/40 (Net 1.11%)", start_date, INITIAL_CAPITAL, rebalance_freq="Q", annual_advisory_fee=0.0111, rt_cost_bps=3.0)

    summary = {}
    for key, r in [
        ("AWM-9-Red-Persistence (3bps)", r_rp),
        ("AWM-9-Red-Persistence (9bps)", r_rp_9bps),
        ("AWM-9 (3bps)", r_awm9),
        ("AWM-9 (9bps)", r_awm9_9bps),
        ("AWC-7-Red-Persistence (3bps)", r_a7rp),
        ("AWC-7-Red-Persistence (9bps)", r_a7rp_9bps),
        ("AWC-7 (3bps)", r_awc7),
        ("AWC-7 (9bps)", r_awc7_9bps),
        ("100% SPY B&H", r_spy),
        ("Morgan Stanley (Net 1.11%)", r_ms),
    ]:
        m = compute_metrics(r["equity"], spy_ret, rf_daily, r.get("annual_turnover", 0.0))
        m["num_rebalances"] = r.get("num_rebalances", 0)
        summary[key] = m
    return summary, {"AWM-9-RP": r_rp, "AWM-9": r_awm9, "AWC-7-RP": r_a7rp, "AWC-7": r_awc7, "SPY": r_spy, "MS": r_ms}


def plot_equity(runs: dict, summary: dict):
    plt.style.use("dark_background")
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(13.5, 8.2), gridspec_kw={"height_ratios": [2.2, 1]}, sharex=True)
    fig.patch.set_facecolor("#0d1117")
    for ax in (ax1, ax2):
        ax.set_facecolor("#0d1117")
        ax.grid(True, color="#21262d", linestyle="--", linewidth=0.6, alpha=0.8)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)

    styles = [
        ("AWM-9-RP", "AWM-9-Red-Persistence (3bps)", "#39d353", 2.4, "-"),
        ("AWM-9", "AWM-9 (3bps)", "#00e5a0", 1.8, "--"),
        ("AWC-7-RP", "AWC-7-Red-Persistence (3bps)", "#ff9f43", 2.2, "-"),
        ("AWC-7", "AWC-7 (3bps)", "#f0b90b", 1.6, "-."),
        ("SPY", "100% SPY B&H", "#58a6ff", 1.7, ":"),
        ("MS", "Morgan Stanley (Net 1.11%)", "#f85149", 1.3, ":"),
    ]
    for k, sk, col, lw, ls in styles:
        eq = runs[k]["equity"]
        dd = (eq / eq.cummax() - 1.0) * 100.0
        m = summary[sk]
        lbl = f"{sk}  (${m['end_value_usd']/1e6:.2f}M | {m['cagr_pct']:.2f}% CAGR | {m['max_dd_pct']:.1f}% MaxDD)"
        ax1.plot(eq.index, eq.values / 1e6, color=col, linewidth=lw, linestyle=ls, label=lbl)
        ax2.plot(dd.index, dd.values, color=col, linewidth=lw * 0.85, linestyle=ls)

    ax1.set_yscale("log")
    ax1.yaxis.set_major_formatter(mtick.FuncFormatter(lambda x, _: f"${x:.1f}M" if x >= 1 else f"${x*1000:.0f}K"))
    ax1.set_ylabel("Portfolio Value ($M, Log Scale)", fontsize=11, fontweight="bold")
    ax1.set_title("$800K IRA Growth & Drawdowns: AWM-9 vs. AWC-7 vs. 100% SPY & Morgan Stanley (2000–2026)", fontsize=13, fontweight="bold", pad=12)
    ax1.legend(loc="upper left", fontsize=8.8, frameon=True, facecolor="#161b22", edgecolor="#30363d")

    ax2.set_ylabel("Drawdown (%)", fontsize=11, fontweight="bold")
    ax2.set_ylim(-62, 3)
    ax2.axhline(-25, color="#00e5a0", linestyle=":", linewidth=1.0, alpha=0.6)
    ax2.yaxis.set_major_formatter(mtick.PercentFormatter(decimals=0))

    plt.tight_layout()
    plt.savefig(CHARTS_DIR / "awm9_vs_awc7_equity_2000_2026.png", dpi=160, facecolor="#0d1117")
    plt.close(fig)


def plot_yearly(yr_df: pd.DataFrame):
    plt.style.use("dark_background")
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(16, 9.2), gridspec_kw={"height_ratios": [1.3, 1]}, sharex=True)
    fig.patch.set_facecolor("#0d1117")
    for ax in (ax1, ax2):
        ax.set_facecolor("#0d1117")
        ax.grid(True, axis="y", color="#21262d", linestyle="--", linewidth=0.6, alpha=0.8)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.axhline(0, color="#8b949e", linewidth=0.9)

    x = np.arange(len(yr_df))
    w = 0.21
    labels = [f"{yr}*" if yr == 2000 else str(yr) for yr in yr_df.index]

    ax1.bar(x - 1.5 * w, yr_df["AWM9_RP_%"].values, width=w, color="#39d353", label="AWM-9-RP (3 bps)", zorder=3)
    ax1.bar(x - 0.5 * w, yr_df["AWC7_RP_%"].values, width=w, color="#ff9f43", label="AWC-7-RP (3 bps)", zorder=3)
    ax1.bar(x + 0.5 * w, yr_df["AWC7_%"].values, width=w, color="#f0b90b", alpha=0.8, label="AWC-7 (3 bps)", zorder=3)
    ax1.bar(x + 1.5 * w, yr_df["SPY_%"].values, width=w, color="#58a6ff", alpha=0.85, label="100% SPY B&H", zorder=3)
    ax1.set_ylabel("Calendar Year Return (%)", fontsize=11, fontweight="bold")
    ax1.yaxis.set_major_formatter(mtick.PercentFormatter(decimals=0))
    ax1.set_ylim(-44, 44)
    ax1.set_title("Year-by-Year Annual Returns & Active Spread vs. 100% SPY (2000–2026)", fontsize=13.5, fontweight="bold", pad=12)
    ax1.legend(loc="upper left", fontsize=9.2, frameon=True, facecolor="#161b22", edgecolor="#30363d")

    w2 = 0.27
    ax2.bar(x - w2, yr_df["AWM9_RP_vs_SPY_%"].values, width=w2, color="#39d353", label="AWM-9-RP vs SPY", zorder=3)
    ax2.bar(x, yr_df["AWC7_RP_vs_SPY_%"].values, width=w2, color="#ff9f43", label="AWC-7-RP vs SPY", zorder=3)
    ax2.bar(x + w2, yr_df["AWC7_vs_SPY_%"].values, width=w2, color="#f0b90b", alpha=0.8, label="AWC-7 vs SPY", zorder=3)
    ax2.set_ylabel("Active Spread vs. SPY (%)", fontsize=10.5, fontweight="bold")
    ax2.yaxis.set_major_formatter(mtick.PercentFormatter(decimals=0))
    ax2.set_ylim(-14, 38)
    ax2.set_xticks(x)
    ax2.set_xticklabels(labels, rotation=45, ha="right", fontsize=9)
    ax2.legend(loc="upper right", fontsize=9.0, frameon=True, facecolor="#161b22", edgecolor="#30363d")

    plt.tight_layout()
    plt.savefig(CHARTS_DIR / "awm9_vs_awc7_vs_spy_yearly.png", dpi=160, facecolor="#0d1117")
    plt.close(fig)


def main():
    close_df, open_df, rf_daily = load_market_data(force_refresh=True)
    end_dt = str(close_df.index[-1].date())

    sum_2000, runs_2000 = run_window(close_df, open_df, rf_daily, "2000-03-15")
    sum_2006, _ = run_window(close_df, open_df, rf_daily, "2006-01-03")

    yr_rp = calendar_year_returns(runs_2000["AWM-9-RP"]["equity"])
    yr_awm9 = calendar_year_returns(runs_2000["AWM-9"]["equity"])
    yr_a7rp = calendar_year_returns(runs_2000["AWC-7-RP"]["equity"])
    yr_awc7 = calendar_year_returns(runs_2000["AWC-7"]["equity"])
    yr_spy = calendar_year_returns(runs_2000["SPY"]["equity"])
    yr_ms = calendar_year_returns(runs_2000["MS"]["equity"])

    yr_df = pd.DataFrame({
        "AWM9_RP_%": yr_rp,
        "AWM9_%": yr_awm9,
        "AWC7_RP_%": yr_a7rp,
        "AWC7_%": yr_awc7,
        "SPY_%": yr_spy,
        "MS_Net_%": yr_ms,
        "AWM9_RP_vs_SPY_%": (yr_rp - yr_spy).round(2),
        "AWM9_vs_SPY_%": (yr_awm9 - yr_spy).round(2),
        "AWC7_RP_vs_SPY_%": (yr_a7rp - yr_spy).round(2),
        "AWC7_vs_SPY_%": (yr_awc7 - yr_spy).round(2),
    })
    yr_df.index.name = "Year"
    yr_df.to_csv(DATA_DIR / "yearly_backtest_results.csv")

    with open(DATA_DIR / "summary_metrics.json", "w", encoding="utf-8") as f:
        json.dump({"as_of": end_dt, "window_2000_2026": sum_2000, "window_2006_2026": sum_2006}, f, indent=2)

    plot_equity(runs_2000, sum_2000)
    plot_yearly(yr_df)

    print(f"=== FULL 2000-2026 SUMMARY (2000-03-15 to {end_dt}, $800K Start) ===")
    for k, m in sum_2000.items():
        print(f"  {k:28s} | End=${m['end_value_usd']:>10,.0f} | CAGR={m['cagr_pct']:5.2f}% | MaxDD={m['max_dd_pct']:6.2f}% | Shp={m['sharpe']:.2f} | Beta={m['beta']:.2f} | Alpha={m['alpha_ann_pct']:+5.2f}% (t={m['alpha_t']:+5.2f}) | TO={m['annual_turnover_pct']:5.1f}%")

    print(f"\n=== 20-YEAR SUMMARY (2006-01-03 to {end_dt}, $800K Start) ===")
    for k, m in sum_2006.items():
        print(f"  {k:28s} | End=${m['end_value_usd']:>10,.0f} | CAGR={m['cagr_pct']:5.2f}% | MaxDD={m['max_dd_pct']:6.2f}% | Shp={m['sharpe']:.2f} | Beta={m['beta']:.2f} | Alpha={m['alpha_ann_pct']:+5.2f}% (t={m['alpha_t']:+5.2f}) | TO={m['annual_turnover_pct']:5.1f}%")

    print("\n=== YEAR-BY-YEAR RETURNS (2000-2026) ===")
    print(yr_df.to_string())


if __name__ == "__main__":
    main()
