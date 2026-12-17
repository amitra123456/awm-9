"""
Export lightweight dashboard_state.json for the Trading-UI /ira web dashboard.

Generates:
  - awm_9/data/dashboard_state.json (live allocations, monthly 2000-2026 equity/drawdown curves,
    27-year calendar returns, summary metrics, and plain-English descriptions for all 4 strategies).
"""

from __future__ import annotations

import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

REPO_ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(REPO_ROOT))

from shared.data_loader import AWC7_ASSETS, AWM9_ASSETS, DATA_DIR, EXPENSE_RATIOS, load_market_data
from shared.simulator import calendar_year_returns, compute_indicators, compute_metrics, simulate_static_benchmark
from strategies.awm_9.engine import awm9_target_weights, backtest_awm9
from strategies.awm_9_red_persistence.engine import (
    _weights_for_effective_regime,
    backtest_awm9_red_persistence,
    step_persistence_regime,
)
from strategies.awc_7.engine import awc7_target_weights, backtest_awc7
from strategies.awc_7_red_persistence.engine import (
    _awc7_weights_for_effective_regime,
    backtest_awc7_red_persistence,
    step_awc7_persistence_regime,
)

ETF_META = {
    "VOO": {"name": "US S&P 500 Stocks", "role": "Core Stocks", "color": "#3b82f6"},
    "QQQM": {"name": "Nasdaq-100 Tech & Growth", "role": "Growth Stocks", "color": "#8b5cf6"},
    "VUG": {"name": "US Large-Cap Growth", "role": "Growth Stocks", "color": "#a855f7"},
    "VTV": {"name": "US Large-Cap Value", "role": "Value Stocks", "color": "#06b6d4"},
    "XLV": {"name": "US Healthcare (Defensive)", "role": "Defensive Stocks", "color": "#14b8a6"},
    "XLP": {"name": "Consumer Staples (Defensive)", "role": "Defensive Stocks", "color": "#10b981"},
    "SGOV": {"name": "0–3 Month US Treasury Bills", "role": "Safe Cash / T-Bills", "color": "#22c55e"},
    "GLDM": {"name": "Physical Gold", "role": "Inflation Shield", "color": "#eab308"},
    "TLT": {"name": "20+ Year US Treasuries", "role": "Crash-Protection Bonds", "color": "#f97316"},
    "IEF": {"name": "7–10 Year US Treasuries", "role": "Medium-Term Bonds", "color": "#fb923c"},
}

REGIME_COPY = {
    "GREEN": {
        "label": "Healthy Uptrend",
        "headline": "Full Growth Mode — Stay 100% Invested in Stocks",
        "detail": "The S&P 500 is trading above its 200-day average with calm volatility. Your portfolio is positioned for long-term growth.",
    },
    "YELLOW": {
        "label": "Cautious / Choppy",
        "headline": "Caution Mode — 60% Stocks / 40% Safe Haven",
        "detail": "The S&P 500 has dipped below its 200-day average or volatility is elevated. We hold 40% in safe defensive assets to cushion dips while keeping 60% in stocks.",
    },
    "RED": {
        "label": "Confirmed Downtrend",
        "headline": "Protection Mode — 35% Defensive Stocks / 65% Safe Haven",
        "detail": "A sustained market downtrend is underway. 65% is parked in T-Bills and whichever safe-haven asset is rising, while 35% stays in steady stocks to catch recoveries.",
    },
}


def build_monthly_series(eq_strat: pd.Series, eq_spy: pd.Series, eq_ms: pd.Series) -> list[dict]:
    """Resample daily equity curves to month-end normalized to 1.0 start (for instant UI scaling)."""
    m_st = eq_strat.resample("ME").last()
    m_sp = eq_spy.resample("ME").last().reindex(m_st.index).ffill()
    m_ms = eq_ms.resample("ME").last().reindex(m_st.index).ffill()

    dd_st = (m_st / m_st.cummax() - 1.0) * 100.0
    dd_sp = (m_sp / m_sp.cummax() - 1.0) * 100.0

    # Include start point
    rows = [{
        "date": eq_strat.index[0].strftime("%Y-%m"),
        "strategy_mult": 1.0,
        "spy_mult": 1.0,
        "ms_mult": 1.0,
        "strategy_dd": 0.0,
        "spy_dd": 0.0,
    }]
    for dt in m_st.index:
        rows.append({
            "date": dt.strftime("%Y-%m"),
            "strategy_mult": round(float(m_st.loc[dt] / eq_strat.iloc[0]), 4),
            "spy_mult": round(float(m_sp.loc[dt] / eq_spy.iloc[0]), 4),
            "ms_mult": round(float(m_ms.loc[dt] / eq_ms.iloc[0]), 4),
            "strategy_dd": round(float(dd_st.loc[dt]), 2),
            "spy_dd": round(float(dd_sp.loc[dt]), 2),
        })
    return rows


def main():
    close_df, open_df, rf_daily = load_market_data(force_refresh=False)
    ind = compute_indicators(close_df)
    spy_ret = close_df["SPY"].pct_change().fillna(0.0)
    latest_dt = close_df.index[-1]

    init_cap = 800_000.0

    # Benchmarks (2000-2026 & 2006-2026)
    spy_2000 = simulate_static_benchmark(close_df, open_df, {"SPY": 1.0}, "SPY", "2000-03-15", init_cap, None, 0.0, 3.0)
    ms_2000 = simulate_static_benchmark(close_df, open_df, {"VOO": 0.40, "VUG": 0.30, "VTV": 0.30}, "MS", "2000-03-15", init_cap, "Q", 0.0111, 3.0)
    spy_2006 = simulate_static_benchmark(close_df, open_df, {"SPY": 1.0}, "SPY", "2006-01-03", init_cap, None, 0.0, 3.0)
    ms_2006 = simulate_static_benchmark(close_df, open_df, {"VOO": 0.40, "VUG": 0.30, "VTV": 0.30}, "MS", "2006-01-03", init_cap, "Q", 0.0111, 3.0)

    specs = [
        {
            "id": "awc-7-rp",
            "name": "AWC-7-RP",
            "full_name": "All-Weather Core 7 (2-Mo Confirm)",
            "badge": "Best for Beginners",
            "tagline": "Simplest 7-ETF portfolio with a steady 40% S&P 500 anchor and the lowest trading activity.",
            "assets": AWC7_ASSETS,
            "red_rule": "2 consecutive months in downturn",
            "green_split": "40% VOO + 35% #1 + 25% #2",
            "red_floor": "20% VOO + 15% VTV",
            "defensive_bond": "IEF (7–10Y Treasuries)",
            "mc_2006": {"p5_m": 3.22, "p50_m": 7.67, "p90_m": 14.80, "med_dd": -25.28, "beat_spy_pct": 75.1},
        },
        {
            "id": "awm-9-rp",
            "name": "AWM-9-RP",
            "full_name": "All-Weather Momentum 9 (2-Mo Confirm)",
            "badge": "Highest Growth",
            "tagline": "Stronger tech/growth tilt (up to 60% QQQM) in bull markets with 2-month whipsaw protection.",
            "assets": AWM9_ASSETS,
            "red_rule": "2 consecutive months in downturn",
            "green_split": "20% VOO + 60% #1 + 20% #2",
            "red_floor": "15% VOO + 10% XLV + 10% XLP",
            "defensive_bond": "TLT (20+Y Treasuries)",
            "mc_2006": {"p5_m": 3.91, "p50_m": 9.02, "p90_m": 17.05, "med_dd": -23.79, "beat_spy_pct": 83.6},
        },
        {
            "id": "awm-9",
            "name": "AWM-9",
            "full_name": "All-Weather Momentum 9 (Standard)",
            "badge": "Fast Crash Exit",
            "tagline": "Same 9-ETF growth engine as AWM-9-RP, stepping into full defense after just 1 bad month-end.",
            "assets": AWM9_ASSETS,
            "red_rule": "1 month-end in downturn",
            "green_split": "20% VOO + 60% #1 + 20% #2",
            "red_floor": "15% VOO + 10% XLV + 10% XLP",
            "defensive_bond": "TLT (20+Y Treasuries)",
            "mc_2006": {"p5_m": 3.33, "p50_m": 7.68, "p90_m": 14.65, "med_dd": -24.38, "beat_spy_pct": 72.0},
        },
        {
            "id": "awc-7",
            "name": "AWC-7",
            "full_name": "All-Weather Core 7 (Standard)",
            "badge": "Classic Core",
            "tagline": "Original 7-ETF balanced core with immediate 1-month downturn protection.",
            "assets": AWC7_ASSETS,
            "red_rule": "1 month-end in downturn",
            "green_split": "40% VOO + 35% #1 + 25% #2",
            "red_floor": "20% VOO + 15% VTV",
            "defensive_bond": "IEF (7–10Y Treasuries)",
            "mc_2006": {"p5_m": 2.84, "p50_m": 6.78, "p90_m": 13.19, "med_dd": -25.70, "beat_spy_pct": 65.0},
        },
    ]

    strategies_out = []
    for sp in specs:
        sid = sp["id"]
        if sid == "awm-9-rp":
            r00 = backtest_awm9_red_persistence(close_df, open_df, "2000-03-15", init_cap, rt_cost_bps=3.0)
            r06 = backtest_awm9_red_persistence(close_df, open_df, "2006-01-03", init_cap, rt_cost_bps=3.0)
            eff, raw, streak = step_persistence_regime(latest_dt, close_df, ind, str(r06["regime"].iloc[-2]), int(r06["red_streak"].iloc[-2]))
            w, diag = _weights_for_effective_regime(latest_dt, close_df, ind, eff)
            regime = eff
        elif sid == "awm-9":
            r00 = backtest_awm9(close_df, open_df, "2000-03-15", init_cap, rt_cost_bps=3.0)
            r06 = backtest_awm9(close_df, open_df, "2006-01-03", init_cap, rt_cost_bps=3.0)
            w, regime, diag = awm9_target_weights(latest_dt, close_df, ind, str(r06["regime"].iloc[-2]))
            raw, streak = regime, 1 if regime == "RED" else 0
        elif sid == "awc-7-rp":
            r00 = backtest_awc7_red_persistence(close_df, open_df, "2000-03-15", init_cap, rt_cost_bps=3.0)
            r06 = backtest_awc7_red_persistence(close_df, open_df, "2006-01-03", init_cap, rt_cost_bps=3.0)
            eff, raw, streak = step_awc7_persistence_regime(latest_dt, close_df, ind, str(r06["regime"].iloc[-2]), int(r06["red_streak"].iloc[-2]))
            w, diag = _awc7_weights_for_effective_regime(latest_dt, close_df, ind, eff)
            regime = eff
        else:
            r00 = backtest_awc7(close_df, open_df, "2000-03-15", init_cap, rt_cost_bps=3.0)
            r06 = backtest_awc7(close_df, open_df, "2006-01-03", init_cap, rt_cost_bps=3.0)
            w, regime, diag = awc7_target_weights(latest_dt, close_df, ind, str(r06["regime"].iloc[-2]))
            raw, streak = regime, 1 if regime == "RED" else 0

        m00 = compute_metrics(r00["equity"], spy_ret, rf_daily, r00["annual_turnover"])
        m06 = compute_metrics(r06["equity"], spy_ret, rf_daily, r06["annual_turnover"])
        m00["trades_per_year"] = round(r00["num_rebalances"] / 26.75, 1)
        m06["trades_per_year"] = round(r06["num_rebalances"] / 20.95, 1)

        yr_st = calendar_year_returns(r00["equity"])
        yr_sp = calendar_year_returns(spy_2000["equity"])
        yearly = [
            {
                "year": f"{int(y)}*" if int(y) == 2000 else str(int(y)),
                "strategy": float(yr_st.loc[y]),
                "spy": float(yr_sp.loc[y]),
                "alpha": round(float(yr_st.loc[y] - yr_sp.loc[y]), 2),
            }
            for y in yr_st.index
        ]

        allocs = []
        w_er = 0.0
        for a in sp["assets"]:
            wt = float(w[a])
            px = float(close_df.loc[latest_dt, a])
            er = EXPENSE_RATIOS[a]
            w_er += wt * er
            meta = ETF_META[a]
            allocs.append({
                "ticker": a,
                "name": meta["name"],
                "role": meta["role"],
                "color": meta["color"],
                "weight_pct": round(wt * 100.0, 2),
                "price": round(px, 2),
                "er_pct": round(er * 100.0, 3),
            })

        strategies_out.append({
            **sp,
            "etf_count": len(sp["assets"]),
            "live": {
                "regime": regime,
                "raw_regime": raw,
                "red_streak": streak,
                "copy": REGIME_COPY[regime],
                "weighted_er_pct": round(w_er * 100.0, 3),
                "ranked_factors": diag["ranked_factors"],
                "defensive_passing": diag["defensive_passing"],
                "allocations": allocs,
            },
            "metrics_2000": m00,
            "metrics_2006": m06,
            "yearly_returns": yearly,
            "curve_2000": build_monthly_series(r00["equity"], spy_2000["equity"], ms_2000["equity"]),
            "curve_2006": build_monthly_series(r06["equity"], spy_2006["equity"], ms_2006["equity"]),
        })

    payload = {
        "schema_version": "1.0.0",
        "generated_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "as_of_date": str(latest_dt.date()),
        "market": {
            "spy_price": round(float(ind["spy"].loc[latest_dt]), 2),
            "spy_sma200": round(float(ind["sma200"].loc[latest_dt]), 2),
            "spy_vs_sma200_pct": round(float((ind["spy"].loc[latest_dt] / ind["sma200"].loc[latest_dt] - 1.0) * 100.0), 2),
            "spy_10m_ret_pct": round(float(ind["ret_10m"]["SPY"].loc[latest_dt] * 100.0), 2),
            "spy_vol20_pct": round(float(ind["vol20"].loc[latest_dt] * 100.0), 2),
        },
        "benchmarks": {
            "spy_2000": compute_metrics(spy_2000["equity"], spy_ret, rf_daily),
            "spy_2006": compute_metrics(spy_2006["equity"], spy_ret, rf_daily),
            "ms_2000": compute_metrics(ms_2000["equity"], spy_ret, rf_daily),
            "ms_2006": compute_metrics(ms_2006["equity"], spy_ret, rf_daily),
        },
        "strategies": strategies_out,
    }

    out_path = DATA_DIR / "dashboard_state.json"
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(payload, f, separators=(",", ":"))
    size_kb = out_path.stat().st_size / 1024.0
    print(f"Exported {out_path} ({size_kb:.1f} KB, as of {payload['as_of_date']}, {len(strategies_out)} strategies)")


if __name__ == "__main__":
    main()
