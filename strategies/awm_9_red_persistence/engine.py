"""
AWM-9-Red-Persistence (All-Weather Momentum 9 + 2-Month RED Persistence) Engine.

Identical to AWM-9 EXCEPT for one anti-whipsaw rule on entering RED:
- On the 1st consecutive month-end where raw RED triggers (SPY < 0.98*SMA200 & 10M < 0%),
  the strategy steps down to YELLOW (60% Equities / 40% Defensives) instead of RED.
- Only on the 2nd consecutive month-end in raw RED does it drop to RED (35% / 65%).
- If the 2nd month-end recovers to YELLOW or GREEN, the RED streak resets to 0.
- Exiting RED uses the exact same hysteresis rule (SPY > 1.01*SMA200, or > 0.99 & 10M > +2%).
"""

from __future__ import annotations

from typing import Dict, List, Optional, Tuple

import numpy as np
import pandas as pd

from shared.data_loader import AWM9_ASSETS
from shared.simulator import compute_indicators
from strategies.awm_9.engine import awm9_target_weights


def _weights_for_effective_regime(
    dt: pd.Timestamp,
    close_df: pd.DataFrame,
    ind: Dict,
    eff_regime: str,
) -> Tuple[Dict[str, float], Dict]:
    """Compute exact AWM-9 weights for a given effective regime (GREEN / YELLOW / RED)."""
    eq_budget = 1.00 if eff_regime == "GREEN" else (0.60 if eff_regime == "YELLOW" else 0.35)
    def_budget = 1.0 - eq_budget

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

    w = {a: 0.0 for a in AWM9_ASSETS}
    if eff_regime == "GREEN":
        w["VOO"] = 0.20
        w[ranked[0]] = 0.60
        w[ranked[1]] = 0.20
    elif eff_regime == "YELLOW":
        w["VOO"] = 0.30
        w[ranked[0]] = 0.30
    else:
        w["VOO"] = 0.15
        w["XLV"] = 0.10
        w["XLP"] = 0.10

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

    spy_px = float(ind["spy"].loc[dt])
    sma200_val = float(ind["sma200"].loc[dt])
    diag = {
        "spy_px": spy_px,
        "sma200": sma200_val,
        "trend_ratio": spy_px / sma200_val if sma200_val > 0 else 1.0,
        "spy_mom_10m": float(ind["ret_10m"]["SPY"].loc[dt]),
        "vol20": float(ind["vol20"].loc[dt]),
        "qqqm_px": qqqm_px,
        "qqqm_sma200": qqqm_sma,
        "qqqm_guard_triggered": guard_triggered,
        "factor_scores": scores,
        "ranked_factors": ranked,
        "defensive_passing": def_passing,
    }
    return w, diag


def step_persistence_regime(
    dt: pd.Timestamp,
    close_df: pd.DataFrame,
    ind: Dict,
    prev_eff_regime: str,
    red_streak: int,
) -> Tuple[str, str, int]:
    """
    Evaluate raw AWM-9 regime on day `dt`, then apply 2-Month RED Persistence.
    Returns: (effective_regime, raw_regime, new_red_streak)
    """
    _, raw_regime, _ = awm9_target_weights(dt, close_df, ind, prev_eff_regime)
    if raw_regime == "RED":
        new_streak = red_streak + 1
        eff_regime = "RED" if new_streak >= 2 else "YELLOW"
    else:
        new_streak = 0
        eff_regime = raw_regime
    return eff_regime, raw_regime, new_streak


def backtest_awm9_red_persistence(
    close_df: pd.DataFrame,
    open_df: pd.DataFrame,
    start_date: str = "2000-03-15",
    initial_capital: float = 800_000.0,
    deadband: float = 0.05,
    rt_cost_bps: float = 3.0,
) -> Dict:
    """Strictly causal Strict-EOM simulation with 2-Month RED Persistence (t -> t+1 Open)."""
    ind = compute_indicators(close_df)
    assets = AWM9_ASSETS
    sim_idx = close_df.index[close_df.index >= pd.Timestamp(start_date)]
    n = len(sim_idx)

    months = sim_idx.to_period("M")
    is_eom = pd.Series(False, index=sim_idx)
    for i in range(n - 1):
        if months[i] != months[i + 1]:
            is_eom.iloc[i] = True

    prior_dt = close_df.index[close_df.index.get_loc(sim_idx[0]) - 1]
    eff_reg, raw_reg, red_streak = step_persistence_regime(prior_dt, close_df, ind, "GREEN", 0)
    init_w, _ = _weights_for_effective_regime(prior_dt, close_df, ind, eff_reg)

    entry_cost = initial_capital * (0.5 * rt_cost_bps / 10_000.0)
    holdings = np.array([(initial_capital - entry_cost) * init_w[a] for a in assets], dtype=np.float64)
    c_mat = close_df.loc[sim_idx, assets].values
    o_mat = open_df.loc[sim_idx, assets].values
    holdings = holdings * (c_mat[0] / o_mat[0])

    eq = np.zeros(n, dtype=np.float64)
    eq[0] = holdings.sum()
    w_hist = np.zeros((n, len(assets)), dtype=np.float64)
    w_hist[0] = holdings / eq[0]
    reg_hist: List[str] = [eff_reg]
    streak_hist: List[int] = [red_streak]

    tot_to = 0.0
    tot_cost = entry_cost
    n_rebal = 0
    pend: Optional[np.ndarray] = None

    for i in range(n):
        dt = sim_idx[i]
        if i > 0:
            holdings = holdings * (o_mat[i] / c_mat[i - 1])
            vp = holdings.sum()
            if pend is not None:
                ht = vp * pend
                ow = 0.5 * np.abs(ht - holdings).sum()
                tot_to += ow / vp
                cost = ow * (rt_cost_bps / 10_000.0)
                holdings = (vp - cost) * pend
                tot_cost += cost
                n_rebal += 1
                pend = None
            holdings = holdings * (c_mat[i] / o_mat[i])
            eq[i] = holdings.sum()
            w_hist[i] = holdings / eq[i]
            reg_hist.append(eff_reg)
            streak_hist.append(red_streak)

        if i < n - 1 and is_eom.iloc[i]:
            new_eff, _, red_streak = step_persistence_regime(dt, close_df, ind, eff_reg, red_streak)
            tgt_dict, _ = _weights_for_effective_regime(dt, close_df, ind, new_eff)
            tgt_arr = np.array([tgt_dict[a] for a in assets], dtype=np.float64)
            cw = holdings / holdings.sum()
            if (new_eff != eff_reg) or (float(np.max(np.abs(tgt_arr - cw))) >= deadband):
                pend = tgt_arr
            eff_reg = new_eff

    eq_s = pd.Series(eq, index=sim_idx, name="AWM-9-Red-Persistence")
    yrs = (sim_idx[-1] - sim_idx[0]).days / 365.25
    return {
        "name": "AWM-9-Red-Persistence",
        "equity": eq_s,
        "daily_ret": eq_s.pct_change().fillna(0.0),
        "weights": pd.DataFrame(w_hist, index=sim_idx, columns=assets),
        "regime": pd.Series(reg_hist, index=sim_idx, name="regime"),
        "red_streak": pd.Series(streak_hist, index=sim_idx, name="red_streak"),
        "annual_turnover": tot_to / yrs,
        "total_tx_costs": tot_cost,
        "num_rebalances": n_rebal,
    }
