"""Unit tests for the option cleaning and risk-neutral measure code.

These use small synthetic inputs with known answers, so they need no WRDS
data and run in GitHub Actions on every push.
"""

import numpy as np
import pandas as pd
import pytest

from clean_optionmetrics import (
    clean_spx_options,
    count_trading_days_between,
    interpolate_zero_rate,
    settlement_date,
    trading_days,
)
from risk_neutral_measures import (
    black_forward_price,
    daily_measures,
    implied_variance,
    implied_vol_from_forward_price,
    interpolate_iv,
)

## Black pricing and interpolation


def test_black_put_call_parity():
    """Undiscounted C - P must equal F - K for any strike, vol, and maturity."""
    for strike in [70.0, 100.0, 130.0]:
        c = black_forward_price(100.0, strike, 0.3, 0.1, "C")
        p = black_forward_price(100.0, strike, 0.3, 0.1, "P")
        assert c - p == pytest.approx(100.0 - strike, abs=1e-10)


def test_interpolation_uses_deepest_otm_iv_as_proxy():
    """Footnote 29: with no strike beyond the target, use the deepest OTM IV."""
    assert interpolate_iv([0.95, 0.92], [0.20, 0.28], 0.90) == pytest.approx(0.28)
    assert interpolate_iv([1.02, 1.05], [0.15, 0.17], 1.10) == pytest.approx(0.17)


## Implied variance (VIX formula)


def _flat_vol_chain(forward, sigma, tau, step=0.5):
    strikes = np.arange(0.4 * forward, 2.0 * forward, step)
    flags = np.where(strikes < forward, "P", "C")
    prices = np.array(
        [black_forward_price(forward, k, sigma, tau, f) for k, f in zip(strikes, flags)]
    )
    return strikes, prices, flags


@pytest.mark.parametrize("sigma", [0.1, 0.2, 0.5])
def test_implied_variance_recovers_flat_volatility(sigma):
    """Under Black-Scholes with flat vol, model-free QV equals sigma^2."""
    tau = 21 / 365
    strikes, prices, flags = _flat_vol_chain(1000.0, sigma, tau)
    # Discounted prices with r = 3% so the e^{rT} factor is exercised.
    rate = 0.03
    discounted = np.exp(-rate * tau) * prices
    qv = implied_variance(strikes, discounted, flags, 1000.0, rate, tau, tau)
    assert qv == pytest.approx(sigma**2, rel=0.01)


def test_implied_variance_business_time_scaling():
    """Annualizing over fewer (business) years scales QV up by tau_cal / tau_bus."""
    tau_cal, tau_bus = 21 / 365, 14 / 252
    strikes, prices, flags = _flat_vol_chain(1000.0, 0.2, tau_cal)
    qv_cal = implied_variance(strikes, prices, flags, 1000.0, 0.0, tau_cal, tau_cal)
    qv_bus = implied_variance(strikes, prices, flags, 1000.0, 0.0, tau_cal, tau_bus)
    assert qv_bus / qv_cal == pytest.approx(tau_cal / tau_bus, rel=1e-12)


## Daily measures end to end on a synthetic clean panel


def test_implied_vol_solver_recovers_vol_and_flags_impossible_prices():
    """Inverting Black recovers the vol; a price below intrinsic value has no IV."""
    strikes = np.array([800.0, 950.0, 1000.0])
    prices = black_forward_price(1000.0, strikes, 0.35, 10 / 365, "P")
    ivs = implied_vol_from_forward_price(1000.0, strikes, prices, 10 / 365, "P")
    assert ivs == pytest.approx([0.35, 0.35, 0.35], abs=1e-10)
    # An ITM-intrinsic-violating put price (below K - F = 10) cannot be fit.
    bad = implied_vol_from_forward_price(1000.0, [1010.0], [5.0], 10 / 365, "P")
    assert np.isnan(bad[0])


def test_daily_measures_on_synthetic_day():
    """LT and RT equal the Black price at 0.9F / 1.1F over (tau_bus * F).

    The vendor implied-vol column is deliberately wrong (0.9 instead of 0.25):
    the tail measures must be driven by the quoted prices, not by vendor IVs
    computed under different conventions.
    """
    forward, sigma, tau_cal, bus_days = 1000.0, 0.25, 22 / 365, 14
    strikes, prices, flags = _flat_vol_chain(forward, sigma, tau_cal, step=5.0)
    day = pd.DataFrame(
        {
            "date": pd.Timestamp("2005-03-01"),
            "exdate": pd.Timestamp("2005-03-19"),
            "cp_flag": flags,
            "strike_price": strikes,
            "mid": prices,
            "impl_volatility": 0.9,
            "forward": forward,
            "moneyness": strikes / forward,
            "rate": 0.0,
            "tau_cal": tau_cal,
            "cal_days_to_expiry": 22,
            "bus_days_to_settlement": bus_days,
        }
    )
    m = daily_measures(day).iloc[0]
    tau_bus = bus_days / 252
    expected_lt = black_forward_price(forward, 900.0, sigma, tau_cal, "P") / (
        tau_bus * forward
    )
    expected_rt = black_forward_price(forward, 1100.0, sigma, tau_cal, "C") / (
        tau_bus * forward
    )
    assert m["LT"] == pytest.approx(expected_lt, rel=1e-10)
    assert m["RT"] == pytest.approx(expected_rt, rel=1e-10)
    assert m["QV"] == pytest.approx(sigma**2 * tau_cal / tau_bus, rel=0.01)


## Calendar conventions


def test_trading_calendar_skips_september_11_closure():
    days = trading_days("2001-09-10", "2001-09-17")
    assert list(days.strftime("%m-%d")) == ["09-10", "09-17"]


def test_saturday_expiry_settles_friday():
    ex = pd.Series(pd.to_datetime(["1998-09-19", "2020-03-20"]))
    assert list(settlement_date(ex).dt.strftime("%Y-%m-%d")) == [
        "1998-09-18",
        "2020-03-20",
    ]


def test_trading_days_to_settlement_excludes_both_endpoints():
    """Quote on Monday, settle Friday open: Tue, Wed, Thu count (3 days)."""
    cal = trading_days("2006-01-01", "2006-01-31")
    d = pd.Series(pd.to_datetime(["2006-01-16"]))  # MLK Day: market closed
    d2 = pd.Series(pd.to_datetime(["2006-01-09"]))
    s = pd.Series(pd.to_datetime(["2006-01-13"]))
    assert count_trading_days_between(d2, s, cal).tolist() == [3]
    s2 = pd.Series(pd.to_datetime(["2006-01-20"]))
    assert count_trading_days_between(d, s2, cal).tolist() == [3]


def test_zero_rate_uses_prior_curve_on_bond_market_holidays():
    """Columbus Day: stocks trade, no zero curve; use the previous day's curve."""
    options = pd.DataFrame(
        {
            "date": pd.to_datetime(["2003-10-10", "2003-10-13"]),
            "cal_days_to_expiry": [8, 5],
        }
    )
    zero = pd.DataFrame(
        {"date": pd.Timestamp("2003-10-10"), "days": [5.0, 10.0], "rate": [1.0, 2.0]}
    )
    rates = interpolate_zero_rate(options, zero)
    assert rates.tolist() == pytest.approx([0.016, 0.010])


## Cleaning filters


def _raw_row(**overrides):
    row = {
        "date": pd.Timestamp("2005-03-01"),
        "exdate": pd.Timestamp("2005-03-19"),
        "cp_flag": "P",
        "strike_price": 1100.0,
        "best_bid": 1.0,
        "best_offer": 1.2,
        "impl_volatility": 0.2,
        "volume": 10.0,
        "open_interest": 100.0,
        "optionid": 1.0,
        "am_settlement": 1.0,
        "expiry_indicator": pd.NA,
    }
    row.update(overrides)
    return row


def test_each_filter_removes_the_intended_row():
    raw = pd.DataFrame(
        [
            _raw_row(),  # survives (OTM put)
            _raw_row(cp_flag="C", strike_price=1300.0),  # survives (OTM call)
            _raw_row(expiry_indicator="w"),  # weekly
            _raw_row(am_settlement=0.0),  # PM-settled
            _raw_row(best_bid=0.0),  # zero bid
            _raw_row(best_offer=0.9),  # crossed quote
            _raw_row(impl_volatility=np.nan),  # no IV
            _raw_row(exdate=pd.Timestamp("2005-03-05")),  # 4 days left (< 8)
            _raw_row(exdate=pd.Timestamp("2005-04-16")),  # not nearest expiry
            _raw_row(strike_price=1250.0),  # ITM put (K > F)
        ]
    )
    forwards = pd.DataFrame(
        {
            "date": pd.Timestamp("2005-03-01"),
            "expiration": pd.to_datetime(["2005-03-19", "2005-04-16"]),
            "amsettlement": 1.0,
            "forwardprice": 1200.0,
        }
    )
    zero = pd.DataFrame(
        {"date": pd.Timestamp("2005-03-01"), "days": [7.0, 30.0], "rate": [2.0, 3.0]}
    )
    clean, counts = clean_spx_options(raw, forwards, zero)

    assert sorted(clean["cp_flag"]) == ["C", "P"]
    assert counts["rows_removed"].tolist() == [0, 2, 2, 1, 1, 1, 1]
    # 18 calendar days: rate interpolated between 7d (2%) and 30d (3%), in decimals.
    assert clean["rate"].iloc[0] == pytest.approx((2 + (18 - 7) / 23) / 100)
    # Tue 3/1 quote, settles Fri 3/18 open: 3/2-3/4, 3/7-3/11, 3/14-3/17 = 12 days.
    assert clean["bus_days_to_settlement"].iloc[0] == 12
