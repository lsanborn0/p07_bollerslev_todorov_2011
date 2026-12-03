"""Replication tests for Table 7 (estimates for the Q tail parameters).

Each test compares our exactly identified GMM estimates of the risk-neutral
jump-tail parameters with Table 7 of Bollerslev and Todorov (2011, working paper
version of January 2011, page 39). The tolerances below were fixed *before* the
GMM was first run on the data and must not be loosened to make a failing test
pass.

What was known when they were set: Table 7 itself; the six tail-measure means
that Table 7's estimates imply (computed from the paper's numbers alone with
``tail_integrals.expected_tail_measure``); and the README's Figure 1 notes, including that
backing implied vols out of mid quotes lowered average LT^Q by about 20%
relative to OptionMetrics' own vols. Our six-moneyness measures, their means,
and our estimates had not been computed.

These tests need the pulled WRDS data, so they are skipped when it is absent
(e.g. in GitHub Actions, which has no WRDS credentials).
"""

from pathlib import Path

import pandas as pd
import pytest

from settings import config

DATA_DIR = Path(config("DATA_DIR"))
MEASURES_PATH = DATA_DIR / "q_tail_measures.parquet"

pytestmark = pytest.mark.skipif(
    not MEASURES_PATH.exists(),
    reason="q_tail_measures.parquet not built; run `doit table7` with WRDS access",
)

## Paper values and tolerances (fixed in advance)
# Table 7: (estimate, standard error). "rate" is alpha * nu_bar(tr), the average
# annualized rate of jumps beyond the 7.5% truncation level.
PAPER_TABLE_7 = {
    ("left", "xi"): (0.2581, 0.02816),
    ("left", "sigma"): (0.0497, 0.0021),
    ("left", "rate"): (0.9888, 0.0525),
    ("right", "xi"): (0.0793, 0.0147),
    ("right", "sigma"): (0.0238, 0.0010),
    ("right", "rate"): (0.5551, 0.0443),
}
# A point estimate passes if it is within N_SE of the paper's standard errors or
# within REL_TOL of the paper's value, whichever is wider. Three standard errors
# covers differences of the size the paper's own sampling uncertainty allows;
# 25% covers level differences from the OptionMetrics data vintage and our
# documented implied-vol method (the same order as Figure 1's +-2 s.e. band on
# mean QV^Q, about +-19%). The level parameter (rate) moves one for one with
# the level of the tail measures; xi and sigma depend only on their shape across
# moneyness.
N_SE = 3
REL_TOL = 0.25
# The paper does not say how its standard errors were computed. Ours use the
# Parzen-kernel long-run covariance with 70 lags that the paper reports for its
# rank test on these daily option measures (Table 4), so we
# only require the same order of magnitude. This still catches gross errors
# such as ignoring autocorrelation or a units slip.
SE_RATIO_BOUNDS = (1 / 3, 3)


@pytest.fixture(scope="module")
def estimates():
    from estimate_q_tails import estimate_q_tail_parameters
    from q_tail_measures import load_q_tail_measures

    table = estimate_q_tail_parameters(load_q_tail_measures())
    return table.set_index(["side", "parameter"])


@pytest.mark.parametrize("key", list(PAPER_TABLE_7), ids=lambda k: "-".join(k))
def test_estimate_matches_table_7(estimates, key):
    paper, paper_se = PAPER_TABLE_7[key]
    ours = estimates.loc[key, "estimate"]
    tolerance = max(N_SE * paper_se, REL_TOL * abs(paper))
    assert abs(ours - paper) <= tolerance, (ours, paper, tolerance)


def test_left_tail_is_higher_and_heavier(estimates):
    """Page 39: 'Not only is the left tail under the Q distribution at a higher
    level, it also decays at a slower rate.'"""
    assert (
        estimates.loc[("left", "rate"), "estimate"]
        > estimates.loc[("right", "rate"), "estimate"]
    )
    assert (
        estimates.loc[("left", "xi"), "estimate"]
        > estimates.loc[("right", "xi"), "estimate"]
    )


@pytest.mark.parametrize("key", list(PAPER_TABLE_7), ids=lambda k: "-".join(k))
def test_standard_error_same_order_as_table_7(estimates, key):
    _, paper_se = PAPER_TABLE_7[key]
    ratio = estimates.loc[key, "std_error"] / paper_se
    lo, hi = SE_RATIO_BOUNDS
    assert lo <= ratio <= hi, ratio


def test_estimation_sample_is_january_1996_to_june_2007(estimates):
    """Table 7 caption: 'S&P 500 options data from January 1996 through June 2007'."""
    first = pd.Timestamp(estimates["first_date"].min())
    last = pd.Timestamp(estimates["last_date"].max())
    assert (first.year, first.month) == (1996, 1), first
    assert (last.year, last.month) == (2007, 6), last
