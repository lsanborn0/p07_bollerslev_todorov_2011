"""
Data validation of the P panel against Bollerslev, Patton and Quaedvlieg (2016).

Their replication package (public.econ.duke.edu/~ap172/code.html, item 12) has
daily realized measures for the S&P 500 index from 5-minute TAQ returns,
1997-2013: realized variance (RV) and bipower variation (BPV), a jump-robust
estimate of the continuous part. The course staff suggested checking our daily
continuous/jump split against it for 2003-2008.

The two are not built the same way, so the tolerances allow for:
- the instrument: the S&P 500 index vs. SPY trades;
- the session: we compare on 09:35-16:00 ET, dropping our three post-close bars
  (16:05-16:15), since their day most likely ends at the 16:00 close;
- the continuous part: our truncated CV (Section III.A) vs. their bipower BPV.
Jump shares (truncation vs. bipower) are compared in the exhibit, not tested.

Tolerances were fixed, and committed, before the comparison was run. The tests
skip until both the P panel and the BPQ data are available.
"""

import numpy as np
import pandas as pd
import pytest

from realized_measures import load_p_panel, p_panel_paths

pull_bpq = pytest.importorskip("pull_bpq")
validate_bpq = pytest.importorskip("validate_bpq")

## Tolerances (fixed in advance)
MIN_LOG_RV_CORRELATION = 0.95
MEDIAN_RV_RATIO_RANGE = (0.80, 1.25)  # ours / theirs
MIN_LOG_CV_BPV_CORRELATION = 0.90


@pytest.fixture(scope="module")
def comparison() -> pd.DataFrame:
    """
    Our measures and BPQ's, day by day, on 09:35-16:00 ET, 2003-09-10 to 2008-12-31.

    Returns (pd.DataFrame): date, rv_ours, cv_ours, rv_bpq, bpv_bpq (daily %^2).
    """
    if not p_panel_paths()["daily"].exists():
        pytest.skip("P panel not built; run `doit p_panel`")
    if not pull_bpq.BPQ_PATH.exists():
        pytest.skip("BPQ data not pulled; run `doit pull:bpq`")
    panel = load_p_panel()
    return validate_bpq.comparison_table(
        panel.increments, panel.daily, pull_bpq.load_bpq()
    )


def log_correlation(x: pd.Series, y: pd.Series) -> float:
    """
    Correlation of log(x) and log(y) over the days where both are positive.

    Inputs:
        x (pd.Series): first measure
        y (pd.Series): second measure

    Returns (float): the correlation.
    """
    keep = (x > 0) & (y > 0)
    return float(np.corrcoef(np.log(x[keep]), np.log(y[keep]))[0, 1])


def test_realized_variance_moves_with_bpq(comparison: pd.DataFrame) -> None:
    """
    Daily log RV is correlated at least 0.95 with BPQ's.

    Inputs:
        comparison (pd.DataFrame): the day-by-day comparison

    Returns (None): asserts; fails the test otherwise.
    """
    rho = log_correlation(comparison["rv_ours"], comparison["rv_bpq"])
    assert rho >= MIN_LOG_RV_CORRELATION


def test_realized_variance_level_matches_bpq(comparison: pd.DataFrame) -> None:
    """
    The median ratio of our daily RV to BPQ's is between 0.80 and 1.25.

    Inputs:
        comparison (pd.DataFrame): the day-by-day comparison

    Returns (None): asserts; fails the test otherwise.
    """
    ratio = (comparison["rv_ours"] / comparison["rv_bpq"]).median()
    lo, hi = MEDIAN_RV_RATIO_RANGE
    assert lo <= ratio <= hi


def test_continuous_variation_moves_with_bipower_variation(
    comparison: pd.DataFrame,
) -> None:
    """
    Daily log CV (ours, truncated) is correlated at least 0.90 with BPQ's log BPV.

    Inputs:
        comparison (pd.DataFrame): the day-by-day comparison

    Returns (None): asserts; fails the test otherwise.
    """
    rho = log_correlation(comparison["cv_ours"], comparison["bpv_bpq"])
    assert rho >= MIN_LOG_CV_BPV_CORRELATION
