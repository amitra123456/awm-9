"""
AWM-9 (All-Weather Momentum 9) Strategy Engine.

9-ETF Universe: VOO, QQQM, VUG, VTV, XLV, XLP, SGOV, GLDM, TLT
- Strict End-of-Month (EOM) rebalance with +/-5% drift deadband
- GREEN (100% Eq): 20% VOO + 60% #1 + 20% #2 of {QQQM, VUG, VTV}
  with strictly causal QQQM > QQQM_SMA200 guard (QQQM ineligible for #1 if <= SMA200)
- YELLOW (60/40): 30% VOO + 30% #1 (guarded) + 40% All-Weather Defensives (SGOV/GLDM/TLT)
- RED (35/65): 15% VOO + 10% XLV + 10% XLP + 65% All-Weather Defensives (SGOV/GLDM/TLT)
"""

from __future__ import annotations

from typing import Dict, Tuple

import pandas as pd

from shared.data_loader import AWM9_ASSETS
from shared.simulator import run_causal_simulation


def awm9_target_weights(
    dt: pd.Timestamp,
    close_df: pd.DataFrame,
    ind: Dict,
    prev_regime: str,
) -> Tuple[Dict[str, float], str, Dict]:
    spy_px = float(ind["spy"].loc[dt])
    sma200_val = float(ind["sma200"].loc[dt])
    trend_ratio = spy_px / sma200_val if sma200_val > 0 else 1.0
    spy_mom_10m = float(ind["ret_10m"]["SPY"].loc[dt])
    vol20 = float(ind["vol20"].loc[dt])

    # 1. Regime State Machine with Hysteresis
    if prev_regime == "RED":
        if trend_ratio > 1.01 or (trend_ratio > 0.99 and spy_mom_10m > 0.02):
            regime = "YELLOW" if vol20 > 0.28 else "GREEN"
        else:
            regime = "RED"
    else:
        if trend_ratio < 0.98 and spy_mom_10m < 0.0:
            regime = "RED"
        elif trend_ratio < 1.0 or vol20 > 0.28:
            regime = "YELLOW"
        else:
            regime = "GREEN"

    eq_budget = 1.00 if regime == "GREEN" else (0.60 if regime == "YELLOW" else 0.35)
    def_budget = 1.0 - eq_budget

    # 2. Risk-Adjusted 6M/12M Factor Ranking + QQQM > SMA200 Own-Trend Guard
    factors = ["QQQM", "VUG", "VTV"]
    scores = {}
    for f in factors:
        r6 = float(ind["ret_6m"][f].loc[dt])
        r12 = float(ind["ret_12m"][f].loc[dt])
        v6 = max(float(ind["vol_6m"][f].loc[dt]), 0.08)
        scores[f] = (0.5 * r6 + 0.5 * r12) / v6

    ranked = sorted(factors, key=lambda x: scores[x], reverse=True)
    qqqm_px = float(close_df["QQQM"].loc[dt])
    qqqm_sma = float(ind["sma200_all"]["QQQM"].loc[dt])
    guard_triggered = False
    if ranked[0] == "QQQM" and qqqm_px <= qqqm_sma:
        ranked[0], ranked[1] = ranked[1], ranked[0]
        guard_triggered = True

    # 3. Equity Sleeve Allocation
    w = {a: 0.0 for a in AWM9_ASSETS}
    if regime == "GREEN":
        w["VOO"] = 0.20
        w[ranked[0]] = 0.60
        w[ranked[1]] = 0.20
    elif regime == "YELLOW":
        w["VOO"] = 0.30
        w[ranked[0]] = 0.30
    else:  # RED defensive equity floor
        w["VOO"] = 0.15
        w["XLV"] = 0.10
        w["XLP"] = 0.10

    # 4. All-Weather Defensive Sleeve (SGOV + trend-filtered GLDM / TLT)
    def_passing = []
    if def_budget > 0:
        sgov_r6 = float(ind["ret_6m"]["SGOV"].loc[dt])
        for d_asset in ["GLDM", "TLT"]:
            if float(close_df[d_asset].loc[dt]) > float(ind["sma200_all"][d_asset].loc[dt]) and float(ind["ret_6m"][d_asset].loc[dt]) > sgov_r6:
                def_passing.append(d_asset)
        if len(def_passing) == 2:
            w["SGOV"] += def_budget / 3.0
            w["GLDM"] += def_budget / 3.0
            w["TLT"] += def_budget / 3.0
        elif len(def_passing) == 1:
            w["SGOV"] += def_budget * 0.50
            w[def_passing[0]] += def_budget * 0.50
        else:
            w["SGOV"] += def_budget

    diag = {
        "spy_px": spy_px,
        "sma200": sma200_val,
        "trend_ratio": trend_ratio,
        "spy_mom_10m": spy_mom_10m,
        "vol20": vol20,
        "qqqm_px": qqqm_px,
        "qqqm_sma200": qqqm_sma,
        "qqqm_guard_triggered": guard_triggered,
        "factor_scores": scores,
        "ranked_factors": ranked,
        "defensive_passing": def_passing,
    }
    return w, regime, diag


def backtest_awm9(close_df: pd.DataFrame, open_df: pd.DataFrame, start_date: str = "2000-03-15", initial_capital: float = 800_000.0, rt_cost_bps: float = 3.0) -> Dict:
    return run_causal_simulation(
        close_df, open_df, AWM9_ASSETS, awm9_target_weights,
        name="AWM-9", start_date=start_date, initial_capital=initial_capital,
        deadband=0.05, rt_cost_bps=rt_cost_bps,
    )
