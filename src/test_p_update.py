"""
Data tests for the update of the P side: SPY 5-minute bars and the P panel from
the day after END_DATE (January 2009) through UPDATE_END_DATE.

The update panel is built on its own window: the time-of-day factor and alpha-bar
are re-estimated on 2009 onward, so the replication panel (Sep 2003 - Dec 2008)
is left unchanged.

These check the pulled data against independent facts (the NYSE calendar, CRSP's
daily SPY closing price, a known market event) and ask whether the paper's
intraday volatility pattern (Figure 6) held up after publication, with the same
tolerances as the replication's Figure 6 tests. All tolerances were fixed, and
committed, before the update data were cleaned or the update panel was built.
The tests skip when the data are not there (e.g. in GitHub Actions).
"""

import numpy as np
import pandas as pd
import pytest

from clean_optionmetrics import trading_days
from pull_taq import UPDATE_END_DATE, load_bars, taq_file_path, update_months
from test_figure6_replication import (
    CORRELATION_WINDOW_ET,
    FIRST_BAR_MIN,
    MANUAL_DATA_DIR,
    MEAN_TOD_TOLERANCE,
    MIDDAY_MIN_RANGE,
    MIDDAY_WINDOW_ET,
    MIN_CORRELATION,
)

## Tolerances (fixed in advance)
FULL_DAY_BARS = 81  # 09:35 ... 16:15, as in the replication
# The 6 May 2010 flash crash moved SPY about 5% within minutes, so the replication's
# 5% bound on a 5-minute move is too tight here; a bad print would be far larger.
MAX_ABS_5MIN_RETURN = 0.08
# TAQ's last trade in the bar ending at the NYSE close vs CRSP's official closing
# price for SPY (the same instrument). CRSP's is the closing auction's price, whose
# print lands in the next bar (16:05), so the two can differ by a few cents.
MEDIAN_TAQ_CRSP_DEVIATION = 0.001
MAX_TAQ_CRSP_DEVIATION = 0.02
MIN_CRSP_COVERAGE = 0.99  # share of update days with a CRSP close to compare
# 16 March 2020 was the most volatile day of the COVID crash (S&P 500 -12%).
ANCHOR_DAY = "2020-03-16"
ANCHOR_RV_MULTIPLE = 5


@pytest.fixture(scope="module")
def raw_bars() -> pd.DataFrame:
    """
    The pulled update bars.

    Returns (pd.DataFrame): date, timestamp, close, n_trades.
    """
    if not taq_file_path(*update_months()[0]).exists():
        pytest.skip("update bars not pulled; run `doit pull:taq_spy_update`")
    return load_bars(update_months())


@pytest.fixture(scope="module")
def clean() -> pd.DataFrame:
    """
    The cleaned update bars.

    Returns (pd.DataFrame): date, timestamp, close, n_trades on the full grid.
    """
    from clean_taq import UPDATE_CLEAN_PATH

    if not UPDATE_CLEAN_PATH.exists():
        pytest.skip("update bars not cleaned; run `doit clean_taq_update`")
    return pd.read_parquet(UPDATE_CLEAN_PATH)


@pytest.fixture(scope="module")
def panel():
    """
    The update P panel.

    Returns (PPanel): increments, daily and tod tables for 2009 onward.
    """
    from realized_measures import load_p_panel, p_panel_paths

    if not p_panel_paths(update=True)["daily"].exists():
        pytest.skip("update P panel not built; run `doit p_panel_update`")
    return load_p_panel(update=True)


def test_every_update_month_is_pulled(raw_bars: pd.DataFrame) -> None:
    """
    A file exists for every month from January 2009 through UPDATE_END_DATE.

    Inputs:
        raw_bars (pd.DataFrame): the pulled update bars

    Returns (None): asserts; fails the test otherwise.
    """
    missing = [m for m in update_months() if not taq_file_path(*m).exists()]
    assert not missing, f"months not pulled: {missing}"


def test_update_bars_cover_every_trading_day_from_2009_to_the_update_end(
    raw_bars: pd.DataFrame,
) -> None:
    """
    Bars exist on every NYSE trading day from the first of 2009 through
    UPDATE_END_DATE, and on no other day.

    Inputs:
        raw_bars (pd.DataFrame): the pulled update bars

    Returns (None): asserts; fails the test otherwise.
    """
    expected = trading_days("2009-01-01", UPDATE_END_DATE)
    have = pd.DatetimeIndex(raw_bars["date"].unique())
    assert expected.difference(have).empty, "trading days without bars"
    assert have.difference(expected).empty, "bars on non-trading days"


def test_update_grid_has_full_and_early_close_bar_counts(clean: pd.DataFrame) -> None:
    """
    Every day has one bar every 5 minutes from 09:35 to 15 minutes after the NYSE
    close: 81 on a full day, fewer on an early close.

    Inputs:
        clean (pd.DataFrame): the cleaned update bars

    Returns (None): asserts; fails the test otherwise.
    """
    from clean_taq import last_bar_times

    counts = clean.groupby("date").size()
    closes = last_bar_times(counts.index)
    first = counts.index + pd.Timedelta(hours=9, minutes=35)
    expected = ((closes.values - first.values) / np.timedelta64(5, "m")).astype(int) + 1
    assert (counts.values == expected).all()
    assert counts.max() == FULL_DAY_BARS


def spy_checks(clean: pd.DataFrame, anchor_day: str = ANCHOR_DAY) -> pd.Series:
    """
    The values the checks below test, as update_exhibits writes them for the README.

    Inputs:
        clean (pd.DataFrame): the cleaned update bars
        anchor_day (str): the day of the realized-variance check

    Returns (pd.Series): see update_exhibits.spy_data_checks.
    """
    from pull_crsp_spy import load_crsp_spy
    from update_exhibits import spy_data_checks

    return spy_data_checks(clean, load_crsp_spy(), anchor_day)


def test_no_bad_prints_in_the_update(clean: pd.DataFrame) -> None:
    """
    No 5-minute move reaches MAX_ABS_5MIN_RETURN.

    Inputs:
        clean (pd.DataFrame): the cleaned update bars

    Returns (None): asserts; fails the test otherwise.
    """
    assert spy_checks(clean)["max_five_minute_move"] < MAX_ABS_5MIN_RETURN


def test_taq_close_matches_crsp_closing_price(clean: pd.DataFrame) -> None:
    """
    SPY's last TAQ price in the bar ending at the NYSE close is within
    MEDIAN_TAQ_CRSP_DEVIATION of CRSP's closing price at the median, and within
    MAX_TAQ_CRSP_DEVIATION on every day.

    Inputs:
        clean (pd.DataFrame): the cleaned update bars

    Returns (None): asserts; fails the test otherwise.
    """
    from clean_taq import session_closes
    from pull_crsp_spy import load_crsp_spy

    crsp = load_crsp_spy().set_index("date")["prc"]
    closes = session_closes(pd.DatetimeIndex(clean["date"].unique()))
    at_close = clean[clean["timestamp"].isin(closes.values)]["date"]
    assert crsp.reindex(at_close).notna().sum() >= MIN_CRSP_COVERAGE * len(at_close)
    checks = spy_checks(clean)
    assert checks["taq_crsp_median_gap"] < MEDIAN_TAQ_CRSP_DEVIATION
    assert checks["taq_crsp_max_gap"] < MAX_TAQ_CRSP_DEVIATION


def test_realized_variance_spikes_in_the_covid_crash(clean: pd.DataFrame) -> None:
    """
    Realized variance on ANCHOR_DAY exceeds ANCHOR_RV_MULTIPLE times the median day.

    Inputs:
        clean (pd.DataFrame): the cleaned update bars

    Returns (None): asserts; fails the test otherwise.
    """
    assert spy_checks(clean, ANCHOR_DAY)["anchor_rv_multiple"] > ANCHOR_RV_MULTIPLE


def test_update_panel_has_every_day_and_its_overnight_return(panel) -> None:
    """
    The update panel's daily table has every trading day from 2009 through
    UPDATE_END_DATE, and an overnight return on every day, the first included
    (from the replication's last close).

    Inputs:
        panel (PPanel): the update P panel

    Returns (None): asserts; fails the test otherwise.
    """
    daily = panel.daily.sort_values("date")
    expected = trading_days("2009-01-01", UPDATE_END_DATE)
    assert pd.DatetimeIndex(daily["date"]).equals(expected)
    assert daily["r_on"].notna().all()


@pytest.fixture(scope="module")
def update_tod(panel) -> pd.DataFrame:
    """
    The update window's time-of-day factor, joined to the digitized paper curve.

    Inputs:
        panel (PPanel): the update P panel

    Returns (pd.DataFrame): bar, time_et, tod, tod_paper.
    """
    paper = pd.read_csv(MANUAL_DATA_DIR / "figure_a1_tod_digitized.csv")
    return panel.tod.merge(paper[["bar", "tod_paper"]], on="bar")


def test_figure6_held_up_tod_averages_one(update_tod: pd.DataFrame) -> None:
    """
    The update's TOD averages 1 within MEAN_TOD_TOLERANCE (replication tolerance).

    Inputs:
        update_tod (pd.DataFrame): update TOD merged with the digitized paper curve

    Returns (None): asserts; fails the test otherwise.
    """
    assert abs(update_tod["tod"].mean() - 1) <= MEAN_TOD_TOLERANCE


def test_figure6_held_up_volatility_is_high_at_the_open(
    update_tod: pd.DataFrame,
) -> None:
    """
    The update's TOD for the bar ending 09:40 ET exceeds FIRST_BAR_MIN.

    Inputs:
        update_tod (pd.DataFrame): update TOD merged with the digitized paper curve

    Returns (None): asserts; fails the test otherwise.
    """
    assert (
        update_tod.loc[update_tod["time_et"] == "09:40", "tod"].item() > FIRST_BAR_MIN
    )


def test_figure6_held_up_midday_trough(update_tod: pd.DataFrame) -> None:
    """
    The update's lowest TOD between 11:00 and 13:00 ET lies in MIDDAY_MIN_RANGE.

    Inputs:
        update_tod (pd.DataFrame): update TOD merged with the digitized paper curve

    Returns (None): asserts; fails the test otherwise.
    """
    lo, hi = MIDDAY_WINDOW_ET
    midday = update_tod.loc[update_tod["time_et"].between(lo, hi), "tod"]
    assert MIDDAY_MIN_RANGE[0] <= midday.min() <= MIDDAY_MIN_RANGE[1]


def test_figure6_held_up_shape_matches_the_paper(update_tod: pd.DataFrame) -> None:
    """
    The update's TOD correlates with the digitized paper curve at least
    MIN_CORRELATION over the cash session.

    Inputs:
        update_tod (pd.DataFrame): update TOD merged with the digitized paper curve

    Returns (None): asserts; fails the test otherwise.
    """
    lo, hi = CORRELATION_WINDOW_ET
    session = update_tod[update_tod["time_et"].between(lo, hi)]
    corr = np.corrcoef(session["tod"].to_numpy(), session["tod_paper"].to_numpy())[0, 1]
    assert corr >= MIN_CORRELATION
