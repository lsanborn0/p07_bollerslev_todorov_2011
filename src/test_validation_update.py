"""
Data-validation tests for the option data of the update (January 2009 - August 2025).

The same checks as the replication's (test_validation_options.py and
test_figure1_replication.py), with the same tolerances, applied to the options
pulled after the paper's sample:

1. Our model-free implied volatility sqrt(QV^Q_t) tracks the CBOE VIX.
2. Put-call parity: calls and puts at the same strike imply OptionMetrics' forward.
3. Coverage: usable quotes on every trading day, with no multi-day gaps.
4. Median business days to expiry near the paper's 14 (footnote 28).

One check is new, because SPX options changed after the paper: since 2015 SPX
also has weekly and daily expiries (SPXW), settled at the close (PM). The paper
uses the standard monthly options, settled at the open (AM) on the third
Friday. Our pull keeps AM-settled options with no expiry indicator, so:

5. The expiry we select on each day is the standard monthly: its settlement day
   is the third Friday of its month, or the Thursday before when that Friday is
   an exchange holiday.

The OptionMetrics data on WRDS end on 2025-08-29, so the option side of the
update ends there. Tolerances were fixed before the update data were pulled
(see the README, "Update"). Tests skip when the update files are absent (e.g. in
GitHub Actions).
"""

from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from settings import config

DATA_DIR = Path(config("DATA_DIR"))
MEASURES_PATH = DATA_DIR / "risk_neutral_measures_update.parquet"
CLEAN_PATH = DATA_DIR / "spx_options_clean_update.parquet"
RAW_OPTIONS_DIR = DATA_DIR / "optionmetrics_update"
VIX_PATH = DATA_DIR / "fred_vix_update.parquet"

## Tolerances (fixed in advance; the replication's, unchanged)
MIN_CORRELATION_WITH_VIX = 0.95
MEDIAN_RATIO_BOUNDS = (0.90, 1.10)
MAX_MEDIAN_PARITY_ERROR = 0.002
MIN_PUTS_PER_DAY = 5
MIN_CALLS_PER_DAY = 3
MAX_GAP_TRADING_DAYS = 1
PAPER_MEDIAN_BUS_DAYS = 14  # footnote 28
MEDIAN_BUS_DAYS_TOL = 1
# New check: the share of days whose selected expiry is the standard monthly.
MIN_SHARE_STANDARD_MONTHLY = 1.0


def require(path: Path) -> None:
    """
    Skip the test when a file of the update has not been built.

    Inputs:
        path (Path): the file the test reads

    Returns (None): skips the test when the file is missing.
    """
    if not path.exists():
        pytest.skip(f"{path.name} not built; run `doit update` with WRDS access")


@pytest.fixture(scope="module")
def measures() -> pd.DataFrame:
    """
    The daily option-implied measures of the update.

    Returns (pd.DataFrame): one row per option day, January 2009 - August 2025.
    """
    require(MEASURES_PATH)
    return pd.read_parquet(MEASURES_PATH)


@pytest.fixture(scope="module")
def clean() -> pd.DataFrame:
    """
    The cleaned option quotes of the update (the selected expiry on each day).

    Returns (pd.DataFrame): one row per quote.
    """
    require(CLEAN_PATH)
    return pd.read_parquet(CLEAN_PATH)


@pytest.fixture(scope="module")
def measures_with_vix(measures: pd.DataFrame) -> pd.DataFrame:
    """
    The measures merged with the VIX on the days both exist.

    Inputs:
        measures (pd.DataFrame): the daily measures of the update

    Returns (pd.DataFrame): the merged days, with ``vol`` = 100 sqrt(QV).
    """
    require(VIX_PATH)
    vix = pd.read_parquet(VIX_PATH)
    df = measures.merge(vix, on="date", how="inner").dropna(subset=["VIX"])
    df["vol"] = 100 * np.sqrt(df["QV"])
    return df


def test_implied_vol_tracks_vix(measures_with_vix: pd.DataFrame) -> None:
    """
    Our implied volatility and the VIX are correlated at 0.95 or more.

    Inputs:
        measures_with_vix (pd.DataFrame): the measures merged with the VIX

    Returns (None): asserts; fails the test otherwise.
    """
    corr = measures_with_vix["vol"].corr(measures_with_vix["VIX"])
    assert corr >= MIN_CORRELATION_WITH_VIX, corr


def test_implied_vol_level_close_to_vix(measures_with_vix: pd.DataFrame) -> None:
    """
    The median ratio of our implied volatility to the VIX is within [0.90, 1.10].

    Inputs:
        measures_with_vix (pd.DataFrame): the measures merged with the VIX

    Returns (None): asserts; fails the test otherwise.
    """
    ratio = (measures_with_vix["vol"] / measures_with_vix["VIX"]).median()
    lo, hi = MEDIAN_RATIO_BOUNDS
    assert lo <= ratio <= hi, ratio


def test_put_call_parity_forward(clean: pd.DataFrame) -> None:
    """
    The forward implied by parity at the strike nearest the money, F = K + e^{rT}(C - P),
    matches OptionMetrics' forward: median relative error at most 0.2%.

    Inputs:
        clean (pd.DataFrame): the cleaned quotes of the update

    Returns (None): asserts; fails the test otherwise.
    """
    require(RAW_OPTIONS_DIR)
    # Parity needs in- and out-of-the-money quotes at one strike, so use the raw
    # pull restricted to the (date, expiry) pairs that survive cleaning.
    keys = clean[["date", "exdate", "forward", "rate", "tau_cal"]].drop_duplicates()
    raw = pd.concat(
        [
            pd.read_parquet(p)
            for p in sorted(RAW_OPTIONS_DIR.glob("spx_options_*.parquet"))
        ],
        ignore_index=True,
    ).merge(keys, on=["date", "exdate"])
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
    wide["dist"] = (wide["strike_price"] / wide["forward"] - 1).abs()
    atm = wide.loc[wide.groupby("date")["dist"].idxmin()]
    implied_fwd = atm["strike_price"] + np.exp(atm["rate"] * atm["tau_cal"]) * (
        atm["C"] - atm["P"]
    )
    rel_err = ((implied_fwd - atm["forward"]) / atm["forward"]).abs()
    assert rel_err.median() <= MAX_MEDIAN_PARITY_ERROR, rel_err.median()


def test_coverage_every_trading_day(clean: pd.DataFrame) -> None:
    """
    Every day has at least 5 out-of-the-money puts and 3 calls, and no run of
    more than one trading day is missing.

    Inputs:
        clean (pd.DataFrame): the cleaned quotes of the update

    Returns (None): asserts; fails the test otherwise.
    """
    from clean_optionmetrics import trading_days

    counts = clean.groupby(["date", "cp_flag"]).size().unstack(fill_value=0)
    assert (counts["P"] >= MIN_PUTS_PER_DAY).all(), counts["P"].min()
    assert (counts["C"] >= MIN_CALLS_PER_DAY).all(), counts["C"].min()

    days = trading_days(clean["date"].min(), clean["date"].max())
    have = set(clean["date"].unique())
    missing = [d for d in days if d not in have]
    position = {d: i for i, d in enumerate(days)}
    longest, run, prev = 0, 0, None
    for d in missing:
        run = run + 1 if prev is not None and position[d] == position[prev] + 1 else 1
        longest, prev = max(longest, run), d
    assert longest <= MAX_GAP_TRADING_DAYS, (longest, missing[:10])


def test_median_business_days_to_expiry(measures: pd.DataFrame) -> None:
    """
    Footnote 28: the median option has 14 working days left; ours within 1.
    Weekly or daily expiries leaking into the selection would pull it well below.

    Inputs:
        measures (pd.DataFrame): the daily measures of the update

    Returns (None): asserts; fails the test otherwise.
    """
    median_days = measures["bus_days_to_settlement"].median()
    assert abs(median_days - PAPER_MEDIAN_BUS_DAYS) <= MEDIAN_BUS_DAYS_TOL, median_days


def is_standard_monthly_settlement(settlement: pd.Series) -> pd.Series:
    """
    Whether each settlement day is that of a standard monthly SPX option.

    Inputs:
        settlement (pd.Series): settlement days (datetime)

    Returns (pd.Series): True for the third Friday of the month, or for the
    Thursday before it when that Friday is not an NYSE trading day.
    """
    from clean_optionmetrics import trading_days

    third_friday = (settlement.dt.dayofweek == 4) & settlement.dt.day.between(15, 21)
    friday_after = settlement + pd.Timedelta(days=1)
    open_days = set(trading_days(friday_after.min(), friday_after.max()))
    thursday_before_holiday = (
        (settlement.dt.dayofweek == 3)
        & friday_after.dt.day.between(15, 21)
        & ~friday_after.isin(open_days)
    )
    return third_friday | thursday_before_holiday


def test_selected_expiry_is_the_standard_monthly(clean: pd.DataFrame) -> None:
    """
    On every day, the selected expiry settles on the third Friday of its month
    (or the Thursday before an exchange holiday): no weekly or daily expiry.

    Inputs:
        clean (pd.DataFrame): the cleaned quotes of the update

    Returns (None): asserts; fails the test otherwise.
    """
    days = clean[["date", "settlement"]].drop_duplicates()
    ok = is_standard_monthly_settlement(days["settlement"])
    assert ok.mean() >= MIN_SHARE_STANDARD_MONTHLY, days.loc[~ok].head(10)
