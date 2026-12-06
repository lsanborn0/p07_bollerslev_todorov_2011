"""Data tests for the SPY panel the live monitor's E-mini vs SPY check reads.

The update ends at UPDATE_END_DATE, but the monitor's validation compares the E-mini
with SPY over the monitor's window, which starts LIVE_START_DATE. ``p_panel_live`` is
the update's panel built through LIVE_SPY_END_DATE instead: the same bars, CRSP
dividends and method, so that comparison has enough days. These tests skip until the
panel is built (``doit p_panel_live``).
"""

import pandas as pd
import pytest

from clean_optionmetrics import trading_days
from monitor_tolerances import MIN_OVERLAP_DAYS
from settings import config

END_DATE = pd.Timestamp(config("END_DATE"))
UPDATE_END_DATE = pd.Timestamp(config("UPDATE_END_DATE"))
LIVE_SPY_END_DATE = pd.Timestamp(config("LIVE_SPY_END_DATE"))
LIVE_START_DATE = pd.Timestamp(config("LIVE_START_DATE"))
LIVE_BACKFILL_END_DATE = pd.Timestamp(config("LIVE_BACKFILL_END_DATE"))


@pytest.fixture(scope="module")
def live_daily() -> pd.DataFrame:
    """
    The live SPY panel's daily table.

    Returns (pd.DataFrame): one row per session, END_DATE to LIVE_SPY_END_DATE.
    """
    from realized_measures import p_panel_paths

    path = p_panel_paths(live=True)["daily"]
    if not path.exists():
        pytest.skip("live SPY panel not built; run `doit p_panel_live`")
    return pd.read_parquet(path)


def test_live_panel_has_every_session_through_the_live_spy_end(
    live_daily: pd.DataFrame,
) -> None:
    """
    Every NYSE session from the update's first day through LIVE_SPY_END_DATE is in it.

    Inputs:
        live_daily (pd.DataFrame): the live panel's daily table

    Returns (None): asserts; fails the test otherwise.
    """
    expected = trading_days(END_DATE + pd.Timedelta(days=1), LIVE_SPY_END_DATE)
    assert pd.DatetimeIndex(live_daily["date"]).equals(expected)


def test_live_panel_overlaps_the_monitor_window_by_the_minimum(
    live_daily: pd.DataFrame,
) -> None:
    """
    The monitor's check needs MIN_OVERLAP_DAYS sessions in both its window and SPY's.

    Inputs:
        live_daily (pd.DataFrame): the live panel's daily table

    Returns (None): asserts; fails the test otherwise.
    """
    dates = live_daily["date"]
    overlap = dates[(dates >= LIVE_START_DATE) & (dates <= LIVE_BACKFILL_END_DATE)]
    assert len(overlap) >= MIN_OVERLAP_DAYS


def test_crsp_has_every_live_panel_day(live_daily: pd.DataFrame) -> None:
    """
    SPY's overnight return adds back the dividend on ex-dates, from CRSP; a day CRSP
    does not cover would silently get no dividend.

    Inputs:
        live_daily (pd.DataFrame): the live panel's daily table

    Returns (None): asserts; fails the test otherwise.
    """
    from pull_crsp_spy import load_crsp_spy

    missing = set(live_daily["date"]) - set(load_crsp_spy()["date"])
    assert not missing, (
        f"{len(missing)} days without CRSP, from {min(missing):%Y-%m-%d}"
    )


def test_live_panel_has_the_update_panels_returns(live_daily: pd.DataFrame) -> None:
    """
    Through UPDATE_END_DATE both panels come from the same bars and dividends, so the
    realized variance and the overnight return agree (the continuous part can differ
    a little: its time-of-day factor is estimated on the longer window).

    Inputs:
        live_daily (pd.DataFrame): the live panel's daily table

    Returns (None): asserts; fails the test otherwise.
    """
    from realized_measures import p_panel_paths

    path = p_panel_paths(update=True)["daily"]
    if not path.exists():
        pytest.skip("update P panel not built; run `doit p_panel_update`")
    update = pd.read_parquet(path)
    live = live_daily[live_daily["date"] <= UPDATE_END_DATE].reset_index(drop=True)
    pd.testing.assert_frame_equal(
        live[["date", "rv", "r_on"]], update[["date", "rv", "r_on"]]
    )
