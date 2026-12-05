"""
Unit tests for the P tail fit handed to Table 1 (jump_intensities.py, on the
table1 branch): one row per tail and parameter (xi, sigma, rate), the truncation
level tr, and the covariance of (xi, sigma, rate) as columns cov_xi, cov_sigma,
cov_rate, which Table 1 needs for its delta-method standard errors.

Everything runs on small synthetic inputs, so these run in CI.
"""

import numpy as np
import pandas as pd
import pytest

from estimate_p_tails import (
    estimate_p_tail_parameters,
    estimation_panel,
    truncation_level,
)
from estimate_q_tails import long_run_covariance
from jump_risk_premia import TRADING_DAYS as TRADING_DAYS_PER_YEAR
from p_tail_fit import p_tail_fit
from test_p_tail_standard_errors import bunched_panel

FIT_PARAMETERS = ["xi", "sigma", "rate"]  # jump_intensities.PARAMETERS
START, END = "2004-01-01", "2030-01-01"


def noisy_overnight_panel(seed: int) -> tuple[pd.DataFrame, pd.DataFrame]:
    """
    The bunched panel with noise in the squared overnight returns, so the overnight
    share pi is estimated with error (in bunched_panel, r_on_sq is exactly 0.25 rv).

    Inputs:
        seed (int): seed of the random number generator

    Returns (tuple[pd.DataFrame, pd.DataFrame]): daily and returns, as bunched_panel.
    """
    daily, returns = bunched_panel(seed)
    noise = np.random.default_rng(seed).exponential(size=len(daily))
    return daily.assign(r_on_sq=daily["r_on_sq"] * noise), returns


def direct_rate_variance(
    daily: pd.DataFrame, returns: pd.DataFrame, side: str, lags: int
) -> float:
    """
    The variance of rate = 252 mean(N) / (1 - pi), with pi = mean(overnight^2) /
    (mean(overnight^2) + mean(RV)), by the delta method on the three daily means
    and their HAC (Parzen) long-run covariance.

    Inputs:
        daily (pd.DataFrame): the P panel's daily table
        returns (pd.DataFrame): the 5-minute returns
        side (str): "left" or "right"
        lags (int): HAC lags

    Returns (float): the variance of the yearly rate.
    """
    panel, _ = estimation_panel(daily, returns, START, END)
    x = panel[[f"n_{side}", "overnight_sq", "rv"]].to_numpy(float)
    n, o, r = x.mean(axis=0)
    g = TRADING_DAYS_PER_YEAR * np.array([(o + r) / r, n / r, -n * o / r**2])
    return float(g @ long_run_covariance(x, lags) @ g / len(x))


def test_fit_for_table1_has_each_tails_xi_sigma_full_day_rate_and_covariance() -> None:
    """
    Per tail: xi and sigma as estimated; rate, the yearly rate of moves beyond tr
    over full days, 252 (a + b mean CV / (1 - pi)), which equals 252 times the
    observed daily count / (1 - pi); tr on the psi scale; and a symmetric,
    positive semi-definite covariance whose xi and sigma entries are the GMM's.
    The rate's variance includes the sampling error of mean CV and of pi: it is
    that of 252 mean(N) / (1 - pi) computed directly.

    Returns (None): asserts; fails the test otherwise.
    """
    daily, returns = noisy_overnight_panel(0)
    est = estimate_p_tail_parameters(daily, returns, START, END)
    fit = p_tail_fit(est)
    table = est.set_index(["side", "parameter"])
    pi = table.loc[("both", "pi"), "estimate"]
    mean_cv = est.attrs["mean_cv"]
    assert set(fit.columns) >= {"side", "parameter", "estimate", "tr"} | {
        f"cov_{p}" for p in FIT_PARAMETERS
    }
    for side in ("left", "right"):
        rows = fit[fit["side"] == side].set_index("parameter").loc[FIT_PARAMETERS]
        assert (rows["tr"] == truncation_level(side)).all()
        for p in ("xi", "sigma"):
            assert rows.loc[p, "estimate"] == table.loc[(side, p), "estimate"]
            assert rows.loc[p, f"cov_{p}"] == pytest.approx(
                table.loc[(side, p), "std_error"] ** 2
            )
        n_days, n_moves = est.attrs["n_days"], est.attrs[f"n_exceed_{side}"]
        observed = TRADING_DAYS_PER_YEAR * n_moves / n_days / (1 - pi)
        assert rows.loc["rate", "estimate"] == pytest.approx(observed, rel=1e-6)
        a, b = table.loc[(side, "a"), "estimate"], table.loc[(side, "b"), "estimate"]
        assert rows.loc["rate", "estimate"] == pytest.approx(
            TRADING_DAYS_PER_YEAR * (a + b * mean_cv / (1 - pi))
        )
        expected = direct_rate_variance(daily, returns, side, est.attrs["hac_lags"])
        assert rows.loc["rate", "cov_rate"] == pytest.approx(expected, rel=1e-4)
        cov = rows[[f"cov_{p}" for p in FIT_PARAMETERS]].to_numpy()
        assert np.allclose(cov, cov.T)
        assert np.linalg.eigvalsh(cov).min() >= -1e-12 * np.abs(cov).max()


def test_a_rate_floored_at_zero_has_no_variance() -> None:
    """
    If a + b mean CV / (1 - pi) < 0, the rate is floored at zero (as in Figure 2),
    and its row and column of the covariance are zero, so Table 1's standard
    errors describe the rate actually reported.

    Returns (None): asserts; fails the test otherwise.
    """
    daily, returns = noisy_overnight_panel(0)
    est = estimate_p_tail_parameters(daily, returns, START, END)
    est.loc[(est["side"] == "left") & (est["parameter"] == "a"), "estimate"] = -100.0
    rows = p_tail_fit(est).set_index(["side", "parameter"])
    assert rows.loc[("left", "rate"), "estimate"] == 0
    assert (rows.loc[("left", "rate"), ["cov_xi", "cov_sigma", "cov_rate"]] == 0).all()
    assert (rows.loc["left"]["cov_rate"] == 0).all()
    assert rows.loc[("right", "rate"), "cov_rate"] > 0
