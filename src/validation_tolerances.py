"""Settings and tolerances of the data-validation checks whose exhibits report them.

The checks of Table 7's inputs (test_validation_q_tails.py) and of Table 1's
extrapolation (test_validation_tail_extrapolation.py) assert these, and the
scripts that build their exhibits (validate_q_tails.py and
validate_tail_extrapolation.py) import them, so each table reports exactly
what its tests check. They live here rather than in the test files so that
production code never imports from tests. (Figure 1's checks in
test_validation_options.py keep their tolerances in the test file, because
its exhibits do not report them.)

Each value was fixed before its check was first run on the data and has not
changed since. The git history shows each one first in its test file.
"""

import numpy as np

## Table 7's inputs: the six daily tail measures (validate_q_tails.py)
# Share of trading days with all six measures.
MIN_SHARE_DAYS_COMPLETE = 0.995
# Monotonicity can only fail through quotes that themselves allow arbitrage.
MIN_SHARE_DAYS_MONOTONE = 0.99
# Convexity can also fail through kinks of the piecewise-linear vol interpolation.
MIN_SHARE_DAYS_CONVEX = 0.95
# Median leave-one-out pricing error, in units of the quote's half bid-ask spread.
MAX_MEDIAN_LOO_ERROR = 1.0
# Largest relative difference from Figure 1's LT and RT at K/F = 0.9 and 1.1.
FIGURE1_REL_TOL = 1e-10

## Table 1's extrapolation: deeper options against the fitted Q tails
## (validate_tail_extrapolation.py)
# Moneyness K/F of the deeper options checked, and of the reference option
# (the deepest one used in the fit) whose measure the deeper one is compared to.
DEEP_MONEYNESS = {"left": (0.85, 0.80), "right": (1.15, 1.20)}
REFERENCE_MONEYNESS = {"left": 0.90, "right": 1.10}
# Judge a level only if quotes reach it on at least a year of trading days;
# with fewer, the comparison is too noisy to mean anything. The validation
# table reports the coverage either way.
MIN_DAYS_REACHED = 250
# The observed ratio passes if it is within EXTRAPOLATION_N_SE standard errors
# of the fitted one, or within EXTRAPOLATION_REL_TOL of it, whichever is wider:
# the same rule as the replication tests for Tables 1 and 7. The standard error
# combines the sampling error of the observed ratio (Parzen kernel, as for
# Table 7) and the estimation error of the fitted shape (delta method). Their
# correlation is ignored, which makes the test more lenient, not less.
EXTRAPOLATION_N_SE = 3
EXTRAPOLATION_REL_TOL = 0.25


def extrapolation_tolerance(row):
    """Largest allowed gap between the observed and fitted ratios for one check."""
    se = np.hypot(row["observed_std_error"], row["model_std_error"])
    return max(EXTRAPOLATION_N_SE * se, EXTRAPOLATION_REL_TOL * row["model_ratio"])
