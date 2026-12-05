"""
Tests of the Monte Carlo for the P tail estimator (simulate_p_tails.py).

The simulation gives the jumps the paper's own tails (Table A.I: xi- = 0.3865,
xi+ = 0.4361) and asks what the paper's estimator (GPD fit to every 5-minute move
beyond 0.6%) recovers:
- "calm": volatility follows our pre-July-2007 CV path, tiled to about 10,000 days.
  The 0.6% cutoff then exceeds every jump threshold alpha_{t,i}, as the paper
  assumes (p. 2201), so the estimator should recover the true tail index.
- "our_path": volatility follows our September 2003 - December 2008 CV path. In the
  crisis, alpha_{t,i} exceeds 0.6% on many increments, so ordinary (diffusive) moves
  enter the fit. We expect them to pull the estimated tail index well below the
  truth, which would explain why the tail fitted to our data is thin.

Tolerances were fixed, and committed, before the simulation was written or run.
After review (PR #9) the jumps are drawn from 0.5% instead of 0.6% (see
simulate_p_tails.py), and two tests of the mechanism were added; their tolerances
were set after seeing 12-replication runs of the new design (below).
The jump-conditioned variant (only moves beyond both 0.6% and alpha_{t,i}) is
reported in the exhibit, not tested. The tests skip until the simulation has run.
"""

import pandas as pd
import pytest

simulate_p_tails = pytest.importorskip("simulate_p_tails")

## Tolerances (fixed in advance)
TRUE_XI = {"left": 0.3865, "right": 0.4361}  # Table A.I
CALM_MAX_ABS_ERROR = 0.10  # median estimate across replications
OUR_PATH_MAX_XI = 0.30  # median estimate: biased well below the truth (~0.4)
# Added after review, set after seeing 12-replication runs of the new design
# (calm 0.35 / 0.45, our path 0.13 / 0.08; ~260 moves fitted per tail against
# ~45 true jumps on our path):
MIN_CALM_MINUS_OUR_PATH_XI = 0.15  # median xi, calm path minus our path
MIN_FITTED_PER_TRUE_JUMP = 3.0  # our path: moves fitted / true jumps beyond 0.6%

# Results of the first run (2026-12-04, 50 replications, seed 32800), recorded
# without changing any tolerance; an xfail marker was added after that run.
# 2 of 4 tests passed.
# - Calm path: median xi 0.221 (left) and 0.278 (right), errors -0.166 and -0.158,
#   so the calm test was marked xfail. With diffusion switched off the jumps of
#   the same distribution gave 0.403 and 0.376, and we concluded that diffusive
#   noise biases xi down even in calm times. The reviewer of PR #9 showed that
#   this came from the design: jumps were drawn only beyond 0.6%, so diffusion
#   could push a jump below the cutoff but never one from below it above, which
#   thinned the moves just past the cutoff. With jumps drawn from 0.5% the calm
#   path recovers the true tails and the xfail was removed.
# - Our path: median xi 0.098 (left) and 0.117 (right), below 0.30 as predicted
#   (our data give 0.118 and 0.197).


@pytest.fixture(scope="module")
def results() -> pd.DataFrame:
    """
    One estimated tail index per run, method, side and replication.

    Returns (pd.DataFrame): run, method, side, replication, xi.
    """
    path = simulate_p_tails.SIMULATION_PATH
    if not path.exists():
        pytest.skip("simulation not run; run `doit p_tail_simulation`")
    return pd.read_parquet(path)


def median_xi(results: pd.DataFrame, run: str, side: str) -> float:
    """
    Median tail index from the paper's method across replications.

    Inputs:
        results (pd.DataFrame): the simulation results
        run (str): "calm" or "our_path"
        side (str): "left" or "right"

    Returns (float): the median estimate.
    """
    keep = (
        (results["run"] == run)
        & (results["method"] == "paper")
        & (results["side"] == side)
    )
    return float(results.loc[keep, "xi"].median())


@pytest.mark.parametrize("side", ["left", "right"])
def test_calm_volatility_recovers_the_true_tail_index(
    results: pd.DataFrame, side: str
) -> None:
    """
    With pre-crisis volatility, the median estimate is within 0.10 of the true xi.

    Inputs:
        results (pd.DataFrame): the simulation results
        side (str): "left" or "right"

    Returns (None): asserts; fails the test otherwise.
    """
    error = median_xi(results, "calm", side) - TRUE_XI[side]
    assert abs(error) <= CALM_MAX_ABS_ERROR


@pytest.mark.parametrize("side", ["left", "right"])
def test_our_volatility_path_biases_the_tail_index_down(
    results: pd.DataFrame, side: str
) -> None:
    """
    On our 2003-2008 volatility path, the median estimate falls below 0.30.

    Inputs:
        results (pd.DataFrame): the simulation results
        side (str): "left" or "right"

    Returns (None): asserts; fails the test otherwise.
    """
    assert median_xi(results, "our_path", side) < OUR_PATH_MAX_XI


@pytest.mark.parametrize("side", ["left", "right"])
def test_the_crisis_not_the_estimator_thins_the_tail(
    results: pd.DataFrame, side: str
) -> None:
    """
    Jumps of the same distribution give a median xi at least 0.15 lower on our
    2003-2008 volatility path than on the calm path: the thin tail comes from the
    crisis volatility.

    Inputs:
        results (pd.DataFrame): the simulation results
        side (str): "left" or "right"

    Returns (None): asserts; fails the test otherwise.
    """
    gap = median_xi(results, "calm", side) - median_xi(results, "our_path", side)
    assert gap >= MIN_CALM_MINUS_OUR_PATH_XI


@pytest.mark.parametrize("side", ["left", "right"])
def test_on_our_path_most_moves_fitted_are_not_jumps(
    results: pd.DataFrame, side: str
) -> None:
    """
    On our 2003-2008 path the paper's method fits at least 3 moves beyond 0.6% per
    true jump beyond 0.6% (median across replications): ordinary crisis moves
    enter the fit.

    Inputs:
        results (pd.DataFrame): the simulation results
        side (str): "left" or "right"

    Returns (None): asserts; fails the test otherwise.
    """
    keep = (
        (results["run"] == "our_path")
        & (results["method"] == "paper")
        & (results["side"] == side)
    )
    rows = results[keep]
    ratio = (rows["n_fitted"] / rows["n_true_jumps"]).median()
    assert ratio >= MIN_FITTED_PER_TRUE_JUMP
