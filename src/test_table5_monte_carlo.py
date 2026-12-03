"""Tests for the Table V Monte Carlo (``table5_monte_carlo``).

The inputs are synthetic, so the checks are of three kinds:

* exactness: the pricing and the true tail measures against closed forms and
  against the numbers printed in the paper;
* internal consistency: no-arbitrage identities, an independent brute-force
  simulation, a numerical ODE solution;
* plausibility: the signs and sizes the paper's argument implies.

Tolerances for the paper comparison of Models B-D are not tight on purpose. The
variance path is very persistent (a 5,000-day sample has on the order of 100
independent observations), so medians move with the seed. The tolerances are
three standard deviations across 20 other seeds (seeds 1-20, not 32800), measured
after the first run: 0.0016 (LT median), 0.0009 (RT median), 0.0006 (LT MAD) and
0.0004 (RT MAD). They were not fixed before the first look at the table.
"""

import dataclasses

import numpy as np
import pytest
from scipy import integrate

import table5_monte_carlo as t

A, B, C, D = (t.MODELS[k] for k in "ABCD")

########################################################
## Model A: exact against the paper
########################################################


def test_model_a_closed_form_reproduces_the_papers_medians():
    lt = t.merton_forward_price(0.9, t.TAU, "P")[0] / t.TAU
    rt = t.merton_forward_price(1.1, t.TAU, "C")[0] / t.TAU
    assert round(lt, 4) == 0.0496
    assert round(rt, 4) == 0.0238


def test_calendar_time_maturity_does_not_reproduce_the_paper():
    # Documents why the maturity is 15/252: with 15/365 the medians are 0.0492 / 0.0223.
    rt = t.merton_forward_price(1.1, 15 / 365, "C")[0] / (15 / 365)
    assert abs(rt - 0.0238) > 5e-4


@pytest.mark.parametrize("name", "ABCD")
def test_true_tail_measures_match_the_paper(name):
    lt, rt = t.true_tail_measures(t.MODELS[name])
    paper = t.PAPER_TABLE_V.loc[name]
    assert lt == pytest.approx(paper.lt_true, abs=2e-4)
    assert rt == pytest.approx(paper.rt_true, abs=2e-4)


def test_true_tail_of_model_a_is_the_jump_integral_not_the_price():
    # Closed form: lambda * E[(0.9 - e^J)^+], J ~ N(-5%, 13%^2).
    lam, mu, s = 2.0, -0.05, 0.13
    x = np.linspace(-1.5, 1.5, 400001)
    f = lam * np.exp(-0.5 * ((x - mu) / s) ** 2) / (s * np.sqrt(2 * np.pi))
    lt = np.trapezoid(np.maximum(0.9 - np.exp(x), 0) * f, x)
    assert t.true_tail_measures(A)[0] == pytest.approx(lt, abs=1e-8)


########################################################
## The characteristic function and the Fourier prices
########################################################


@pytest.mark.parametrize("name", "ABCD")
def test_forward_is_a_martingale_under_q(name):
    cf = t.log_forward_cf(t.MODELS[name], -1j, np.array([[0.03]]), t.TAU)
    assert cf == pytest.approx(1.0, abs=1e-10)


@pytest.mark.parametrize("name", "CD")
def test_tempered_stable_psi_matches_numerical_integration(name):
    jumps = t.MODELS[name].jumps
    u = 7.3  # a real frequency; the integrand is (e^{iux} - 1) nu(x)
    re = lambda x: np.real(np.exp(1j * u * x) - 1) * jumps.density(x)
    im = lambda x: np.imag(np.exp(1j * u * x) - 1) * jumps.density(x)
    total = 0j
    for lo, hi in [(-60.0, 0.0), (0.0, 60.0)]:
        total += (
            integrate.quad(re, lo, hi, limit=400)[0]
            + 1j * integrate.quad(im, lo, hi, limit=400)[0]
        )
    assert jumps.psi(u) == pytest.approx(total, rel=1e-6)


def test_fourier_prices_match_the_merton_closed_form():
    strikes = np.array([0.85, 0.9, 1.0, 1.1, 1.15])
    fourier = t.fourier_call_prices(A, strikes, [A.sigma**2])[0]
    exact = t.merton_forward_price(strikes, t.TAU, "C")
    assert fourier == pytest.approx(exact, abs=1e-9)


def test_model_b_without_variance_noise_collapses_to_model_a():
    # eta -> 0 with sigma^2 = theta_q gives constant variance 0.14^2, and the jump
    # intensity lambda_q * theta_q = 2: exactly Model A.
    b0 = dataclasses.replace(B, eta=1e-4)
    strikes = np.array([0.9, 1.0, 1.1])
    fourier = t.fourier_call_prices(b0, strikes, [0.14**2])[0]
    assert fourier == pytest.approx(
        t.merton_forward_price(strikes, t.TAU, "C"), abs=1e-7
    )


@pytest.mark.parametrize("name", "BCD")
def test_closed_form_riccati_solution_matches_numerical_ode(name):
    from scipy.integrate import solve_ivp

    m = t.MODELS[name]
    u = 3.0 - 0.5j  # a point on the line used by the Lewis formula
    c = -1j * u * (0.5 + m.jumps.kbar) - 0.5 * u**2 + m.jumps.psi(u)

    def rhs(_, y):  # y = [Re B, Im B]; dB/dtau = eta^2 B^2 / 2 - kappa B + c
        b = y[0] + 1j * y[1]
        db = 0.5 * m.eta**2 * b**2 - m.kappa_q * b + c
        return [db.real, db.imag]

    sol = solve_ivp(rhs, [0, t.TAU], [0, 0], rtol=1e-12, atol=1e-14)
    b_num = sol.y[0, -1] + 1j * sol.y[1, -1]
    ratio = t.log_forward_cf(m, u, np.array([[1.0]]), t.TAU) / t.log_forward_cf(
        m, u, np.array([[0.0]]), t.TAU
    )
    assert ratio.item() == pytest.approx(np.exp(b_num), rel=1e-9)


@pytest.mark.parametrize("name", "BCD")
def test_call_prices_are_arbitrage_free(name):
    strikes = np.linspace(0.8, 1.2, 33)
    price = t.fourier_call_prices(t.MODELS[name], strikes, [0.0169, 0.03])
    intrinsic = np.maximum(1 - strikes, 0)
    assert (price >= intrinsic - 1e-9).all()
    assert (np.diff(price, axis=1) < 0).all()  # decreasing in strike
    assert (np.diff(price, 2, axis=1) > -1e-9).all()  # convex in strike
    assert (price[1] > price[0] + 1e-6).all()  # more variance, more value


def test_put_prices_by_parity_are_positive_and_increasing_in_strike():
    puts, calls = t.otm_forward_prices(B, np.array([0.0169]))
    assert (puts > 0).all() and (calls > 0).all()
    assert (np.diff(puts, axis=1) > 0).all()
    assert (np.diff(calls, axis=1) < 0).all()


def test_fourier_price_agrees_with_a_brute_force_simulation_of_model_b():
    rng = np.random.default_rng(12345)
    n, steps, v0 = 300_000, 120, 0.02
    dt = t.TAU / steps
    v = np.full(n, v0)
    x = np.zeros(n)
    lam = B.jumps.intensity
    kbar = B.jumps.kbar
    for _ in range(steps):
        z1, z2 = rng.standard_normal((2, n))
        vp = np.maximum(v, 0)
        k = rng.poisson(lam * vp * dt)
        jump = B.jumps.mean * k + B.jumps.sd * np.sqrt(k) * rng.standard_normal(n)
        x += (-0.5 * vp - kbar * vp) * dt + np.sqrt(vp * dt) * z1 + jump
        v = v + B.kappa_q * (B.theta_q - vp) * dt + B.eta * np.sqrt(vp * dt) * z2
    f = np.exp(x)
    for strike, payoff in [
        (0.9, np.maximum(0.9 - f, 0)),
        (1.1, np.maximum(f - 1.1, 0)),
    ]:
        mc, se = payoff.mean(), payoff.std() / np.sqrt(n)
        call = t.fourier_call_prices(B, [strike], [v0])[0, 0]
        exact = call - 1 + strike if strike < 1 else call
        assert abs(mc - exact) < 4 * se + 2e-5, (strike, mc, exact, se)


########################################################
## Variance path
########################################################


def test_variance_simulation_is_positive_and_reproducible():
    v1 = t.simulate_variance(B, 2000, seed=t.SEED)
    v2 = t.simulate_variance(B, 2000, seed=t.SEED)
    assert (v1 > 0).all()
    assert (v1 == v2).all()
    assert not np.array_equal(v1, t.simulate_variance(B, 2000, seed=t.SEED + 1))


def test_variance_path_has_the_stationary_moments():
    v = t.simulate_variance(B, 300_000, seed=7)
    theta, kappa, eta = B.theta_p, B.kappa_p, B.eta
    assert v.mean() == pytest.approx(theta, rel=0.02)
    assert v.var() == pytest.approx(theta * eta**2 / (2 * kappa), rel=0.10)


def test_feller_condition_holds_so_variance_cannot_hit_zero():
    for m in (B, C, D):
        assert 2 * m.kappa_p * m.theta_p / m.eta**2 > 1
        assert 2 * m.kappa_q * m.theta_q / m.eta**2 > 1


########################################################
## The estimator
########################################################


def test_estimator_recovers_black_prices_exactly_without_jumps():
    sigma = 0.2
    puts = t.black_forward_price(1.0, t.PUT_GRID, sigma, t.TAU, "P")[None, :]
    calls = t.black_forward_price(1.0, t.CALL_GRID, sigma, t.TAU, "C")[None, :]
    lt, rt = t.estimate_tail_measures(puts, calls)
    assert lt[0] == pytest.approx(
        t.black_forward_price(1.0, 0.9, sigma, t.TAU, "P") / t.TAU, rel=1e-6
    )
    assert rt[0] == pytest.approx(
        t.black_forward_price(1.0, 1.1, sigma, t.TAU, "C") / t.TAU, rel=1e-6
    )


def test_grid_contains_the_target_strikes_exactly():
    assert np.isclose(t.PUT_GRID, 0.9).any() and np.isclose(t.CALL_GRID, 1.1).any()
    assert t.PUT_GRID.max() < 1 < t.CALL_GRID.min()


def test_estimator_on_model_a_equals_the_closed_form():
    est = t.simulate_model(A, n_days=3)
    assert est["lt"].iloc[0] == pytest.approx(
        t.merton_forward_price(0.9, t.TAU, "P")[0] / t.TAU, rel=1e-7
    )


def test_estimator_bias_is_positive_and_shrinks_with_maturity():
    # Proposition 1: the approximation error comes from the diffusion and vanishes as tau -> 0.
    true_lt, true_rt = t.true_tail_measures(A)
    ratios = []
    for days in (15, 5, 1):
        tau = days / 252
        puts, calls = t.otm_forward_prices(A, np.array([A.sigma**2]), tau)
        lt, rt = t.estimate_tail_measures(puts, calls, tau)
        ratios.append((lt[0] / true_lt, rt[0] / true_rt))
    assert all(lt > 1 and rt > 1 for lt, rt in ratios)
    assert ratios[0][0] > ratios[1][0] > ratios[2][0]
    assert ratios[0][1] > ratios[1][1] > ratios[2][1]
    assert ratios[2][0] < 1.01 and ratios[2][1] < 1.05


########################################################
## The table against the paper (seed 32800, 5,000 days)
########################################################


@pytest.fixture(scope="module")
def table():
    return t.table5()


def test_table5_model_a_is_exact(table):
    paper = t.PAPER_TABLE_V.loc["A"]
    for col in ("lt_true", "lt_median", "rt_true", "rt_median"):
        assert round(table.loc["A", col], 4) == paper[col]
    assert table.loc["A", ["lt_mad", "rt_mad"]].isna().all()


MEDIAN_TOL = {"lt": 0.0048, "rt": 0.0027}  # 3 sd across seeds 1-20
MAD_TOL = {"lt": 0.0018, "rt": 0.0012}


@pytest.mark.parametrize("name", "BCD")
def test_table5_medians_and_mads_are_within_seed_noise_of_the_paper(table, name):
    paper = t.PAPER_TABLE_V.loc[name]
    for side in ("lt", "rt"):
        assert (
            abs(table.loc[name, f"{side}_median"] - paper[f"{side}_median"])
            < MEDIAN_TOL[side]
        )
        assert (
            abs(table.loc[name, f"{side}_mad"] - paper[f"{side}_mad"]) < MAD_TOL[side]
        )


@pytest.mark.parametrize("name", "ABCD")
def test_table5_estimates_exceed_the_truth_and_left_tail_exceeds_right(table, name):
    row = table.loc[name]
    assert row.lt_median > row.lt_true
    assert row.rt_median > row.rt_true
    # The paper: the left tail is two to three and a half times the right.
    assert 2 <= row.lt_median / row.rt_median <= 3.5
    assert row.lt_true > 1.5 * row.rt_true


def test_table5_is_reproducible_with_the_fixed_seed(table):
    again = t.simulate_model(B, n_days=t.N_DAYS, seed=t.SEED)
    assert again["lt"].median() == pytest.approx(table.loc["B", "lt_median"], rel=1e-12)
