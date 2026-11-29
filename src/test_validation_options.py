"""Data-validation tests for the cleaned OptionMetrics panel and implied measures.

Unit tests check our code against inputs we construct. These tests instead
check the *data* against independent facts:

1. Our model-free implied volatility sqrt(QV^Q_t) should track the CBOE VIX
   (FRED series VIXCLS), which CBOE computes from the same SPX options with a
   similar formula but a 30-day calendar-time horizon.
2. Put-call parity: calls and puts at the same strike and expiration should
   imply (nearly) the same forward price as OptionMetrics' own forward.
3. Coverage: the cleaned panel should have usable quotes on every trading day,
   with no unexplained gaps.

Tolerances were fixed before the comparisons were first run. Tests skip when
the WRDS-derived files are absent (e.g. in GitHub Actions).
"""

from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from settings import config

DATA_DIR = Path(config("DATA_DIR"))
MEASURES_PATH = DATA_DIR / "risk_neutral_measures.parquet"
VIX_PATH = DATA_DIR / "fred_vix.parquet"
RAW_OPTIONS_DIR = DATA_DIR / "optionmetrics"

## Tolerances (fixed in advance)
MIN_CORRELATION_WITH_VIX = 0.95
# Our horizon is the nearest expiry in business time, VIX is 30 calendar days,
# so levels differ by term structure; the median ratio should still be near 1.
MEDIAN_RATIO_BOUNDS = (0.90, 1.10)
# Median absolute put-call-parity forward error, relative to the forward.
MAX_MEDIAN_PARITY_ERROR = 0.002
MIN_PUTS_PER_DAY = 5
MIN_CALLS_PER_DAY = 3
MAX_GAP_TRADING_DAYS = 1


def _require(path):
    if not path.exists():
        pytest.skip(f"{path.name} not built; run `doit` with WRDS access")


@pytest.fixture(scope="module")
def measures_with_vix():
    _require(MEASURES_PATH)
    _require(VIX_PATH)
    m = pd.read_parquet(MEASURES_PATH)
    vix = pd.read_parquet(VIX_PATH)
    df = m.merge(vix, on="date", how="inner").dropna(subset=["VIX"])
    df["vol"] = 100 * np.sqrt(df["QV"])
    return df


def test_implied_vol_tracks_vix(measures_with_vix):
    corr = measures_with_vix["vol"].corr(measures_with_vix["VIX"])
    assert corr >= MIN_CORRELATION_WITH_VIX, corr


def test_implied_vol_level_close_to_vix(measures_with_vix):
    ratio = (measures_with_vix["vol"] / measures_with_vix["VIX"]).median()
    lo, hi = MEDIAN_RATIO_BOUNDS
    assert lo <= ratio <= hi, ratio


def test_put_call_parity_forward():
    """Forward implied by parity, F = K + e^{rT}(C - P), matches OptionMetrics'."""
    from clean_optionmetrics import load_clean_options
    from pull_optionmetrics import load_spx_options

    _require(DATA_DIR / "spx_options_clean.parquet")
    clean = load_clean_options()
    # Parity needs ITM and OTM quotes at the same strike, so use the raw pull
    # restricted to the (date, exdate) pairs that survive cleaning.
    keys = clean[["date", "exdate", "forward", "rate", "tau_cal"]].drop_duplicates()
    raw = load_spx_options().merge(keys, on=["date", "exdate"])
    raw = raw[(raw["best_bid"] > 0) & (raw["best_offer"] > raw["best_bid"])]
    raw["mid"] = (raw["best_bid"] + raw["best_offer"]) / 2
    wide = (
        raw.pivot_table(
            index=["date", "exdate", "strike_price", "forward", "rate", "tau_cal"],
            columns="cp_flag",
            values="mid",
        )
        .dropna()
        .reset_index()
    )
    # Use the strike closest to the forward each day (most liquid pair).
    wide["dist"] = (wide["strike_price"] / wide["forward"] - 1).abs()
    atm = wide.loc[wide.groupby("date")["dist"].idxmin()]
    implied_fwd = atm["strike_price"] + np.exp(atm["rate"] * atm["tau_cal"]) * (
        atm["C"] - atm["P"]
    )
    rel_err = ((implied_fwd - atm["forward"]) / atm["forward"]).abs()
    assert rel_err.median() <= MAX_MEDIAN_PARITY_ERROR, rel_err.median()


def test_coverage_every_trading_day():
    """Every trading day has enough OTM puts and calls, with no multi-day gaps."""
    from clean_optionmetrics import load_clean_options, trading_days

    _require(DATA_DIR / "spx_options_clean.parquet")
    clean = load_clean_options()
    counts = clean.groupby(["date", "cp_flag"]).size().unstack(fill_value=0)
    assert (counts["P"] >= MIN_PUTS_PER_DAY).all(), counts["P"].min()
    assert (counts["C"] >= MIN_CALLS_PER_DAY).all(), counts["C"].min()

    days = trading_days(clean["date"].min(), clean["date"].max())
    have = set(clean["date"].unique())
    missing = [d for d in days if d not in have]
    # Longest run of consecutive missing trading days.
    position = {d: i for i, d in enumerate(days)}
    longest, run, prev = 0, 0, None
    for d in missing:
        run = run + 1 if prev is not None and position[d] == position[prev] + 1 else 1
        longest, prev = max(longest, run), d
    assert longest <= MAX_GAP_TRADING_DAYS, (longest, missing[:10])
