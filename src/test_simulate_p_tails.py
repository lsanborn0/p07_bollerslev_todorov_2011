"""
Unit tests for the Monte Carlo of the P tail estimator (simulate_p_tails.py).

Everything runs on simulated data with known parameters, so these run in CI.
"""

import numpy as np
import pandas as pd
import pytest

from estimate_p_tails import TRUNCATION_MOVE, exceedances, fit_gpd
from simulate_p_tails import (
    CALM_DAYS,
    JUMP_FLOOR_MOVE,
    METHODS,
    SIDES,
    fit_tail,
    gpd_jumps,
    run_simulation,
    simulate_returns,
    volatility_paths,
)

NO_JUMPS = {
    side: {"xi": 0.4, "sigma": 0.0017, "a": 0.0, "b": 0.0} for side in ("left", "right")
}


def u_shaped_tod() -> np.ndarray:
    """
    A time-of-day pattern with mean 1: high at the open and close, low at midday.

    Returns (np.ndarray): TOD_i for the 80 increments.
    """
    tod = 1 + 0.5 * np.cos(np.linspace(0, 2 * np.pi, 80))
    return tod / tod.mean()


def test_diffusive_returns_follow_the_volatility_path_and_time_of_day() -> None:
    """
    Without jumps, daily realized variance tracks CV_t and the intraday pattern tracks TOD.

    Returns (None): asserts; fails the test otherwise.
    """
    cv = np.repeat([1e-5, 1e-4], 2000)  # daily variance: calm, then 10x higher
    tod = u_shaped_tod()
    r = simulate_returns(cv, tod, NO_JUMPS, pi=0.2, rng=np.random.default_rng(1))

    assert r.shape == (4000, 80)
    rv = (r**2).sum(axis=1)
    np.testing.assert_allclose(
        [rv[:2000].mean(), rv[2000:].mean()], [1e-5, 1e-4], rtol=0.03
    )
    pattern = (r[2000:] ** 2).mean(axis=0) / (r[2000:] ** 2).mean()
    np.testing.assert_allclose(pattern, tod, rtol=0.15)


def test_jump_counts_follow_the_intensity_and_rise_with_volatility() -> None:
    """
    Jumps beyond 0.6% per day average (1 - pi) a + b CV_t, CV_t in daily percent squared.

    Returns (None): asserts; fails the test otherwise.
    """
    # Volatility low enough that diffusion never moves a jump across the cutoff,
    # with a large b so the volatile days still have visibly more jumps.
    tails = {side: {"xi": 0.4, "sigma": 0.0017, "a": 0.5, "b": 30.0} for side in SIDES}
    cv = np.repeat([1e-8, 1e-6], 20_000)  # 0.0001 and 0.01 percent squared per day
    r = simulate_returns(
        cv, u_shaped_tod(), tails, pi=0.2, rng=np.random.default_rng(2)
    )

    up = (r > TRUNCATION_MOVE).sum(axis=1)
    down = (r < -TRUNCATION_MOVE).sum(axis=1)
    for counts in (up, down):
        calm, volatile = counts[:20_000].mean(), counts[20_000:].mean()
        assert calm == pytest.approx(0.8 * 0.5 + 30 * 0.0001, rel=0.05)
        assert volatile == pytest.approx(0.8 * 0.5 + 30 * 0.01, rel=0.05)


def test_jump_sizes_beyond_the_cutoff_have_the_true_tail_index() -> None:
    """
    With (almost) no diffusion, the GPD fitted to the moves beyond 0.6% recovers xi.

    Returns (None): asserts; fails the test otherwise.
    """
    tails = {
        "left": {"xi": 0.3, "sigma": 0.0017, "a": 1.0, "b": 0.0},
        "right": {"xi": 0.5, "sigma": 0.0017, "a": 1.0, "b": 0.0},
    }
    cv = np.full(10_000, 1e-10)
    r = simulate_returns(
        cv, u_shaped_tod(), tails, pi=0.0, rng=np.random.default_rng(3)
    )

    for side in SIDES:
        _, xi = fit_gpd(exceedances(r.ravel(), side))
        assert xi == pytest.approx(tails[side]["xi"], abs=0.05)


def test_jumps_start_below_the_cutoff_with_the_same_tail_beyond_it() -> None:
    """
    Jumps are drawn from the floor (0.5%) up, not only beyond the 0.6% cutoff, so
    that diffusion can carry a jump across the cutoff in both directions. Beyond
    0.6% they keep the given tail: the same rate a per day and the same xi.

    One tail jumps per run, so no two jumps in one bar can offset each other.

    Returns (None): asserts; fails the test otherwise.
    """
    for sign, side in ((1, "right"), (-1, "left")):
        tails = {
            s: {"xi": 0.4, "sigma": 0.0017, "a": 1.0 if s == side else 0.0, "b": 0.0}
            for s in SIDES
        }
        r = simulate_returns(
            np.full(20_000, 1e-4),
            u_shaped_tod(),
            tails,
            pi=0.0,
            rng=np.random.default_rng(8),
            diffusion=False,
        )
        moves = sign * r[sign * r > 0]
        assert moves.min() > JUMP_FLOOR_MOVE
        assert (moves < TRUNCATION_MOVE).mean() > 0.2  # jumps between 0.5% and 0.6%
        beyond = (sign * r > TRUNCATION_MOVE).sum(axis=1)
        assert beyond.mean() == pytest.approx(1.0, rel=0.03)
        _, xi = fit_gpd(exceedances(r.ravel(), side))
        assert xi == pytest.approx(0.4, abs=0.04)


def test_jump_conditioned_fit_drops_moves_inside_the_jump_threshold() -> None:
    """
    The paper's method fits every move beyond 0.6%; the variant only those beyond alpha.

    Half the moves are GPD jumps (true xi 0.4) where alpha is 0.5%; the other half
    are 0.7% ordinary moves where alpha is 1%, so only the variant leaves them out.

    Returns (None): asserts; fails the test otherwise.
    """
    rng = np.random.default_rng(4)
    jumps = gpd_jumps(5_000, "right", 0.4, 0.0017, rng)
    ordinary = rng.normal(0.007, 0.0002, 5_000)
    r = np.concatenate([jumps, ordinary]).reshape(-1, 80)
    alpha = np.concatenate([np.full(5_000, 0.005), np.full(5_000, 0.01)]).reshape(
        -1, 80
    )

    xi_paper, n_paper = fit_tail(r, "right")
    xi_jumps, n_jumps = fit_tail(r, "right", alpha=alpha)

    assert n_paper == 10_000
    assert n_jumps == 5_000
    assert xi_jumps == pytest.approx(0.4, abs=0.06)
    assert xi_paper < xi_jumps


def test_simulation_runs_our_threshold_pipeline_and_is_reproducible() -> None:
    """
    run_simulation re-estimates alpha_{t,i} on each simulated sample, fits both
    methods on both tails, returns one row per estimate, and repeats with its seed.
    Each row also has the expected number of true jumps beyond 0.6% on the path,
    sum_t (1 - pi) a + b CV_t, to compare with the moves fitted.

    Returns (None): asserts; fails the test otherwise.
    """
    tails = {side: {"xi": 0.4, "sigma": 0.0017, "a": 2.0, "b": 0.0} for side in SIDES}
    paths = {"calm": np.full(2_000, 2e-5)}  # 5-minute moves of ~0.05%: none reach 0.6%
    kwargs = {
        "tod": u_shaped_tod(),
        "tails": tails,
        "pi": 0.2,
        "n_replications": 2,
        "seed": 5,
    }

    results = run_simulation(paths, **kwargs)

    assert list(results.columns) == [
        "run", "method", "side", "replication", "xi", "n_fitted", "n_true_jumps"
    ]  # fmt: skip
    assert results["n_true_jumps"].to_numpy() == pytest.approx(0.8 * 2.0 * 2_000)
    assert len(results) == 1 * 2 * 2 * 2  # runs x methods x sides x replications
    assert set(results["method"]) == {"paper", "jump_conditioned"}
    pd.testing.assert_frame_equal(results, run_simulation(paths, **kwargs))
    paper = results[results["method"] == "paper"]
    assert (paper["xi"] - 0.4).abs().max() <= 0.15
    assert paper["n_fitted"].to_numpy() == pytest.approx(3_200, rel=0.05)


def test_calm_path_repeats_only_the_days_before_july_2007() -> None:
    """
    The calm path tiles the pre-July-2007 CV to at least CALM_DAYS; our path is every day.

    Returns (None): asserts; fails the test otherwise.
    """
    dates = pd.bdate_range("2007-06-25", "2007-07-06")  # 5 days before July, 5 after
    daily = pd.DataFrame(
        {"date": dates, "cv": np.r_[np.full(5, 1e-5), np.full(5, 9e-5)]}
    )

    paths = volatility_paths(daily)

    assert len(paths["calm"]) >= CALM_DAYS
    assert np.all(paths["calm"] == 1e-5)
    np.testing.assert_array_equal(paths["our_path"], daily["cv"].to_numpy())


def test_switching_diffusion_off_leaves_only_the_jumps() -> None:
    """
    With diffusion off, every return is zero except where a jump landed.

    Only the right tail jumps, so no two jumps in one bar can offset each other.

    Returns (None): asserts; fails the test otherwise.
    """
    tails = {
        "left": {"xi": 0.4, "sigma": 0.0017, "a": 0.0, "b": 0.0},
        "right": {"xi": 0.4, "sigma": 0.0017, "a": 0.5, "b": 0.0},
    }
    r = simulate_returns(
        np.full(1_000, 1e-4),
        u_shaped_tod(),
        tails,
        pi=0.2,
        rng=np.random.default_rng(6),
        diffusion=False,
    )
    moved = r != 0
    assert moved.sum() > 300  # about 0.4 jumps beyond 0.6% a day, more beyond the floor
    assert np.all(r[moved] > JUMP_FLOOR_MOVE)


def test_runs_without_diffusion_fit_only_the_papers_method() -> None:
    """
    A run listed in diffusion_off simulates jumps only and is fitted by the paper's
    method alone (with no diffusion there are no jump thresholds to condition on).

    Returns (None): asserts; fails the test otherwise.
    """
    tails = {side: {"xi": 0.4, "sigma": 0.0017, "a": 2.0, "b": 0.0} for side in SIDES}
    paths = {"calm": np.full(2_000, 2e-5), "calm_no_diffusion": np.full(2_000, 2e-5)}

    results = run_simulation(
        paths,
        tod=u_shaped_tod(),
        tails=tails,
        pi=0.2,
        n_replications=1,
        seed=7,
        diffusion_off=("calm_no_diffusion",),
    )

    no_diffusion = results[results["run"] == "calm_no_diffusion"]
    assert set(no_diffusion["method"]) == {"paper"}
    assert len(no_diffusion) == 2  # one per side
    assert set(results.loc[results["run"] == "calm", "method"]) == set(METHODS)
