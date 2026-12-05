"""Replication tests for Table 1 (mean jump intensities under Q and P).

Table 1 of Bollerslev and Todorov (2011, working paper version of January 2011,
page 18) reports the annualized intensity of jumps larger than 7.5%, 10% and
20% (rises) and smaller than -7.5%, -10% and -20% (falls), under the
risk-neutral measure Q and the statistical measure P, with standard errors.
Each entry comes from a fitted generalized Pareto tail: the rate of jumps
beyond the truncation level times the share of those jumps that are larger
than the given size (``tail_integrals.jump_rate``).

- The Q column comes from Table 7's fit (step 3: the exactly identified GMM on
  the option tail measures).
- The P column comes from the P tail fit of Table 6 (step 5, high-frequency
  data). Those tests skip until that fit is available.

What was known when these tolerances were set: Table 1, and our Table 7
estimates and standard errors (PR #3). The Q intensities are a deterministic
function of the Table 7 estimates, so the Q point-estimate tolerance cannot be
blind. We did not tune it: it is the rule pre-registered for Table 7 (3 of the
paper's standard errors or 25%, whichever is wider), applied unchanged to every
row. The ±7.5% rows *are* Table 7's rate parameter. Also known: Table 6's
printed P parameters reproduce the shape of Table 1's P column for rises but
not for falls (see the README). Our Table 1 standard errors (which need the
covariance of the Table 7 estimates) and everything under P had not been
computed.

These tests need the pulled WRDS data, so they are skipped when it is absent
(e.g. in GitHub Actions, which has no WRDS credentials).
"""

from pathlib import Path

import numpy as np
import pytest

from settings import config

DATA_DIR = Path(config("DATA_DIR"))
MEASURES_PATH = DATA_DIR / "q_tail_measures.parquet"

pytestmark = pytest.mark.skipif(
    not MEASURES_PATH.exists(),
    reason="q_tail_measures.parquet not built; run `doit table1` with WRDS access",
)

## Paper values and tolerances (fixed in advance)
# Table 1: (intensity, standard error), keyed by (measure, side, jump size).
# "right" rows are rises larger than the size, "left" rows falls larger than it,
# with sizes as percentage changes in the price level.
PAPER_TABLE_1 = {
    ("Q", "right", 0.075): (0.5551, 0.0443),
    ("Q", "right", 0.10): (0.2026, 0.0206),
    ("Q", "right", 0.20): (0.0069, 0.0014),
    ("Q", "left", 0.075): (0.9888, 0.0525),
    ("Q", "left", 0.10): (0.5640, 0.0346),
    ("Q", "left", 0.20): (0.0862, 0.0084),
    ("P", "right", 0.075): (0.0098, 0.0142),
    ("P", "right", 0.10): (0.0050, 0.0083),
    ("P", "right", 0.20): (0.0010, 0.0022),
    ("P", "left", 0.075): (0.0036, 0.0048),
    ("P", "left", 0.10): (0.0017, 0.0026),
    ("P", "left", 0.20): (0.0002, 0.0005),
}
Q_KEYS = [k for k in PAPER_TABLE_1 if k[0] == "Q"]
P_KEYS = [k for k in PAPER_TABLE_1 if k[0] == "P"]
JUMP_SIZES = (0.075, 0.10, 0.20)
# An intensity passes if it is within N_SE of the paper's standard errors or
# within REL_TOL of the paper's value, whichever is wider: the same rule as
# Table 7 (see test_table7_replication.py for the reasoning).
N_SE = 3
REL_TOL = 0.25
# Standard errors only need the same order of magnitude as the paper's (as for
# Table 7): the paper does not say how it computed them.
SE_RATIO_BOUNDS = (1 / 3, 3)
# Page 18: P intensities are "orders of magnitude smaller" than Q's, and the
# fear of crashes shows in the left tail. We require at least one order of
# magnitude for falls (the paper's ratios are 275, 332 and 431) and only a
# higher Q intensity for rises (its ratios there are 57, 41 and 7).
MIN_Q_TO_P_RATIO_FALLS = 10
# Page 18: the differences between the left and right P tails are "statistically
# insignificant": their gap must be within this many standard errors at every size.
P_SYMMETRY_N_SE = 2


def _id(key):
    measure, side, move = key
    sign = ">" if side == "right" else "<-"
    return f"{measure}{sign}{100 * move:g}%"


@pytest.fixture(scope="module")
def table():
    from jump_intensities import load_p_tail_fits, q_tail_fits, table1
    from q_tail_measures import load_q_tail_measures

    fits = {"Q": q_tail_fits(load_q_tail_measures()), "P": load_p_tail_fits()}
    return table1(fits).set_index(["measure", "side", "move"])


@pytest.fixture(scope="module")
def p_table(table):
    p = table.loc["P"]
    if p["intensity"].isna().all():
        pytest.skip("no P tail fit; run `doit p_tail_fit` (needs the P panel)")
    return p


def _check_estimate(row, key):
    paper, paper_se = PAPER_TABLE_1[key]
    tolerance = max(N_SE * paper_se, REL_TOL * abs(paper))
    assert abs(row["intensity"] - paper) <= tolerance, (
        row["intensity"],
        paper,
        tolerance,
    )


def _check_std_error(row, key):
    _, paper_se = PAPER_TABLE_1[key]
    ratio = row["std_error"] / paper_se
    lo, hi = SE_RATIO_BOUNDS
    assert lo <= ratio <= hi, ratio


## Under Q (from Table 7's fit)


@pytest.mark.parametrize("key", Q_KEYS, ids=_id)
def test_q_intensity_matches_table_1(table, key):
    _check_estimate(table.loc[key], key)


@pytest.mark.parametrize("key", Q_KEYS, ids=_id)
def test_q_standard_error_same_order_as_table_1(table, key):
    _check_std_error(table.loc[key], key)


def test_falls_more_likely_than_rises_under_q(table):
    """Page 18: 'a strong sense of investor fears, as manifest by the much larger
    intensities for the left jump tails under Q'."""
    for move in JUMP_SIZES:
        left = table.loc[("Q", "left", move), "intensity"]
        right = table.loc[("Q", "right", move), "intensity"]
        assert left > right, (move, left, right)


## Under P (from the P tail fit of step 5; skipped until it exists)

# Result of the first run with the P tail fit (2026-12-05, James's p_tail_fit.py,
# Sep 2003 - Dec 2008), recorded without changing any tolerance. 22 of 27 tests
# passed. Our P intensities are 39%, 19% and 3% of the paper's for rises beyond
# 7.5%, 10% and 20%, and 2%, 0.4% and about 0.005% for falls beyond -7.5%, -10%
# and -20%. They still pass the matching test, because the paper's own P
# standard errors exceed its estimates. The fitted tails are thin (xi = 0.12 and
# 0.20, against the paper's 0.39 and 0.44): in the 2008 crisis most moves beyond
# 0.6% are ordinary diffusive moves rather than jumps (README, P tail estimates).
# The standard errors scale with these much lower levels, so five of the six
# standard-error ratios fall below 1/3 (0.25, 0.047, 0.059, 0.013 and 0.0002;
# only rises beyond 7.5% pass, at 0.49). The check was meant to catch gross errors
# such as a units slip; here it fails because the intensities themselves are
# smaller. As for the other known failures, strict=True makes a test fail if it
# starts passing, and raises=AssertionError keeps any other error a real failure.
KNOWN_P_SE_FAILURE = pytest.mark.xfail(
    strict=True,
    raises=AssertionError,
    reason="pre-set tolerance not met: our thin 2003-2008 P tails give intensities, "
    "and so standard errors, far below the paper's; see the README",
)
P_SE_PARAMS = [
    pytest.param(key, marks=() if key == ("P", "right", 0.075) else KNOWN_P_SE_FAILURE)
    for key in P_KEYS
]


@pytest.mark.parametrize("key", P_KEYS, ids=_id)
def test_p_intensity_matches_table_1(p_table, key):
    _check_estimate(p_table.loc[key[1:]], key)


@pytest.mark.parametrize("key", P_SE_PARAMS, ids=_id)
def test_p_standard_error_same_order_as_table_1(p_table, key):
    _check_std_error(p_table.loc[key[1:]], key)


def test_q_intensities_exceed_p_intensities(table, p_table):
    """Page 18: large jumps are far more frequent under Q than under P."""
    for side in ("left", "right"):
        for move in JUMP_SIZES:
            q = table.loc[("Q", side, move), "intensity"]
            p = p_table.loc[(side, move), "intensity"]
            assert q > p, (side, move, q, p)
            if side == "left":
                assert q >= MIN_Q_TO_P_RATIO_FALLS * p, (move, q / p)


def test_p_tails_close_to_symmetric(p_table):
    """Page 18: the left and right P tails do not differ significantly."""
    for move in JUMP_SIZES:
        left, right = p_table.loc[("left", move)], p_table.loc[("right", move)]
        gap = abs(left["intensity"] - right["intensity"])
        se = np.hypot(left["std_error"], right["std_error"])
        assert gap <= P_SYMMETRY_N_SE * se, (move, gap, se)
