"""Unit tests for Table 1's data validation (validate_tail_extrapolation.py).

Small synthetic inputs with known answers, so they need no WRDS data and run
in GitHub Actions on every push.
"""

import numpy as np
import pandas as pd
import pytest

from risk_neutral_measures import black_forward_price
from tail_integrals import put_tail_integral
from test_jump_intensities import tail_fit
from test_q_tails import BUS_DAYS, FORWARD, TABLE_7, TAU_CAL, smile, synthetic_day
from validate_tail_extrapolation import (
    deep_tail_measures,
    extrapolation_check,
    fitted_ratio,
    quotes_against_fit,
    ratio_of_means,
)


def test_ratio_of_means_and_its_standard_error():
    """With a constant denominator the ratio's s.e. is the numerator mean's s.e. over it."""
    a = np.random.default_rng(5).normal(1.0, 0.2, size=400)
    values = np.column_stack([a, np.full_like(a, 2.0)])
    ratio, se = ratio_of_means(values, lags=0)
    assert ratio == pytest.approx(a.mean() / 2)
    assert se == pytest.approx(a.std() / np.sqrt(len(a)) / 2)


def test_fitted_ratio_standard_error_matches_simulation():
    """The delta-method s.e. of the fitted shape matches its spread under parameter draws."""
    cov = np.diag([0.01, 0.001, 0.05]) ** 2  # small, so the delta method is accurate
    fit = tail_fit("left", *TABLE_7["left"], cov=cov)
    ratio, se = fitted_ratio(fit, 0.80, 0.90)
    draws = np.random.default_rng(7).multivariate_normal(
        [fit.xi, fit.sigma], cov[:2, :2], size=4000
    )
    sims = [
        put_tail_integral(0.80, xi, sigma) / put_tail_integral(0.90, xi, sigma)
        for xi, sigma in draws
    ]
    assert np.mean(sims) == pytest.approx(ratio, rel=0.01)
    assert np.std(sims) == pytest.approx(se, rel=0.05)


def test_quotes_against_fit_classifies_each_day():
    """Fitted value r on each of four days: inside the quotes twice, below the bid once, above the ask once."""
    fit = tail_fit("left", *TABLE_7["left"])
    r = put_tail_integral(0.85, fit.xi, fit.sigma) / put_tail_integral(
        0.90, fit.xi, fit.sigma
    )
    dates = pd.bdate_range("2002-01-02", periods=4)
    quotes = [
        (0.9, 1.1),
        (0.95, 1.05),
        (1.2, 1.4),
        (0.5, 0.8),
    ]  # bid, ask as multiples of r
    sub = pd.concat(
        [
            pd.DataFrame({"date": dates, "moneyness": 0.90, "measure": 1.0}),
            pd.DataFrame(
                {
                    "date": dates,
                    "moneyness": 0.85,
                    "quote_moneyness": 0.85,
                    "quote_bid": [b * r for b, _ in quotes],
                    "quote_mid": [(b + a) / 2 * r for b, a in quotes],
                    "quote_ask": [a * r for _, a in quotes],
                    "price_scale": 10.0,
                }
            ),
        ]
    )
    days = pd.Series(True, index=dates)
    out = quotes_against_fit(sub, days, 0.85, 0.90, fit)
    assert out["fit_inside_share"] == 0.5
    assert out["fit_below_bid_share"] == 0.25
    assert out["fit_above_ask_share"] == 0.25
    assert out["median_bid_points_when_below"] == pytest.approx(1.2 * r * 10)
    assert out["median_fit_points_when_below"] == pytest.approx(r * 10)


def synthetic_deep_measures(fit, days, reach):
    """Daily measures exactly proportional to the fitted tail, with a random daily level.

    ``reach`` maps each deeper level to the number of days whose quotes reach it.
    The first quote beyond each deeper level sits 0.01 deeper, quoted 10% either
    side of its fitted value.
    """
    rng = np.random.default_rng(6)
    rows = []
    for i, date in enumerate(days):
        level = rng.lognormal(sigma=0.4)
        for m, n_reach in [(0.90, len(days)), *reach.items()]:
            reached = i < n_reach
            row = {"date": date, "side": "left", "moneyness": m, "bracketed": reached}
            row["measure"] = level * put_tail_integral(m, fit.xi, fit.sigma)
            if m < 0.90:
                q = m - 0.01
                value = level * put_tail_integral(q, fit.xi, fit.sigma)
                row.update(
                    quote_moneyness=q, quote_bid=0.9 * value, quote_ask=1.1 * value
                )
                row.update(quote_mid=value, price_scale=50.0)
            if not reached:
                row = {
                    k: (np.nan if k.startswith(("measure", "quote")) else v)
                    for k, v in row.items()
                }
            rows.append(row)
    return pd.DataFrame(rows)


def test_extrapolation_check_recovers_the_fitted_shape():
    fit = tail_fit("left", *TABLE_7["left"])
    days = pd.bdate_range("2001-01-02", periods=400)
    deep = synthetic_deep_measures(fit, days, {0.85: 300, 0.80: 100})
    # The check expects both tails; give the right tail no deep quotes at all.
    right = pd.DataFrame(
        [
            {"date": d, "side": "right", "moneyness": m, "measure": np.nan}
            for d in days
            for m in (1.10, 1.15, 1.20)
        ]
    ).assign(bracketed=False)
    fits = {"left": fit, "right": tail_fit("right", *TABLE_7["right"])}
    check = extrapolation_check(pd.concat([deep, right]), fits).set_index(
        ["side", "moneyness"]
    )
    row = check.loc[("left", 0.85)]
    assert row["n_days"] == 300
    assert row["share_of_days"] == pytest.approx(0.75)
    assert row["observed_ratio"] == pytest.approx(row["model_ratio"], rel=1e-10)
    assert row["result"] == "met"
    # The first quote beyond brackets the fitted value on every day.
    assert row["fit_inside_share"] == 1.0
    assert row[["bid_vs_fit", "mid_vs_fit", "ask_vs_fit"]].tolist() == pytest.approx(
        [0.9, 1.0, 1.1]
    )
    assert row["median_spread_to_mid"] == pytest.approx(0.2)
    assert check.loc[("left", 0.80), "result"].startswith("not judged")
    assert check.loc[("right", 1.15), "n_days"] == 0


def test_deep_measures_on_a_synthetic_day():
    """Quotes from 700 to 1,300 reach every level; linear vol interpolation is exact."""
    day = synthetic_day(np.arange(700.0, 1300.0, 25.0))
    out = deep_tail_measures(day).set_index(["side", "moneyness"])
    assert out["bracketed"].all()
    for (side, m), row in out.iterrows():
        flag = "P" if side == "left" else "C"
        price = black_forward_price(FORWARD, m * FORWARD, smile(m), TAU_CAL, flag)
        assert row["measure"] == pytest.approx(
            float(price) / (BUS_DAYS / 252 * FORWARD), rel=1e-8
        )
        if m not in (0.90, 1.10):
            # A strike sits exactly at each deeper level: it is the first quote
            # at or beyond it, and its mid is the measure itself.
            assert row["quote_moneyness"] == pytest.approx(m)
            assert row["quote_mid"] == pytest.approx(row["measure"], rel=1e-8)


def test_deep_measures_skip_days_that_cannot_reach_the_levels():
    """Puts quoted only down to K/F = 0.88 cannot reach 0.85: no vols solved, rows flagged."""
    day = synthetic_day(np.arange(880.0, 1130.0, 10.0))
    out = deep_tail_measures(day).set_index(["side", "moneyness"])
    assert not out["bracketed"].any()
    assert out["measure"].isna().all()
    assert len(out) == 6
