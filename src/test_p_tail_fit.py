"""
Unit tests for the P tail fit handed to Table 1 (jump_intensities.py, on the
table1 branch): one row per tail and parameter (xi, sigma, rate), the truncation
level tr, and the covariance of (xi, sigma, rate) as columns cov_xi, cov_sigma,
cov_rate, which Table 1 needs for its delta-method standard errors.

Everything runs on small synthetic inputs, so these run in CI.
"""

import numpy as np
import pytest

from estimate_p_tails import estimate_p_tail_parameters, truncation_level
from jump_risk_premia import TRADING_DAYS as TRADING_DAYS_PER_YEAR
from p_tail_fit import p_tail_fit
from test_p_tail_standard_errors import bunched_panel

FIT_PARAMETERS = ["xi", "sigma", "rate"]  # jump_intensities.PARAMETERS


def test_fit_for_table1_has_each_tails_xi_sigma_full_day_rate_and_covariance() -> None:
    """
    Per tail: xi and sigma as estimated; rate, the yearly rate of moves beyond tr
    over full days, 252 (a + b mean CV / (1 - pi)), which equals 252 times the
    observed daily count / (1 - pi); tr on the psi scale; and a symmetric,
    positive semi-definite covariance whose xi and sigma entries are the GMM's,
    and whose rate entries follow from (a, b, pi) by the delta method.

    Returns (None): asserts; fails the test otherwise.
    """
    daily, returns = bunched_panel(0)
    est = estimate_p_tail_parameters(daily, returns, "2004-01-01", "2030-01-01")
    fit = p_tail_fit(est)
    table = est.set_index(["side", "parameter"])
    names = list(zip(est["side"], est["parameter"]))
    cov_all = est.attrs["covariance"]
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
        block = [
            names.index((side, "a")),
            names.index((side, "b")),
            names.index(("both", "pi")),
        ]
        g = TRADING_DAYS_PER_YEAR * np.array(
            [1, mean_cv / (1 - pi), b * mean_cv / (1 - pi) ** 2]
        )
        expected = g @ cov_all[np.ix_(block, block)] @ g
        assert rows.loc["rate", "cov_rate"] == pytest.approx(expected)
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
    daily, returns = bunched_panel(0)
    est = estimate_p_tail_parameters(daily, returns, "2004-01-01", "2030-01-01")
    est.loc[(est["side"] == "left") & (est["parameter"] == "a"), "estimate"] = -100.0
    rows = p_tail_fit(est).set_index(["side", "parameter"])
    assert rows.loc[("left", "rate"), "estimate"] == 0
    assert (rows.loc[("left", "rate"), ["cov_xi", "cov_sigma", "cov_rate"]] == 0).all()
    assert (rows.loc["left"]["cov_rate"] == 0).all()
    assert rows.loc[("right", "rate"), "cov_rate"] > 0
