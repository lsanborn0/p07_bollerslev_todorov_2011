"""Data-validation test for Table 1: do deeper out-of-the-money options agree with the fitted Q tails?

Table 7's GMM fits the generalized Pareto tails to options 7.5% to 10% out of
the money (K/F = 0.925 to 0.9 and 1.075 to 1.1). Table 1's rows for 20% moves
are therefore an extrapolation. Options further out of the money (K/F = 0.85
and 0.80 for puts, 1.15 and 1.20 for calls) are data the fit never used, so
they give an independent check of that extrapolation.

The check compares shapes, not levels. Under the paper's model (2.6) the jump
tail's level varies over time but its shape does not, so on any set of days

    mean LT(m) / mean LT(ref)  =  I(m) / I(ref),

where I is the tail integral of tail_integrals.py at the fitted (xi, sigma)
and ref is the deepest level used in the fit (K/F = 0.9 for puts, 1.1 for
calls). The observed ratio (left-hand side) uses the days in Table 7's window
(January 1996 to June 2007) whose quotes reach K/F = m; the fitted ratio
(right-hand side) comes from our Table 7 fit. Restricting to those days does
not bias the comparison under the model, because the shape does not vary with
the level. In the data it can: deep options are only quoted when they are
worth at least a tick.

Tolerances were fixed before the check was first run. Tests skip when the
WRDS-derived files are absent (e.g. in GitHub Actions).
"""

from pathlib import Path

import numpy as np
import pytest

from settings import config

DATA_DIR = Path(config("DATA_DIR"))
MEASURES_PATH = DATA_DIR / "q_tail_measures.parquet"
DEEP_PATH = DATA_DIR / "q_tail_deep_measures.parquet"

## Check design and tolerances (fixed in advance)
# Moneyness K/F of the deeper options checked, and of the reference option
# (the deepest one used in the fit) whose measure the deeper one is compared to.
DEEP_MONEYNESS = {"left": (0.85, 0.80), "right": (1.15, 1.20)}
REFERENCE_MONEYNESS = {"left": 0.90, "right": 1.10}
# Judge a level only if quotes reach it on at least a year of trading days;
# with fewer, the comparison is too noisy to mean anything. The validation
# table reports the coverage either way.
MIN_DAYS = 250
# The observed ratio passes if it is within N_SE standard errors of the fitted
# one, or within REL_TOL of it, whichever is wider: the same rule as the
# replication tests for Tables 1 and 7. The standard error combines the
# sampling error of the observed ratio (Parzen kernel, as for Table 7) and the
# estimation error of the fitted shape (delta method). Their correlation is
# ignored, which makes the test more lenient, not less.
N_SE = 3
REL_TOL = 0.25

CHECKS = [(side, m) for side, levels in DEEP_MONEYNESS.items() for m in levels]


def _require(path):
    if not path.exists():
        pytest.skip(
            f"{path.name} not built; run `doit validate_tail_extrapolation` with WRDS access"
        )


def tolerance(row):
    """Largest allowed gap between the observed and fitted ratios for one check."""
    se = np.hypot(row["observed_std_error"], row["model_std_error"])
    return max(N_SE * se, REL_TOL * row["model_ratio"])


@pytest.fixture(scope="module")
def check():
    _require(MEASURES_PATH)
    _require(DEEP_PATH)
    from jump_intensities import q_tail_fits
    from q_tail_measures import load_q_tail_measures
    from validate_tail_extrapolation import (
        extrapolation_check,
        load_deep_tail_measures,
    )

    fits = q_tail_fits(load_q_tail_measures())
    table = extrapolation_check(load_deep_tail_measures(), fits)
    return table.set_index(["side", "moneyness"])


@pytest.mark.parametrize("side,level", CHECKS, ids=lambda v: str(v))
def test_deeper_options_match_the_fitted_tail(check, side, level):
    row = check.loc[(side, level)]
    if row["n_days"] < MIN_DAYS:
        pytest.skip(
            f"quotes reach K/F = {level} on only {row['n_days']} days (< {MIN_DAYS})"
        )
    gap = abs(row["observed_ratio"] - row["model_ratio"])
    assert gap <= tolerance(row), (
        row["observed_ratio"],
        row["model_ratio"],
        tolerance(row),
    )
