"""Replication tests for Figure 1 (risk-neutral implied measures).

Each test compares our daily RT^Q_t(k), LT^Q_t(k), and QV^Q_t series to a number
reported in Bollerslev and Todorov (2011, working paper version of January 2011).
The tolerances below were fixed *before* the measures were first computed and
must not be loosened to make a failing test pass. Where a tolerance was chosen
with partial knowledge of the data, the docstring says so.

These tests need the pulled WRDS data, so they are skipped when it is absent
(e.g. in GitHub Actions, which has no WRDS credentials).
"""

from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from settings import config

DATA_DIR = Path(config("DATA_DIR"))
ESTIMATION_END_DATE = pd.Timestamp(config("ESTIMATION_END_DATE"))
MEASURES_PATH = DATA_DIR / "risk_neutral_measures.parquet"

pytestmark = pytest.mark.skipif(
    not MEASURES_PATH.exists(),
    reason="risk_neutral_measures.parquet not built; run `doit figure1` with WRDS access",
)

## Paper values and tolerances (fixed in advance)
PAPER_N_DAYS = 3237  # Section 4.2: Jan 1996 - Dec 2008
N_DAYS_REL_TOL = 0.02
PAPER_MEDIAN_BUS_DAYS = 14  # Footnote 28: median working days to expiration
MEDIAN_BUS_DAYS_TOL = 1
PAPER_MEAN_QV = 0.0472  # Table 2: E(QV^Q_t), Jan 1996 - Jun 2007
PAPER_MEAN_QV_SE = 0.0046  # Table 2 standard error
MEAN_QV_N_SE = 2


@pytest.fixture(scope="module")
def measures():
    df = pd.read_parquet(MEASURES_PATH)
    return df[(df["date"] >= "1996-01-01") & (df["date"] <= "2008-12-31")]


def test_number_of_trading_days(measures):
    """The paper has 3,237 option days; we allow 2% for data-vintage differences.

    The raw pull (before cleaning) had 3,272 days, 1.1% above the paper, which
    was known when this tolerance was set.
    """
    n = measures["date"].nunique()
    assert abs(n - PAPER_N_DAYS) / PAPER_N_DAYS <= N_DAYS_REL_TOL, n


def test_median_business_days_to_expiry(measures):
    """Footnote 28: the median option in the sample has 14 working days left."""
    median_days = measures["bus_days_to_settlement"].median()
    assert abs(median_days - PAPER_MEDIAN_BUS_DAYS) <= MEDIAN_BUS_DAYS_TOL, median_days


def test_mean_implied_variance_matches_table_2(measures):
    """Average QV^Q over Jan 1996 - Jun 2007 is within 2 standard errors of 0.0472."""
    in_sample = measures[measures["date"] <= ESTIMATION_END_DATE]
    mean_qv = in_sample["QV"].mean()
    assert abs(mean_qv - PAPER_MEAN_QV) <= MEAN_QV_N_SE * PAPER_MEAN_QV_SE, mean_qv


def test_left_tail_dominates_right_tail(measures):
    """Section 4.2: the left tail measure 'substantially exceeds' the right tail.

    We require LT > RT on average and on at least 90% of days.
    """
    assert measures["LT"].mean() > measures["RT"].mean()
    assert (measures["LT"] > measures["RT"]).mean() >= 0.90


def test_fall_2008_peaks_match_figure_1(measures):
    """Figure 1 shows all three measures at 'unprecedented levels in Fall 2008'.

    Read off the figure: sqrt(QV) peaks near 100 (we accept 80-120), and the
    left tail exceeds the top of its 0-60 axis (we require a peak of at least 40).
    """
    fall_2008 = measures[(measures["date"] >= "2008-09-01")]
    peak_vol = 100 * np.sqrt(fall_2008["QV"].max())
    peak_lt = 100 * fall_2008["LT"].max()
    assert 80 <= peak_vol <= 120, peak_vol
    assert peak_lt >= 40, peak_lt
    # The 2008 peak is the sample maximum for each measure.
    for col in ["QV", "LT", "RT"]:
        assert fall_2008[col].max() == measures[col].max(), col
