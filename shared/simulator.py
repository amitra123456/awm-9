"""
Strictly Causal Daily Dollar-Level Simulator & Metrics Engine for AWM-9 and AWC-7.

Execution Guarantees:
- All signals computed strictly from Close[<= t] (zero lookahead).
- Trades execute at Open[t+1] after overnight drift Close[t] -> Open[t+1].
- Explicit round-trip transaction costs deducted on traded notional.
- Exact daily dollar bookkeeping reconciliation.
"""

from __future__ import annotations

from typing import Callable, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd


def compute_indicators(close_df: pd.DataFrame) -> Dict[str, pd.DataFrame | pd.Series]:
    spy = close_df["SPY"]
    spy_ret = spy.pct_change()
    return {
        "spy": spy,
        "sma200": spy.rolling(200).mean(),
        "vol20": spy_ret.rolling(20).std() * np.sqrt(252.0),
        "ret_6m": close_df.pct_change(126),
        "ret_10m": close_df.pct_change(210),
        "ret_12m": close_df.pct_change(252),
        "vol_6m": close_df.pct_change().rolling(126).std() * np.sqrt(252.0),
        "sma200_all": close_df.rolling(200).mean(),
    }


def run_causal_simulation(
    close_df: pd.DataFrame,
    open_df: pd.DataFrame,
    assets: List[str],
    weight_fn: Callable[[pd.Timestamp, pd.DataFrame, Dict, str], Tuple[Dict[str, float], str, Dict]],
    name: str,
    start_date: str = "2000-03-15",
    initial_capital: float = 800_000.0,
    deadband: float = 0.05,
    rt_cost_bps: float = 3.0,
) -> Dict:
    """Run strictly causal Strict-EOM simulation with t-close -> t+1-open execution."""
    ind = compute_indicators(close_df)
    sim_idx = close_df.index[close_df.index >= pd.Timestamp(start_date)]
    n = len(sim_idx)

    months = sim_idx.to_period("M")
    is_eom = pd.Series(False, index=sim_idx)
    for i in range(n - 1):
        if months[i] != months[i + 1]:
            is_eom.iloc[i] = True

    prior_loc = close_df.index.get_loc(sim_idx[0]) - 1
    prior_dt = close_df.index[prior_loc]
    init_w, regime, _ = weight_fn(prior_dt, close_df, ind, "GREEN")

    entry_cost = initial_capital * (0.5 * rt_cost_bps / 10_000.0)
    holdings = np.array([(initial_capital - entry_cost) * init_w[a] for a in assets], dtype=np.float64)

    close_mat = close_df.loc[sim_idx, assets].values
    open_mat = open_df.loc[sim_idx, assets].values
    holdings = holdings * (close_mat[0] / open_mat[0])

    equity_curve = np.zeros(n, dtype=np.float64)
    equity_curve[0] = holdings.sum()
    weights_hist = np.zeros((n, len(assets)), dtype=np.float64)
    weights_hist[0] = holdings / equity_curve[0]
    regime_hist: List[str] = [regime]

    total_oneway_turnover = 0.0
    total_tx_costs = entry_cost
    num_rebalances = 0
    pending_target: Optional[np.ndarray] = None

    for i in range(n):
        dt = sim_idx[i]
        if i > 0:
            holdings = holdings * (open_mat[i] / close_mat[i - 1])
            v_open_pre = holdings.sum()

            if pending_target is not None:
                h_tgt = v_open_pre * pending_target
                oneway_notional = 0.5 * np.abs(h_tgt - holdings).sum()
                oneway_to = oneway_notional / v_open_pre if v_open_pre > 0 else 0.0
                tx_cost = oneway_notional * (rt_cost_bps / 10_000.0)
                holdings = (v_open_pre - tx_cost) * pending_target
                total_oneway_turnover += oneway_to
                total_tx_costs += tx_cost
                num_rebalances += 1
                pending_target = None

            holdings = holdings * (close_mat[i] / open_mat[i])
            equity_curve[i] = holdings.sum()
            weights_hist[i] = holdings / equity_curve[i]
            regime_hist.append(regime)

        if i < n - 1 and is_eom.iloc[i]:
            tgt_dict, new_regime, _ = weight_fn(dt, close_df, ind, regime)
            tgt_arr = np.array([tgt_dict[a] for a in assets], dtype=np.float64)
            cur_w = holdings / holdings.sum()
            if (new_regime != regime) or (float(np.max(np.abs(tgt_arr - cur_w))) >= deadband):
                pending_target = tgt_arr
            regime = new_regime

    eq_series = pd.Series(equity_curve, index=sim_idx, name=name)
    years = (sim_idx[-1] - sim_idx[0]).days / 365.25
    return {
        "name": name,
        "equity": eq_series,
        "daily_ret": eq_series.pct_change().fillna(0.0),
        "weights": pd.DataFrame(weights_hist, index=sim_idx, columns=assets),
        "regime": pd.Series(regime_hist, index=sim_idx, name="regime"),
        "annual_turnover": total_oneway_turnover / years,
        "total_tx_costs": total_tx_costs,
        "num_rebalances": num_rebalances,
    }


def simulate_static_benchmark(
    close_df: pd.DataFrame,
    open_df: pd.DataFrame,
    weights: Dict[str, float],
    name: str,
    start_date: str = "2000-03-15",
    initial_capital: float = 800_000.0,
    rebalance_freq: Optional[str] = None,
    annual_advisory_fee: float = 0.0,
    rt_cost_bps: float = 3.0,
) -> Dict:
    assets = list(weights.keys())
    w_arr = np.array([weights[a] for a in assets], dtype=np.float64)
    w_arr = w_arr / w_arr.sum()

    sim_idx = close_df.index[close_df.index >= pd.Timestamp(start_date)]
    n = len(sim_idx)
    rebal = np.zeros(n, dtype=bool)
    if rebalance_freq in ("M", "Q", "Y"):
        p = sim_idx.to_period(rebalance_freq)
        for i in range(n - 1):
            if p[i] != p[i + 1]:
                rebal[i] = True

    entry_cost = initial_capital * (0.5 * rt_cost_bps / 10_000.0)
    holdings = (initial_capital - entry_cost) * w_arr
    c_mat = close_df.loc[sim_idx, assets].values
    o_mat = open_df.loc[sim_idx, assets].values
    holdings = holdings * (c_mat[0] / o_mat[0])

    eq = np.zeros(n, dtype=np.float64)
    eq[0] = holdings.sum()
    day_diffs = sim_idx.to_series().diff().dt.days.fillna(0.0).clip(lower=0.0, upper=10.0).values
    pend = False

    for i in range(n):
        if i > 0:
            holdings = holdings * (o_mat[i] / c_mat[i - 1])
            vp = holdings.sum()
            if pend:
                ht = vp * w_arr
                ow = 0.5 * np.abs(ht - holdings).sum()
                holdings = (vp - ow * rt_cost_bps / 10_000.0) * w_arr
                pend = False
            holdings = holdings * (c_mat[i] / o_mat[i])
            if annual_advisory_fee > 0:
                holdings = holdings * (1.0 - annual_advisory_fee * (day_diffs[i] / 365.25))
            eq[i] = holdings.sum()
        if i < n - 1 and rebal[i]:
            pend = True

    eq_s = pd.Series(eq, index=sim_idx, name=name)
    return {"name": name, "equity": eq_s, "daily_ret": eq_s.pct_change().fillna(0.0), "annual_turnover": 0.0, "total_tx_costs": entry_cost}


def compute_metrics(equity: pd.Series, spy_ret: pd.Series, rf_daily: pd.Series, annual_turnover: float = 0.0) -> Dict:
    eq = equity.dropna()
    ret = eq.pct_change().dropna()
    common = ret.index.intersection(spy_ret.index).intersection(rf_daily.index)
    r, m, rf = ret.loc[common].values, spy_ret.loc[common].values, rf_daily.loc[common].values

    years = (eq.index[-1] - eq.index[0]).days / 365.25
    cagr = (eq.iloc[-1] / eq.iloc[0]) ** (1.0 / years) - 1.0
    ann_vol = float(np.std(r, ddof=1) * np.sqrt(252.0))
    ex_r, ex_m = r - rf, m - rf
    sharpe = float((np.mean(ex_r) / np.std(ex_r, ddof=1)) * np.sqrt(252.0)) if np.std(ex_r, ddof=1) > 0 else 0.0

    dd = eq / eq.cummax() - 1.0
    max_dd = float(dd.min())

    cov = np.cov(ex_r, ex_m, ddof=1)
    beta = float(cov[0, 1] / cov[1, 1]) if cov[1, 1] > 0 else 0.0
    alpha_daily = float(np.mean(ex_r) - beta * np.mean(ex_m))
    resid = ex_r - (alpha_daily + beta * ex_m)
    n_obs = len(ex_r)
    s2 = float(np.sum(resid ** 2) / max(n_obs - 2, 1))
    sxx = float(np.sum((ex_m - np.mean(ex_m)) ** 2))
    se_alpha = np.sqrt(s2 * (1.0 / n_obs + (np.mean(ex_m) ** 2) / max(sxx, 1e-12)))
    alpha_t = float(alpha_daily / se_alpha) if se_alpha > 0 else 0.0

    return {
        "end_value_usd": round(float(eq.iloc[-1]), 0),
        "cagr_pct": round(cagr * 100.0, 2),
        "ann_vol_pct": round(ann_vol * 100.0, 2),
        "max_dd_pct": round(max_dd * 100.0, 2),
        "sharpe": round(sharpe, 2),
        "beta": round(beta, 2),
        "alpha_ann_pct": round(alpha_daily * 252.0 * 100.0, 2),
        "alpha_t": round(alpha_t, 2),
        "annual_turnover_pct": round(annual_turnover * 100.0, 1),
    }


def calendar_year_returns(equity: pd.Series) -> pd.Series:
    years = sorted(equity.index.year.unique())
    out = {}
    prev_end = equity.iloc[0]
    for yr in years:
        end_val = equity[equity.index.year == yr].iloc[-1]
        out[yr] = round(float((end_val / prev_end - 1.0) * 100.0), 2)
        prev_end = end_val
    return pd.Series(out)
