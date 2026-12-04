"""
Replication tests for Figure 6 (JF Figure A.1): the time-of-day factor TOD_i.

The paper does not publish TOD values, so we compare against a digitized copy of
its figure (data_manual/figure_a1_tod_digitized.csv) and against the shape the
paper describes ("the previously well-documented U-shape"). Tolerances were
fixed, and committed, before the tests were first run on our data; each one's
source is given next to it below. The tests skip when the P panel has
not been built (e.g. in GitHub Actions).
"""

from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from realized_measures import p_panel_paths
from settings import config

MANUAL_DATA_DIR = Path(config("MANUAL_DATA_DIR"))

## Tolerances (fixed in advance)
# TOD is a ratio to the average bar, so it averages ~1; the digitized paper curve
# averages 0.998. Reading precision of the figure: about +-0.05.
MEAN_TOD_TOLERANCE = 0.05
# The paper's first increment (8:35-8:40 CST) is ~1.44; SPY at the cash open is at
# least as volatile as futures, so we require it to be clearly above 1.
FIRST_BAR_MIN = 1.2
# The paper's midday trough is ~0.70-0.75; the range allows for SPY vs futures.
MIDDAY_WINDOW_ET = ("11:00", "13:00")
MIDDAY_MIN_RANGE = (0.60, 0.85)
# Shape agreement with the digitized curve over the cash session. The last three
# bars (16:05-16:15 ET) are excluded: there the paper's futures keep trading
# actively while SPY trades thinly after the close.
CORRELATION_WINDOW_ET = ("09:40", "16:00")
MIN_CORRELATION = 0.70


@pytest.fixture(scope="module")
def tod() -> pd.DataFrame:
    """
    The TOD table, joined to the digitized paper curve by bar.

    Returns (pd.DataFrame): bar, time_et, tod, tod_paper.
    """
    path = p_panel_paths()["tod"]
    if not path.exists():
        pytest.skip("P panel not built; run `doit p_panel`")
    paper = pd.read_csv(MANUAL_DATA_DIR / "figure_a1_tod_digitized.csv")
    return pd.read_parquet(path).merge(paper[["bar", "tod_paper"]], on="bar")


def test_tod_averages_one(tod: pd.DataFrame) -> None:
    """
    Our 80 TOD values average 1, within MEAN_TOD_TOLERANCE.

    Inputs:
        tod (pd.DataFrame): our TOD factor merged with the digitized paper curve

    Returns (None): asserts; fails the test otherwise.
    """
    assert abs(tod["tod"].mean() - 1) <= MEAN_TOD_TOLERANCE


def test_volatility_is_high_at_the_open(tod: pd.DataFrame) -> None:
    """
    TOD for the first increment (ending 09:40 ET) exceeds FIRST_BAR_MIN.

    Inputs:
        tod (pd.DataFrame): our TOD factor merged with the digitized paper curve

    Returns (None): asserts; fails the test otherwise.
    """
    assert tod.loc[tod["time_et"] == "09:40", "tod"].item() > FIRST_BAR_MIN


def test_midday_trough_is_where_the_paper_has_it(tod: pd.DataFrame) -> None:
    """
    The lowest TOD between 11:00 and 13:00 ET lies in MIDDAY_MIN_RANGE.

    Inputs:
        tod (pd.DataFrame): our TOD factor merged with the digitized paper curve

    Returns (None): asserts; fails the test otherwise.
    """
    lo, hi = MIDDAY_WINDOW_ET
    midday = tod.loc[tod["time_et"].between(lo, hi), "tod"]
    assert MIDDAY_MIN_RANGE[0] <= midday.min() <= MIDDAY_MIN_RANGE[1]


def test_shape_matches_the_papers_figure(tod: pd.DataFrame) -> None:
    """
    Our TOD curve correlates with the digitized paper curve at least MIN_CORRELATION.

    Inputs:
        tod (pd.DataFrame): our TOD factor merged with the digitized paper curve

    Returns (None): asserts; fails the test otherwise.
    """
    lo, hi = CORRELATION_WINDOW_ET
    session = tod[tod["time_et"].between(lo, hi)]
    corr = np.corrcoef(session["tod"].to_numpy(), session["tod_paper"].to_numpy())[0, 1]
    assert corr >= MIN_CORRELATION
