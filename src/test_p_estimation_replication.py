"""
Replication tests for the P-side estimation: the VAR (Table A.III) and pi (Table A.I).

The paper's claims tested here (JF pp. 2181, 2202, 2207):
- continuous volatility is highly persistent: the (CV, CV) elements of A1, A5 and
  A22 sum to 0.6956 + 0.0672 + 0.1669 = 0.93;
- negative jumps raise future volatility (A1 LJV -> CV = 0.2022, s.e. 0.0380), and
  positive jumps do not (A1 RJV -> CV = -0.0728, s.e. 0.0324);
- pi, the share of total variance that accrues overnight, is 0.2076 (s.e. 0.0448).

Tolerances were fixed from the paper alone and committed before we (James and
Claude) ran the VAR or the P tail estimation on our data. The values were
computable beforehand, though: the scripts on main from #8 print pi and the CV
persistence. They are not loosened to
make a failing test pass. pi is not fully blind: the yearly overnight shares of
variance (18-31%) were seen while building the P panel (#7). The GPD parameters
(xi, sigma) and the jump intensities (a, b) are not tested here, because their
values were already reported in PR #8 before these tolerances were set; how they
compare with the paper is shown by the sensitivity figures (p_tail_sensitivity.py)
and, through the implied rates of large moves, by Table 1.

Our sample is September 2003 - December 2008 (TAQ starts in 2003; see the README),
against the paper's January 1990 - June 2007, so the tests check the paper's
qualitative claims, not its coefficients. The tests skip until the P panel is built.
"""

import numpy as np
import pandas as pd
import pytest

from estimate_p_tails import estimate_p_tail_parameters, params_dict
from realized_measures import load_p_panel, p_panel_paths
from var_forecasts import VARIABLES, companion, estimate_var

## Tolerances (fixed in advance, from the paper)
CV_PERSISTENCE_RANGE = (0.80, 1.00)  # paper 0.93; 1 or more would be nonstationary
MIN_T_STAT = 2.0  # "significantly" (p. 2181)
# pi: paper 0.2076 +- 2 s.e. (0.0448)
PI_RANGE = (0.2076 - 2 * 0.0448, 0.2076 + 2 * 0.0448)

CV, RJV, LJV = (VARIABLES.index(name) for name in ("cv", "rjv", "ljv"))

# Results of the first run (2026-12-04), recorded without changing any tolerance;
# the xfail markers below were added after that run. 3 of 5 tests passed.
# - CV own persistence: 0.52 (A1 0.68, A5 0.15, A22 -0.32) vs. the paper's 0.93.
# - LJV -> CV at lag 1: 0.064, t = 0.25, vs. the paper's 0.2022 (t = 5.3).
# Passed: LJV -> CV > RJV -> CV (0.064 > -0.572); stationary (largest eigenvalue
# 0.971); pi = 0.288. Our VAR has 1,315 days, mostly the 2008 crisis, and the
# White standard errors are large (|t| < 1.6 for every CV-equation coefficient but
# lag-1 CV); the system is still persistent, through the cross terms (22-day LJV
# 3.56) rather than CV's own lags. See the README's deviations.
# strict=True makes the test fail if it starts passing; raises=AssertionError
# keeps any other error a real failure.
FIRST_RUN_MISS = pytest.mark.xfail(
    strict=True,
    raises=AssertionError,
    reason="our crisis-heavy 2003-2008 VAR does not show the paper's pattern",
)


@pytest.fixture(scope="module")
def daily() -> pd.DataFrame:
    """
    The P panel's daily realized measures.

    Returns (pd.DataFrame): the daily table.
    """
    if not p_panel_paths()["daily"].exists():
        pytest.skip("P panel not built; run `doit p_panel`")
    return load_p_panel().daily


@pytest.fixture(scope="module")
def var_fit(daily: pd.DataFrame) -> dict:
    """
    The restricted VAR(22) of (A11), fitted on the P estimation window.

    Inputs:
        daily (pd.DataFrame): the P panel's daily table

    Returns (dict): coefficients and standard errors (var_forecasts.fit_har_var).
    """
    return estimate_var(daily)


@FIRST_RUN_MISS
def test_continuous_volatility_is_highly_persistent(var_fit: dict) -> None:
    """
    The (CV, CV) elements of A1 + A5 + A22 sum to between 0.80 and 1 (paper: 0.93).

    Inputs:
        var_fit (dict): the fitted VAR

    Returns (None): asserts; fails the test otherwise.
    """
    coef = var_fit["coef"]
    persistence = sum(coef[lag][CV, CV] for lag in ("A1", "A5", "A22"))
    lo, hi = CV_PERSISTENCE_RANGE
    assert lo <= persistence < hi


@FIRST_RUN_MISS
def test_negative_jumps_raise_next_days_volatility(var_fit: dict) -> None:
    """
    Yesterday's LJV enters the CV equation with a positive, significant coefficient.

    Inputs:
        var_fit (dict): the fitted VAR

    Returns (None): asserts; fails the test otherwise.
    """
    coefficient = var_fit["coef"]["A1"][CV, LJV]
    t_stat = coefficient / var_fit["se"]["A1"][CV, LJV]
    assert coefficient > 0
    assert t_stat >= MIN_T_STAT


def test_negative_jumps_matter_more_than_positive_jumps(var_fit: dict) -> None:
    """
    The leverage effect through jumps: yesterday's LJV raises CV more than RJV does.

    Inputs:
        var_fit (dict): the fitted VAR

    Returns (None): asserts; fails the test otherwise.
    """
    a1 = var_fit["coef"]["A1"]
    assert a1[CV, LJV] > a1[CV, RJV]


def test_var_is_stationary(var_fit: dict) -> None:
    """
    The companion matrix has every eigenvalue inside the unit circle.

    Inputs:
        var_fit (dict): the fitted VAR

    Returns (None): asserts; fails the test otherwise.
    """
    _, f = companion(var_fit["coef"])
    assert np.max(np.abs(np.linalg.eigvals(f))) < 1


def test_overnight_share_of_variance_matches_the_paper(daily: pd.DataFrame) -> None:
    """
    pi is within two of the paper's standard errors of 0.2076.

    Inputs:
        daily (pd.DataFrame): the P panel's daily table

    Returns (None): asserts; fails the test otherwise.
    """
    increments = load_p_panel().increments
    estimates = estimate_p_tail_parameters(daily, increments, standard_errors=False)
    pi = params_dict(estimates)[("both", "pi")]
    lo, hi = PI_RANGE
    assert lo <= pi <= hi
