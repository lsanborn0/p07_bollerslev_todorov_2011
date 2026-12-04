"""Unit tests for the Figure 2 pipeline on simulated data with known answers.

No WRDS data is needed, so these run in GitHub Actions. Following the course
advice, the P tail estimator is tested on simulated jumps with a known tail index.
"""

import numpy as np
import pandas as pd
import pytest
from scipy import stats

from estimate_p_tails import (
    estimate_p_tail_parameters,
    exceedances,
    fit_gpd,
    gpd_scores,
    jump_intensity,
    overnight_share,
    truncation_level,
)
from jump_risk_premia import K, jump_risk_premia, p_integral, p_intensity, q_ratio
from realized_measures import (
    FULL_DAY_INCREMENTS,
    bipower_alpha_bar,
    jump_thresholds,
    time_of_day_factor,
)
from tail_integrals import call_tail_integral, put_tail_integral, tail_integral
from var_forecasts import companion, expected_cv_sums, fit_har_var, har_regressors

RNG_SEED = 32800

## P panel input (built and unit-tested in realized_measures.py / test_realized_measures.py)


def _diffusive_returns(n_days, daily_vol, seed):
    """days x 80 Gaussian 5-minute returns with a U-shaped intraday variance pattern."""
    rng = np.random.default_rng(seed)
    x = np.linspace(-1, 1, FULL_DAY_INCREMENTS)
    pattern = 0.5 + 1.5 * x**2
    sd = daily_vol * np.sqrt(pattern / pattern.mean() / FULL_DAY_INCREMENTS)
    return rng.standard_normal((n_days, FULL_DAY_INCREMENTS)) * sd


def test_threshold_recursion_survives_a_volatility_regime_shift():
    """Regression test: CV must not collapse when volatility jumps threefold (as in 2008).

    Figure 2's P side needs CV and the jump counts from a sample whose last fifth
    is far more volatile than the rest. With TOD estimated as printed in (A10)
    (untruncated denominator), TOD averages ~0.5 and on our data the recursion
    flagged about half of all returns as jumps. The P panel truncates both sums
    (README, Deviations row 4); this checks that the recursion stays sane.
    """
    r = np.vstack([_diffusive_returns(1000, 0.01, 1), _diffusive_returns(250, 0.03, 2)])
    alpha_bar = bipower_alpha_bar(r)
    tod = time_of_day_factor(r, alpha_bar)
    assert tod.mean() == pytest.approx(1.0, abs=0.1)
    alpha, cv = jump_thresholds(r, tod, alpha_bar)
    rv = (r**2).sum(axis=1)
    # Pure Gaussian noise beyond a ~3-sd threshold carries about 3-5% of the variance;
    # the untruncated-denominator TOD gives 19% here.
    jump_share = np.where(np.abs(r) > alpha, r**2, 0).sum() / rv.sum()
    assert jump_share < 0.08, jump_share
    assert cv[-1] > 0.5 * rv[-1]


## P tails


def test_gpd_fit_recovers_known_tail_index():
    xi, sigma = 0.35, 0.002
    u = stats.genpareto.rvs(xi, scale=sigma, size=20000, random_state=RNG_SEED)
    s_hat, xi_hat = fit_gpd(u)
    assert xi_hat == pytest.approx(xi, abs=0.03)
    assert s_hat == pytest.approx(sigma, rel=0.05)
    # The MLE solves the paper's score equations.
    assert np.abs(gpd_scores(u, s_hat, xi_hat).mean(axis=0)).max() < 1e-3 / sigma


def test_exceedances_are_on_the_psi_scale():
    r = np.array([0.01, -0.01, 0.003])
    assert exceedances(r, "right")[0] == pytest.approx(np.exp(0.01) - np.exp(0.006))
    assert exceedances(r, "left")[1] == pytest.approx(np.exp(0.01) - np.exp(0.006))
    assert np.isnan(exceedances(r, "right")[2]) and np.isnan(exceedances(r, "left")[2])
    assert truncation_level("left") - 1 == pytest.approx(truncation_level("right"))


def test_overnight_share_and_count_regression():
    assert overnight_share([2.0], [8.0]) == pytest.approx(0.2)
    rng = np.random.default_rng(RNG_SEED)
    cv = np.exp(rng.normal(0, 0.8, 200001))
    cv = (
        pd.Series(cv).rolling(5, min_periods=1).mean().to_numpy()
    )  # persistent, so CV_{t-1} is a valid instrument
    pi, a, b = 0.2, 0.01, 0.03
    counts = rng.poisson((1 - pi) * a + b * cv[1:])
    a_hat, b_hat = jump_intensity(counts, cv[1:], cv[:-1], pi)
    # Sampling sd with 200,000 days: about 0.0022 for a and 0.0013 for b.
    assert a_hat == pytest.approx(a, abs=0.0075)
    assert b_hat == pytest.approx(b, abs=0.004)


def test_p_intensity_is_per_full_day_including_the_overnight() -> None:
    """
    Eq. (27)-(28): the jump intensity a + b sigma^2 is per full day, while the count
    moment only sees the active part, (1 - pi) a + b CV. With CV the active part's
    variance (1 - pi of the day's), the daily rate is a + b CV / (1 - pi): at the
    sample's mean CV, the observed daily count of moves divided by 1 - pi.

    Returns (None): asserts; fails the test otherwise.
    """
    rng = np.random.default_rng(RNG_SEED)
    cv = pd.Series(np.exp(rng.normal(0, 0.8, 20001))).rolling(5, min_periods=1).mean()
    pi, a, b = 0.3, -0.2, 0.4  # a < 0, as in our 2003-2008 fit
    counts = rng.poisson(np.maximum((1 - pi) * a + b * cv[1:].to_numpy(), 0))
    a_hat, b_hat = jump_intensity(counts, cv[1:].to_numpy(), cv[:-1].to_numpy(), pi)
    p = {("left", "a"): a_hat, ("left", "b"): b_hat, ("both", "pi"): pi}
    rate = p_intensity(p, "left", cv[1:].mean())
    assert rate == pytest.approx(counts.mean() / (1 - pi), rel=1e-9)
    assert p_intensity(p, "left", 2.0) == pytest.approx(a_hat + b_hat * 2.0 / (1 - pi))
    assert p_intensity(p, "left", 0.0) == 0.0  # floored: a < 0 with no volatility


def _simulated_p_data(n_days=6000, seed=RNG_SEED):
    """Daily CV and 5-minute returns whose 0.6% exceedances follow the paper's P model."""
    rng = np.random.default_rng(seed)
    log_cv = np.zeros(n_days)
    for t in range(1, n_days):
        log_cv[t] = 0.97 * log_cv[t - 1] + 0.2 * rng.standard_normal()
    cv = 0.8 * np.exp(log_cv - log_cv.mean())  # percent^2
    truth = {"left": (0.0025, 0.30, 0.01, 0.04), "right": (0.0020, 0.25, 0.005, 0.03)}
    pi = 0.2
    dates = pd.bdate_range("2004-01-01", periods=n_days)
    rows = []
    for side, (sigma, xi, a, b) in truth.items():
        counts = rng.poisson((1 - pi) * a + b * cv)
        for t in np.nonzero(counts)[0]:
            u = stats.genpareto.rvs(xi, scale=sigma, size=counts[t], random_state=rng)
            r = np.log(u + np.exp(0.006)) * (1 if side == "right" else -1)
            rows += [(dates[t], x) for x in r]
    returns = pd.DataFrame(rows, columns=["date", "r"])
    rv = cv / 1e4 / 0.9
    r_on_sq = rv * pi / (1 - pi) * rng.exponential(1, n_days)
    daily = pd.DataFrame({"date": dates, "cv": cv / 1e4, "rv": rv, "r_on_sq": r_on_sq})
    return daily, returns, truth, pi


def test_p_tail_gmm_recovers_simulated_parameters():
    daily, returns, truth, pi = _simulated_p_data()
    est = estimate_p_tail_parameters(
        daily, returns, "2004-01-01", "2030-01-01", lags=10
    )
    t = est.set_index(["side", "parameter"])
    for side, (sigma, xi, a, b) in truth.items():
        for name, value in zip(["sigma", "xi", "a", "b"], [sigma, xi, a, b]):
            row = t.loc[(side, name)]
            assert abs(row["estimate"] - value) <= 3.5 * row["std_error"], (
                side,
                name,
                row.to_dict(),
            )
    assert t.loc[("both", "pi"), "estimate"] == pytest.approx(pi, rel=0.05)


## VAR(22)


def test_har_var_recovers_coefficients_and_companion_matches_one_step():
    rng = np.random.default_rng(RNG_SEED)
    n = 4
    coef = {
        "A0": np.array([0.1, 0.02, 0.03, 0.05]),
        "A1": np.diag([0.4, 0.1, 0.1, 0.2]) + 0.05,
        "A5": np.diag([0.2, 0.05, 0.05, 0.1]),
        "A22": np.diag([0.25, 0.05, 0.05, 0.1]),
    }
    c, f = companion(coef)
    assert np.max(np.abs(np.linalg.eigvals(f))) < 1  # stationary
    x = np.zeros((40000, n))
    x[:22] = 0.5
    for t in range(22, len(x)):
        z = x[t - 22 : t][::-1].ravel()
        x[t] = (c + f @ z)[:n] + 0.05 * rng.standard_normal(n)
    fit = fit_har_var(x)
    for block in ["A1", "A5", "A22"]:
        assert fit["coef"][block] == pytest.approx(
            coef[block], abs=4 * fit["se"][block].max()
        )
    # The companion form gives the same one-step forecast as the regression equation.
    z = har_regressors(x[-23:])[-1]
    one_step = (
        coef["A0"] + coef["A1"] @ z[1:5] + coef["A5"] @ z[5:9] + coef["A22"] @ z[9:13]
    )
    h = np.full(len(x), np.nan)
    h[-2] = 1
    sums = expected_cv_sums(x, coef, h)
    assert sums[-2] == pytest.approx(one_step[0])


def test_expected_cv_converges_to_the_unconditional_mean():
    coef = {"A0": np.array([0.2, 0, 0, 0]), "A1": np.diag([0.5, 0, 0, 0]),
            "A5": np.zeros((4, 4)), "A22": np.zeros((4, 4))}  # fmt: skip
    x = np.zeros((30, 4))
    h = np.full(30, np.nan)
    h[-1] = 2000
    mean = 0.2 / (1 - 0.5)
    assert expected_cv_sums(x, coef, h)[-1] / 2000 == pytest.approx(mean, rel=1e-3)


## Risk premia


def test_q_part_equals_rate_times_tail_integral():
    """If RT^Q equals its GPD model value, the Q part is rate * int_{x>k} f(x) nu(x) dx."""
    xi, sigma, rate = 0.08, 0.024, 0.55
    rt = rate * float(call_tail_integral(1.1, xi, sigma))
    expected = rate * tail_integral(np.square, "right", K["right"], xi, sigma)
    assert rt * q_ratio("vrp", "right", xi, sigma) == pytest.approx(expected, rel=1e-10)
    xi, sigma, rate = 0.26, 0.05, 0.99
    lt = rate * float(put_tail_integral(0.9, xi, sigma))
    expected = rate * tail_integral(np.expm1, "left", K["left"], xi, sigma)
    assert lt * q_ratio("erp", "left", xi, sigma) == pytest.approx(expected, rel=1e-10)


def test_premia_signs_and_options_only_version():
    options = pd.DataFrame(
        {"date": pd.bdate_range("2005-01-03", periods=30), "RT": 0.01, "LT": 0.05}
    )
    ecv = pd.DataFrame({"date": options["date"], "expected_cv_avg": 1.0})
    p = {(s, n): v for s in ("left", "right") for n, v in
         [("sigma", 0.002), ("xi", 0.3), ("a", 0.005), ("b", 0.03)]}  # fmt: skip
    p[("both", "pi")] = 0.2
    q = {
        ("left", "xi"): 0.26,
        ("left", "sigma"): 0.05,
        ("right", "xi"): 0.08,
        ("right", "sigma"): 0.024,
    }
    df = jump_risk_premia(options, ecv, p, q)
    assert (df["erp_left"] > 0).all() and (df["erp_right"] < 0).all()
    assert (df["vrp"] < 0).all()
    assert df["erp"].iloc[0] == pytest.approx(
        df["erp_options_only"].iloc[0]
        + df["erp_p_left"].iloc[0]
        + df["erp_p_right"].iloc[0]
    )
    assert (
        df["erp_ma22"].iloc[:21].isna().all() and df["erp_ma22"].iloc[21:].notna().all()
    )
    # The P part uses the 0.6% truncation of Table 6.
    assert df["vrp_p_left"].iloc[0] == pytest.approx(
        252 * (0.005 + 0.03 / (1 - 0.2)) * p_integral("vrp", "left", 0.3, 0.002)
    )
