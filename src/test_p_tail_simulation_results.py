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

# Results of the first run (2026-12-04, 50 replications, seed 32800), recorded
# without changing any tolerance; the xfail marker below was added after that run.
# 2 of 4 tests passed.
# - Calm path: median xi 0.221 (left) and 0.278 (right), errors -0.166 and -0.158.
#   Not a simulation bug: with diffusion switched off the same jumps give 0.403
#   and 0.376 (pure GPD draws of the same size: about 0.37 / 0.41), so most of the
#   bias is ordinary diffusive noise (5-minute sd ~0.06%) blurring jumps that sit
#   just past the cutoff (the paper's GPD scale is ~0.17%). Our premise that the
#   estimator works in calm times was wrong. The "calm_no_diffusion" run was added
#   to the simulation afterwards to show this; it is reported, not tested.
# - Our path: median xi 0.098 (left) and 0.117 (right), below 0.30 as predicted
#   (our data give 0.118 and 0.197).
# strict=True makes the test fail if it starts passing; raises=AssertionError
# keeps any other error a real failure.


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


@pytest.mark.xfail(
    strict=True,
    raises=AssertionError,
    reason="diffusive noise biases the tail index down even in calm times",
)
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
