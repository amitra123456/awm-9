"""
Unified Total-Return Market Data Loader for AWM-9 and AWC-7 (1999-2026).

Downloads dividend-adjusted total-return Open/Close prices from Yahoo Finance,
caches locally in data/, and splices pre-ETF inception histories continuously
using exact underlying total-return index/mutual-fund share classes (conservatively
without adding upward expense-ratio credits):
  VOO  <- SPY   (pre 2010-09-09)
  QQQM <- QQQ   (pre 2020-10-13)
  VUG  <- VIGRX (pre 2004-01-30, Vanguard Growth Index Fund)
  VTV  <- VIVAX (pre 2004-01-30, Vanguard Value Index Fund)
  IEF  <- VFITX (pre 2002-07-30, Vanguard Interm-Term Treasury Fund)
  TLT  <- VUSTX (pre 2002-07-30, Vanguard Long-Term Treasury Fund)
  GLDM <- GLD   (pre 2018-06-26) <- GC=F (pre 2004-11-18; flat/inactive before 2000-08-30)
  SGOV <- ^IRX  (actual daily 3M T-Bill yield minus 0.09% ER, pre 2020-06-01)
  XLV, XLP, SPY, QQQ: 100% live since <= 1999-03-10.
"""

from __future__ import annotations

from pathlib import Path
from typing import Dict, List, Tuple

import numpy as np
import pandas as pd
import yfinance as yf

REPO_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = REPO_ROOT / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)

RAW_TICKERS = [
    "SPY", "VOO", "QQQ", "QQQM", "VUG", "VIGRX", "VTV", "VIVAX",
    "XLV", "XLP", "IEF", "VFITX", "TLT", "VUSTX",
    "GLDM", "GLD", "GC=F", "SGOV", "AGG", "^IRX", "^VIX",
]

AWM9_ASSETS = ["VOO", "QQQM", "VUG", "VTV", "XLV", "XLP", "SGOV", "GLDM", "TLT"]
AWC7_ASSETS = ["VOO", "QQQM", "VUG", "VTV", "SGOV", "GLDM", "IEF"]

EXPENSE_RATIOS = {
    "VOO": 0.0003,
    "QQQM": 0.0015,
    "VUG": 0.0004,
    "VTV": 0.0004,
    "XLV": 0.0009,
    "XLP": 0.0009,
    "SGOV": 0.0009,
    "GLDM": 0.0010,
    "TLT": 0.0015,
    "IEF": 0.0015,
    "SPY": 0.000945,
    "AGG": 0.0003,
}


def _splice_chain(raw_c: pd.DataFrame, raw_o: pd.DataFrame, chain: List[str]) -> Tuple[pd.Series, pd.Series]:
    c = raw_c[chain[0]].copy()
    o = raw_o[chain[0]].copy()
    for p in chain[1:]:
        first_valid = c.first_valid_index()
        if first_valid is None:
            c = raw_c[p].copy()
            o = raw_o[p].copy()
            continue
        pc = raw_c[p].ffill()
        po = raw_o[p].fillna(pc).ffill()
        if pd.isna(pc.loc[first_valid]):
            continue
        scale = c.loc[first_valid] / pc.loc[first_valid]
        mask = c.index < first_valid
        c.loc[mask] = pc.loc[mask] * scale
        o.loc[mask] = po.loc[mask] * scale
    o = o.fillna(c)
    return c, o


def load_market_data(force_refresh: bool = False) -> Tuple[pd.DataFrame, pd.DataFrame, pd.Series]:
    """Return (close_df, open_df, rf_daily) covering 1999-03-10 to latest trading day."""
    cache_c = DATA_DIR / "market_close_1999_2026.parquet"
    cache_o = DATA_DIR / "market_open_1999_2026.parquet"
    cache_rf = DATA_DIR / "rf_daily_1999_2026.parquet"

    if not force_refresh and cache_c.exists() and cache_o.exists() and cache_rf.exists():
        return (
            pd.read_parquet(cache_c),
            pd.read_parquet(cache_o),
            pd.read_parquet(cache_rf)["rf_daily"],
        )

    print(f"Downloading {len(RAW_TICKERS)} total-return series from Yahoo Finance (1999-03-10 to present)...")
    df = yf.download(RAW_TICKERS, start="1999-03-10", auto_adjust=True, progress=False, threads=True)
    raw_c = df["Close"].copy()
    raw_o = df["Open"].copy()
    raw_c.index = pd.to_datetime(raw_c.index).tz_localize(None)
    raw_o.index = pd.to_datetime(raw_o.index).tz_localize(None)

    valid_idx = raw_c["SPY"].dropna().index
    raw_c = raw_c.reindex(valid_idx)
    raw_o = raw_o.reindex(valid_idx)

    c_out = pd.DataFrame(index=valid_idx)
    o_out = pd.DataFrame(index=valid_idx)

    # Full-history live ETFs
    for t in ["SPY", "XLV", "XLP"]:
        c_out[t] = raw_c[t].ffill()
        o_out[t] = raw_o[t].fillna(c_out[t]).ffill()

    # Spliced total-return ETFs
    c_out["VOO"], o_out["VOO"] = _splice_chain(raw_c, raw_o, ["VOO", "SPY"])
    c_out["QQQM"], o_out["QQQM"] = _splice_chain(raw_c, raw_o, ["QQQM", "QQQ"])
    c_out["VUG"], o_out["VUG"] = _splice_chain(raw_c, raw_o, ["VUG", "VIGRX"])
    c_out["VTV"], o_out["VTV"] = _splice_chain(raw_c, raw_o, ["VTV", "VIVAX"])
    c_out["IEF"], o_out["IEF"] = _splice_chain(raw_c, raw_o, ["IEF", "VFITX"])
    c_out["TLT"], o_out["TLT"] = _splice_chain(raw_c, raw_o, ["TLT", "VUSTX"])
    c_out["GLDM"], o_out["GLDM"] = _splice_chain(raw_c, raw_o, ["GLDM", "GLD", "GC=F"])
    c_out["GLDM"] = c_out["GLDM"].bfill()
    o_out["GLDM"] = o_out["GLDM"].bfill()

    # Daily ^IRX risk-free rate & SGOV spliced net of 0.09% ER
    irx_gross = raw_c["^IRX"].reindex(valid_idx).ffill().bfill().clip(lower=0.0) / 100.0
    day_diffs = valid_idx.to_series().diff().dt.days.fillna(1.0).clip(lower=1.0, upper=10.0)
    rf_daily = pd.Series(irx_gross.values * (day_diffs.values / 365.0), index=valid_idx, name="rf_daily")

    net_rate = (irx_gross - EXPENSE_RATIOS["SGOV"]).clip(lower=0.0)
    tbill_idx = pd.Series(100.0 * np.cumprod(1.0 + net_rate.values * (day_diffs.values / 365.0)), index=valid_idx)
    first_sgov = raw_c["SGOV"].first_valid_index()
    scale_sgov = raw_c["SGOV"].loc[first_sgov] / tbill_idx.loc[first_sgov]
    sgov_c = raw_c["SGOV"].copy()
    sgov_o = raw_o["SGOV"].copy()
    pre_sgov = valid_idx < first_sgov
    sgov_c.loc[pre_sgov] = tbill_idx.loc[pre_sgov] * scale_sgov
    sgov_o.loc[pre_sgov] = tbill_idx.loc[pre_sgov] * scale_sgov
    c_out["SGOV"] = sgov_c.ffill()
    o_out["SGOV"] = sgov_o.fillna(c_out["SGOV"]).ffill()

    req = list(dict.fromkeys(AWM9_ASSETS + AWC7_ASSETS + ["SPY"]))
    mask = c_out[req].notna().all(axis=1) & o_out[req].notna().all(axis=1)
    c_out = c_out.loc[mask, req]
    o_out = o_out.loc[mask, req]
    rf_daily = rf_daily.loc[mask]

    c_out.to_parquet(cache_c)
    o_out.to_parquet(cache_o)
    pd.DataFrame({"rf_daily": rf_daily}).to_parquet(cache_rf)
    return c_out, o_out, rf_daily
