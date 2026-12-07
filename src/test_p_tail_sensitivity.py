"""
Unit tests for the sensitivity of the P tail estimates to the window and the
truncation level (p_tail_sensitivity.py), and for the jump-conditioned variant
of the estimation panel it relies on (estimate_p_tails.estimation_panel).

Everything runs on small synthetic inputs, so these run in CI.
"""

import numpy as np
import pandas as pd
import pytest

from estimate_p_tails import estimate_p_tail_parameters, estimation_panel
from p_tail_sensitivity import (
    gpd_share,
    sensitivity_grid,
)
from tail_integrals import gpd_survival, psi


def tiny_panel() -> tuple[pd.DataFrame, pd.DataFrame]:
    """
    Three days; on days 2 and 3 some 5-minute moves exceed 0.6%.

    Day 2: +0.8% (its jump threshold alpha is 1%, so not a jump), +0.9% (alpha
    0.5%, a jump) and -0.7% (alpha 0.5%, a jump). Day 3: -0.8% (alpha 1%, not a jump).

    Returns (tuple[pd.DataFrame, pd.DataFrame]): the daily table (date, cv, rv,
    r_on_sq; decimal) and the increments (date, r, alpha).
    """
    dates = pd.to_datetime(["2005-03-01", "2005-03-02", "2005-03-03"])
    daily = pd.DataFrame(
        {"date": dates, "cv": 1e-4, "rv": 1.2e-4, "r_on_sq": [None, 3e-5, 3e-5]}
    )
    increments = pd.DataFrame(
        {
            "date": dates[[0, 1, 1, 1, 1, 2, 2]],
            "r": [0.001, 0.008, 0.009, -0.007, 0.001, -0.008, 0.002],
            "alpha": [0.005, 0.010, 0.005, 0.005, 0.005, 0.010, 0.005],
        }
    )
    return daily, increments


def test_jump_conditioned_panel_keeps_only_moves_beyond_their_jump_threshold() -> None:
    """
    The paper's method counts every move beyond 0.6%; the variant only those also
    beyond alpha_{t,i}.

    Returns (None): asserts; fails the test otherwise.
    """
    daily, increments = tiny_panel()
    paper, paper_exceed = estimation_panel(
        daily, increments, "2005-01-01", "2005-12-31"
    )
    variant, variant_exceed = estimation_panel(
        daily, increments, "2005-01-01", "2005-12-31", jump_conditioned=True
    )
    assert paper["n_right"].tolist() == [2, 0]
    assert paper["n_left"].tolist() == [1, 1]
    assert variant["n_right"].tolist() == [1, 0]
    assert variant["n_left"].tolist() == [1, 0]
    assert len(variant_exceed["right"]) == 1 and len(paper_exceed["right"]) == 2


def test_a_window_keeps_its_first_day_when_the_day_before_is_in_the_panel() -> None:
    """
    A window that starts after the panel does (e.g. Jan 2009 on the joined panel)
    keeps its first day, with CV_{t-1} from the day before the window; only the
    panel's very first day, which has no previous day, is dropped.

    Returns (None): asserts; fails the test otherwise.
    """
    daily, increments = tiny_panel()
    daily = daily.assign(cv=[1e-4, 2e-4, 3e-4])
    panel, _ = estimation_panel(daily, increments, "2005-03-02", "2005-12-31")
    assert panel.index.tolist() == list(pd.to_datetime(["2005-03-02", "2005-03-03"]))
    assert panel["cv_lag"].tolist() == pytest.approx([1.0, 2.0])
    whole, _ = estimation_panel(daily, increments, "2005-01-01", "2005-12-31")
    assert whole.index.min() == pd.Timestamp("2005-03-02")


def simulated_panel(
    n_days: int = 1500, seed: int = 7
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """
    Daily CV and 5-minute moves beyond 0.4% with GPD sizes; every fourth move sits
    inside its jump threshold (alpha = 100%), the rest beyond it (alpha = 0).

    Inputs:
        n_days (int): trading days
        seed (int): random seed

    Returns (tuple[pd.DataFrame, pd.DataFrame]): daily (date, cv, rv, r_on_sq;
    decimal) and increments (date, r, alpha).
    """
    rng = np.random.default_rng(seed)
    dates = pd.bdate_range("2004-01-01", periods=n_days)
    cv = 1e-4 * np.exp(0.3 * rng.standard_normal(n_days))
    rows = []
    for sign in (1, -1):
        counts = rng.poisson(0.05 + 0.05 * cv * 1e4)
        for t in np.nonzero(counts)[0]:
            excess = 0.002 / 0.3 * ((1 - rng.uniform(size=counts[t])) ** -0.3 - 1)
            rows += [(dates[t], sign * (0.004 + x)) for x in excess]
    increments = pd.DataFrame(rows, columns=["date", "r"])
    increments["alpha"] = np.where(np.arange(len(increments)) % 4 == 0, 1.0, 0.0)
    daily = pd.DataFrame({"date": dates, "cv": cv, "rv": cv * 1.2, "r_on_sq": cv * 0.3})
    return daily, increments


WINDOWS = pd.DataFrame(
    {
        "window": ["All", "Last 100 days"],
        "start": pd.to_datetime(["2004-01-01", "2009-08-01"]),
        "end": pd.to_datetime(["2009-12-31", "2009-12-31"]),
    }
)


def test_grid_fits_each_window_threshold_and_method() -> None:
    """
    One row per window, truncation level and method. Counts fall as the level
    rises, cells with too few moves are left empty, and the paper's method at
    0.6% equals the direct estimate.

    Returns (None): asserts; fails the test otherwise.
    """
    daily, increments = simulated_panel()
    moves = [0.005, 0.006, 0.008]
    grid = sensitivity_grid(daily, increments, WINDOWS, moves, standard_errors=False)
    assert len(grid) == 2 * 3 * 2  # windows x levels x methods
    full = grid[(grid["window"] == "All") & (grid["method"] == "paper")]
    assert full["n_left"].is_monotonic_decreasing
    variant = grid[(grid["window"] == "All") & (grid["method"] == "jump_conditioned")]
    assert (variant["n_right"].to_numpy() < full["n_right"].to_numpy()).all()
    short = grid[grid["window"] == "Last 100 days"]
    assert short["xi_left"].isna().all()  # too few moves to fit a tail
    direct = estimate_p_tail_parameters(
        daily, increments, "2004-01-01", "2009-12-31", standard_errors=False
    ).set_index(["side", "parameter"])["estimate"]
    at_06 = full.set_index("move").loc[0.006]
    assert at_06["xi_left"] == pytest.approx(direct[("left", "xi")])
    assert at_06["xi_right"] == pytest.approx(direct[("right", "xi")])


def test_intensity_beyond_10_percent_is_the_yearly_rate_times_the_gpd_share() -> None:
    """
    The yearly intensity of falls beyond 10% is 252 (a + b mean CV / (1 - pi)),
    the full-day rate, times the fitted GPD's share of jumps beyond a 10% fall.

    Returns (None): asserts; fails the test otherwise.
    """
    daily, increments = simulated_panel()
    grid = sensitivity_grid(
        daily, increments, WINDOWS.iloc[:1], [0.006], standard_errors=False
    )
    row = grid[grid["method"] == "paper"].iloc[0]
    est = estimate_p_tail_parameters(
        daily, increments, "2004-01-01", "2009-12-31", standard_errors=False
    )
    p = est.set_index(["side", "parameter"])["estimate"]
    full_day_cv = est.attrs["mean_cv"] / (1 - p[("both", "pi")])
    rate = 252 * (p[("left", "a")] + p[("left", "b")] * full_day_cv)
    xi, sigma = p[("left", "xi")], p[("left", "sigma")]
    share = (1 + xi * (psi(0.10, "left") - np.exp(0.006)) / sigma) ** (-1 / xi)
    expected = rate * share
    assert row["intensity_left_10"] == pytest.approx(expected)


def test_gpd_share_handles_thin_and_bounded_tails() -> None:
    """
    For 0 < xi < 1 the share equals tail_integrals.gpd_survival; xi = 0 is the
    exponential; for xi < 0 the share is 0 beyond the end point sigma / |xi|.

    Returns (None): asserts; fails the test otherwise.
    """
    assert gpd_share(0.01, 0.3, 0.002) == pytest.approx(
        float(gpd_survival(0.01, 0.0, 0.3, 0.002))
    )
    assert gpd_share(0.004, 0.0, 0.002) == pytest.approx(np.exp(-2))
    assert gpd_share(0.001, -0.5, 0.002) == pytest.approx(0.75**2)  # (1 - 0.25)^2
    assert gpd_share(0.005, -0.5, 0.002) == 0.0  # beyond the end point 0.004


