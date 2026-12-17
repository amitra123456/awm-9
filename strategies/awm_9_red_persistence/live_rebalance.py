"""Live Monthly Rebalance Runner for AWM-9-Red-Persistence."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(REPO_ROOT))

from shared.data_loader import AWM9_ASSETS, EXPENSE_RATIOS, load_market_data
from shared.simulator import compute_indicators
from strategies.awm_9_red_persistence.engine import (
    _weights_for_effective_regime,
    backtest_awm9_red_persistence,
    step_persistence_regime,
)


def main():
    parser = argparse.ArgumentParser(description="Generate live AWM-9-Red-Persistence monthly rebalance table.")
    parser.add_argument("--capital", type=float, default=800_000.0)
    parser.add_argument("--refresh", action="store_true")
    args = parser.parse_args()

    close_df, open_df, _ = load_market_data(force_refresh=args.refresh)
    sim = backtest_awm9_red_persistence(close_df, open_df, start_date="2006-01-03", initial_capital=args.capital)
    latest_dt = close_df.index[-1]
    prev_eff = str(sim["regime"].iloc[-2])
    prev_streak = int(sim["red_streak"].iloc[-2])

    ind = compute_indicators(close_df)
    eff_reg, raw_reg, new_streak = step_persistence_regime(latest_dt, close_df, ind, prev_eff, prev_streak)
    w, diag = _weights_for_effective_regime(latest_dt, close_df, ind, eff_reg)

    print(f"=== AWM-9-RED-PERSISTENCE LIVE TARGET ALLOCATION (As of {latest_dt.date()}, Capital: ${args.capital:,.0f}) ===")
    print(f"Effective Regime : {eff_reg} (Raw AWM-9: {raw_reg} | RED Streak: {new_streak}/2 | Prior: {prev_eff})")
    print(f"SPY vs SMA200    : ${diag['spy_px']:.2f} vs ${diag['sma200']:.2f} ({(diag['trend_ratio']-1)*100:+.2f}%) | 10M: {diag['spy_mom_10m']*100:+.2f}% | Vol20: {diag['vol20']*100:.2f}%")
    print(f"QQQM vs SMA200   : ${diag['qqqm_px']:.2f} vs ${diag['qqqm_sma200']:.2f} ({(diag['qqqm_px']/diag['qqqm_sma200']-1)*100:+.2f}%) | Guard Triggered: {diag['qqqm_guard_triggered']}")
    print(f"Factor Ranking   : {' > '.join(diag['ranked_factors'])} | Defensives Passing: {diag['defensive_passing'] or ['SGOV Only']}\n")

    hdr = f"{'Ticker':6s} | {'Target %':>8s} | {'Target $':>11s} | {'Price':>8s} | {'Shares':>7s} | {'Actual $':>11s} | {'ER %':>6s}"
    print(hdr)
    print("-" * len(hdr))
    tot_alloc = 0.0
    w_er = 0.0
    for a in AWM9_ASSETS:
        px = float(close_df.loc[latest_dt, a])
        tgt = args.capital * w[a]
        sh = int(np.floor(tgt / px)) if w[a] > 0 else 0
        act = sh * px
        tot_alloc += act
        w_er += w[a] * EXPENSE_RATIOS[a]
        print(f"{a:6s} | {w[a]*100:>7.2f}% | ${tgt:>10,.2f} | ${px:>7.2f} | {sh:>7d} | ${act:>10,.2f} | {EXPENSE_RATIOS[a]*100:>5.3f}%")
    print("-" * len(hdr))
    print(f"Cash Residual: ${args.capital - tot_alloc:,.2f} | Weighted ER: {w_er*100:.3f}% (${args.capital*w_er:,.2f}/yr)")


if __name__ == "__main__":
    main()
