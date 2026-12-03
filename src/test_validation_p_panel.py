"""
Data validation for the P panel: checks against facts we did not compute.

1. Large-move counts. The instructor independently counted SPY 5-minute returns
   larger than 0.6% in absolute value (the paper's tail cutoff): 4 from September
   2003 to June 2007 and 548 from July 2007 to December 2008 (email, Dec 2 2026).
2. CRSP. Our TAQ close-to-close SPY returns, measured at the NYSE close, against
   CRSP's daily SPY price return (``retx``), an independent record of the same
   moves. Differences come from the last trade at or before the close vs. the
   official closing price.

Tolerances were fixed, and committed, before these tests were first run on our
data (see docs_src/site/deviations.md). The tests skip when the data are missing.
"""

from datetime import date

import numpy as np
import polars as pl
import pytest

from realized_measures import p_panel_paths

## Tolerances (fixed in advance)
TAIL_CUTOFF = 0.006  # the paper's 0.6% truncation level (Table A.I)
PRE_CRISIS = (date(2003, 9, 10), date(2007, 6, 30))
PRE_CRISIS_MAX_COUNT = 10  # instructor's count: 4
CRISIS = (date(2007, 7, 1), date(2008, 12, 31))
CRISIS_COUNT_RANGE = (493, 603)  # instructor's count: 548, +-10%
MIN_CRSP_CORRELATION = 0.99
MAX_MEDIAN_ABS_DIFF = 0.0005  # 5 bp
LARGE_DIFF = 0.005  # 50 bp
MAX_SHARE_LARGE_DIFF = 0.01


@pytest.fixture(scope="module")
def increments() -> pl.DataFrame:
    """
    Every 5-minute increment in the P panel.

    Returns (pl.DataFrame): the increments table.
    """
    path = p_panel_paths()["increments"]
    if not path.exists():
        pytest.skip("P panel not built; run `doit p_panel`")
    return pl.read_parquet(path)


def count_large_moves(increments: pl.DataFrame, window: tuple[date, date]) -> int:
    """
    Number of 5-minute increments larger than the 0.6% cutoff in absolute value.

    Inputs:
        increments (pl.DataFrame): the increments table
        window (tuple[date, date]): first and last date

    Returns (int): the count.
    """
    in_window = increments.filter(pl.col("date").is_between(*window))
    return in_window.filter(pl.col("r").abs() > TAIL_CUTOFF).height


def test_few_large_moves_before_the_crisis(increments: pl.DataFrame):
    assert count_large_moves(increments, PRE_CRISIS) <= PRE_CRISIS_MAX_COUNT


def test_large_move_count_in_the_crisis_matches_the_independent_count(
    increments: pl.DataFrame,
):
    lo, hi = CRISIS_COUNT_RANGE
    assert lo <= count_large_moves(increments, CRISIS) <= hi


@pytest.fixture(scope="module")
def taq_vs_crsp() -> pl.DataFrame:
    """
    Daily SPY price returns from TAQ (at the NYSE close) and from CRSP, side by side.

    Returns (pl.DataFrame): date, r_taq, r_crsp.
    """
    from validate_p_panel import taq_and_crsp_daily_returns

    try:
        return taq_and_crsp_daily_returns()
    except FileNotFoundError as err:
        pytest.skip(f"data missing ({err}); run `doit clean_taq pull:crsp_spy`")


def test_taq_daily_returns_track_crsp(taq_vs_crsp: pl.DataFrame):
    diff = (taq_vs_crsp["r_taq"] - taq_vs_crsp["r_crsp"]).abs().to_numpy()
    corr = np.corrcoef(taq_vs_crsp["r_taq"], taq_vs_crsp["r_crsp"])[0, 1]
    assert corr >= MIN_CRSP_CORRELATION
    assert np.median(diff) <= MAX_MEDIAN_ABS_DIFF
    assert (diff > LARGE_DIFF).mean() <= MAX_SHARE_LARGE_DIFF
