"""Unit tests for the Table 7 pipeline: the six tail measures, the GMM, and the validation code.

Small synthetic inputs with known answers, so they need no WRDS data and run
in GitHub Actions on every push.
"""

import numpy as np
import pandas as pd
import pytest

from estimate_q_tails import (
    estimate_q_tail_parameters,
    gmm_standard_errors,
    long_run_covariance,
    model_means,
    parzen_weights,
    solve_tail_parameters,
)
from q_tail_measures import daily_q_tail_measures
from risk_neutral_measures import black_forward_price, daily_measures
from tail_integrals import LEFT_MONEYNESS, RIGHT_MONEYNESS
from validate_q_tails import FIGURE1_LABEL, leave_one_out_errors, validation_table

## Six-moneyness tail measures

FORWARD, TAU_CAL, BUS_DAYS = 1000.0, 22 / 365, 14


def smile(moneyness):
    """A skewed smile that is linear in moneyness on each side of the forward."""
    m = np.asarray(moneyness, dtype=float)
    return np.where(m < 1, 0.20 + 0.8 * (1 - m), 0.18 + 0.3 * (m - 1))


def synthetic_day(strikes):
    """One day of OTM quotes priced by Black with the smile above (r = 0)."""
    strikes = np.asarray(strikes, dtype=float)
    flags = np.where(strikes < FORWARD, "P", "C")
    vols = smile(strikes / FORWARD)
    mids = np.array(
        [
            black_forward_price(FORWARD, k, s, TAU_CAL, f)
            for k, s, f in zip(strikes, vols, flags)
        ]
    )
    return pd.DataFrame(
        {
            "date": pd.Timestamp("2005-03-01"),
            "exdate": pd.Timestamp("2005-03-19"),
            "cp_flag": flags,
            "strike_price": strikes,
            "best_bid": mids * 0.95,
            "best_offer": mids * 1.05,
            "mid": mids,
            "impl_volatility": 0.9,  # vendor vols are not used
            "forward": FORWARD,
            "moneyness": strikes / FORWARD,
            "rate": 0.0,
            "tau_cal": TAU_CAL,
            "cal_days_to_expiry": 22,
            "bus_days_to_settlement": BUS_DAYS,
        }
    )


def expected_measure(target, cp_flag):
    price = black_forward_price(
        FORWARD, target * FORWARD, smile(target), TAU_CAL, cp_flag
    )
    return float(price) / (BUS_DAYS / 252 * FORWARD)


def test_six_measures_equal_black_prices_at_the_targets():
    """With a smile linear in moneyness, linear vol interpolation is exact at every target."""
    day = synthetic_day(np.arange(700.0, 1300.0, 25.0))
    out = daily_q_tail_measures(day).set_index(["side", "moneyness"])
    assert len(out) == 6
    for side, cp_flag, targets in [
        ("left", "P", LEFT_MONEYNESS),
        ("right", "C", RIGHT_MONEYNESS),
    ]:
        for target in targets:
            row = out.loc[(side, target)]
            assert row["measure"] == pytest.approx(
                expected_measure(target, cp_flag), rel=1e-8
            )
            assert row["bracketed"]


def test_measures_match_figure_1_at_0_9_and_1_1():
    """Table 7's inputs at K/F = 0.9 and 1.1 are exactly Figure 1's LT and RT."""
    day = synthetic_day(np.arange(700.0, 1300.0, 25.0))
    six = daily_q_tail_measures(day).set_index(["side", "moneyness"])["measure"]
    fig1 = daily_measures(day).iloc[0]
    assert six[("left", 0.9)] == fig1["LT"]
    assert six[("right", 1.1)] == fig1["RT"]


def test_deepest_vol_is_the_proxy_when_no_quote_is_deeper():
    """Footnote 29: puts quoted only down to K/F = 0.92 bracket 0.925 but not 0.9125 or 0.9."""
    day = synthetic_day(
        np.concatenate([np.arange(920.0, 1000.0, 10.0), [1080.0, 1120.0]])
    )
    out = daily_q_tail_measures(day).set_index(["side", "moneyness"])
    assert out.loc[("left", 0.925), "bracketed"]
    assert not out.loc[("left", 0.9), "bracketed"]
    assert out.loc[("left", 0.9), "n_beyond"] == 0
    deepest_vol = float(smile(0.92))
    price = black_forward_price(FORWARD, 900.0, deepest_vol, TAU_CAL, "P")
    assert out.loc[("left", 0.9), "measure"] == pytest.approx(
        float(price) / (BUS_DAYS / 252 * FORWARD), rel=1e-8
    )


def test_validation_table_on_an_arbitrage_free_day():
    """The validation code runs on a clean synthetic day and reports what it should.

    Black prices with a smile linear in moneyness have no arbitrage, so both
    no-arbitrage checks pass, there are no violating days to explain (NaN, not
    a crash), leaving one quote out and interpolating it is exact, and the
    measures match Figure 1's function.
    """
    day = synthetic_day(np.arange(700.0, 1300.0, 25.0))
    measures = daily_q_tail_measures(day)
    loo = leave_one_out_errors(day)
    table = validation_table(measures, loo, daily_measures(day), day)
    for tail in table.columns[:2]:
        assert table.loc["Days with all three measures", tail] == 1
        assert table.loc["Monotone in strike (no spread arbitrage)", tail] == 1
        assert table.loc["Convex in strike (no butterfly arbitrage)", tail] == 1
        assert np.isnan(
            table.loc["Monotone violations: quoted mids out of order", tail]
        )
        assert table.loc["Leave-one-out error, median (half-spreads)", tail] < 1e-6
        assert table.loc[FIGURE1_LABEL, tail] == 0
    status = table.loc["Monotone in strike (no spread arbitrage)", "Tolerance"]
    assert status.endswith("(met)"), status


## Exactly identified GMM

TABLE_7 = {"left": (0.2581, 0.0497, 0.9888), "right": (0.0793, 0.0238, 0.5551)}


@pytest.mark.parametrize(
    "side,theta",
    [
        ("left", TABLE_7["left"]),
        ("right", TABLE_7["right"]),
        ("left", (0.10, 0.03, 0.5)),
        ("left", (0.60, 0.10, 2.0)),
        ("right", (0.30, 0.02, 0.3)),
        ("right", (0.02, 0.05, 1.5)),
    ],
)
def test_gmm_recovers_parameters_from_their_model_means(side, theta):
    """Exact identification: feeding in the model's own means returns the parameters."""
    estimate = solve_tail_parameters(model_means(theta, side), side)
    assert estimate == pytest.approx(theta, rel=1e-6)


def test_gmm_rejects_means_that_rise_deeper_in_the_tail():
    with pytest.raises(RuntimeError):
        solve_tail_parameters([0.01, 0.02, 0.03], "left")


def synthetic_panel(theta, side, dates, rng, common=0.3, idiosyncratic=0.02):
    """Tidy daily measures whose population means are the model means.

    Lognormal noise: a large shock common to the three moneyness levels (like a
    day's overall fear level) plus a small shock to each level.
    """
    means = model_means(theta, side)
    shocks = common * rng.normal(size=(len(dates), 1)) + idiosyncratic * rng.normal(
        size=(len(dates), 3)
    )
    draws = means * np.exp(shocks - (common**2 + idiosyncratic**2) / 2)
    rows = [
        {"date": d, "side": side, "moneyness": m, "measure": draws[i, j]}
        for i, d in enumerate(dates)
        for j, m in enumerate(LEFT_MONEYNESS if side == "left" else RIGHT_MONEYNESS)
    ]
    return pd.DataFrame(rows)


def test_estimation_uses_only_the_paper_window():
    """Days after June 2007 are excluded; with noiseless data the estimates are exact."""
    rng = np.random.default_rng(0)
    dates = pd.bdate_range("1996-01-02", "2008-12-31")
    frames = [
        synthetic_panel(TABLE_7[s], s, dates, rng, common=0.0, idiosyncratic=0.0)
        for s in ("left", "right")
    ]
    measures = pd.concat(frames, ignore_index=True)
    # Make the out-of-window days very different so including them would show.
    late = measures["date"] > "2007-06-30"
    measures.loc[late, "measure"] *= 10
    table = estimate_q_tail_parameters(measures).set_index(["side", "parameter"])
    for side, (xi, sigma, rate) in TABLE_7.items():
        assert table.loc[(side, "xi"), "estimate"] == pytest.approx(xi, rel=1e-6)
        assert table.loc[(side, "rate"), "estimate"] == pytest.approx(rate, rel=1e-6)
    assert table["last_date"].max() <= pd.Timestamp("2007-06-30")
    assert table["n_days"].iloc[0] == (dates <= "2007-06-30").sum()


def test_delta_method_standard_errors_match_monte_carlo():
    """With iid days (lags=0), each parameter's delta-method s.e. matches its sampling spread.

    150 simulated samples of 400 days; the average s.e. must be within 25% of the
    standard deviation of the estimates across samples (in a check of 3 seeds
    for each tail they were within 15%).
    """
    rng = np.random.default_rng(1)
    side, theta = "left", TABLE_7["left"]
    dates = pd.bdate_range("2000-01-03", periods=400)
    estimates, ses = [], []
    for _ in range(150):
        panel = synthetic_panel(theta, side, dates, rng).pivot(
            index="date", columns="moneyness", values="measure"
        )[list(LEFT_MONEYNESS)]
        est = solve_tail_parameters(panel.mean().to_numpy(), side)
        estimates.append(est)
        ses.append(gmm_standard_errors(est, panel, side, lags=0))
    spread = np.std(estimates, axis=0)
    assert np.mean(ses, axis=0) == pytest.approx(spread, rel=0.25)


## Long-run covariance (Parzen kernel)


def test_parzen_weights_decline_from_one_to_zero():
    w = parzen_weights(70)
    assert len(w) == 70
    assert 0 < w[-1] < w[0] < 1
    assert np.all(np.diff(w) < 0)


def test_long_run_covariance_without_lags_is_the_sample_covariance():
    u = np.random.default_rng(2).normal(size=(200, 3))
    assert long_run_covariance(u, lags=0) == pytest.approx(
        np.cov(u, rowvar=False, bias=True)
    )


def test_long_run_covariance_matches_explicit_sum():
    u = np.random.default_rng(3).normal(size=(60, 2))
    lags = 5
    d = u - u.mean(axis=0)
    expected = d.T @ d / len(d)
    for j in range(1, lags + 1):
        x = j / (lags + 1)
        w = 1 - 6 * x**2 + 6 * x**3 if x <= 0.5 else 2 * (1 - x) ** 3
        gamma = sum(np.outer(d[t], d[t - j]) for t in range(j, len(d))) / len(d)
        expected += w * (gamma + gamma.T)
    assert long_run_covariance(u, lags=lags) == pytest.approx(expected)
