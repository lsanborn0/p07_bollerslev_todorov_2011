"""
Data validation for the P panel: checks against facts we did not compute.

Large-move counts: the instructor independently counted SPY 5-minute returns
larger than 0.6% in absolute value (the paper's tail cutoff): 4 from September
2003 to June 2007 and 548 from July 2007 to December 2008 (email, Dec 2 2026).
The bars themselves are validated against the SPX index in ``test_taq.py``.

Tolerances were fixed, and committed, before these tests were first run on our
data. The tests skip when the P panel has not been built.
"""

from datetime import date

import pandas as pd
import pytest

from realized_measures import p_panel_paths

## Tolerances (fixed in advance)
TAIL_CUTOFF = 0.006  # the paper's 0.6% truncation level (Table A.I)
PRE_CRISIS = (date(2003, 9, 10), date(2007, 6, 30))
PRE_CRISIS_MAX_COUNT = 10  # instructor's count: 4
CRISIS = (date(2007, 7, 1), date(2008, 12, 31))
CRISIS_COUNT_RANGE = (493, 603)  # instructor's count: 548, +-10%


@pytest.fixture(scope="module")
def increments() -> pd.DataFrame:
    """
    Every 5-minute increment in the P panel.

    Returns (pd.DataFrame): the increments table.
    """
    path = p_panel_paths()["increments"]
    if not path.exists():
        pytest.skip("P panel not built; run `doit p_panel`")
    return pd.read_parquet(path)


def count_large_moves(increments: pd.DataFrame, window: tuple[date, date]) -> int:
    """
    Number of 5-minute increments larger than the 0.6% cutoff in absolute value.

    Inputs:
        increments (pd.DataFrame): the increments table
        window (tuple[date, date]): first and last date

    Returns (int): the count.
    """
    start, end = (pd.Timestamp(d) for d in window)
    in_window = increments["date"].between(start, end)
    return int((in_window & (increments["r"].abs() > TAIL_CUTOFF)).sum())


def test_few_large_moves_before_the_crisis(increments: pd.DataFrame) -> None:
    """
    Before July 2007 there are at most PRE_CRISIS_MAX_COUNT 0.6% moves (instructor: 4).

    Inputs:
        increments (pd.DataFrame): the P panel's increments table

    Returns (None): asserts; fails the test otherwise.
    """
    assert count_large_moves(increments, PRE_CRISIS) <= PRE_CRISIS_MAX_COUNT


def test_large_move_count_in_the_crisis_matches_the_independent_count(
    increments: pd.DataFrame,
) -> None:
    """
    Our July 2007 - Dec 2008 count of 0.6% moves is within 10% of the instructor's 548.

    Inputs:
        increments (pd.DataFrame): the P panel's increments table

    Returns (None): asserts; fails the test otherwise.
    """
    lo, hi = CRISIS_COUNT_RANGE
    assert lo <= count_large_moves(increments, CRISIS) <= hi
