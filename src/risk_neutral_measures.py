"""Compute the daily risk-neutral measures RT^Q_t(k), LT^Q_t(k), and QV^Q_t (Figure 1).

Definitions follow Bollerslev and Todorov (2011, working paper), Sections 2 and 4.2.

Tail measures, equations (2.4)-(2.5), for log-moneyness k = ln(K / F_t-):

    RT^Q_t(k) ~= e^{r(T-t)} C_t(K) / ((T - t) F_t-)     with K = 1.1 F
    LT^Q_t(k) ~= e^{r(T-t)} P_t(K) / ((T - t) F_t-)     with K = 0.9 F

e^{r(T-t)} C_t(K) is the undiscounted (forward) option price. Following
Section 4.2, we linearly interpolate implied volatilities of the OTM options
that bracket K (or use the deepest OTM option's IV if none is deeper than K,
footnote 29) and convert back to a price with Black's formula.

Deviation from the paper: the paper takes the implied volatilities directly
from OptionMetrics. OptionMetrics computes them with its own spot, dividend,
rate, and maturity inputs, so plugging them into Black's formula with *our*
forward and maturity produces prices that do not match the market quotes.
Near expiry the mismatch is large (e.g. LT^Q on 1998-09-10 is 44 instead of
30). We therefore back the implied volatilities out of the mid quotes with the
same forward and maturity used to price at K, which makes the interpolated
price consistent with observed prices.

Implied total variance QV^Q_t, equation (2.1), follows the CBOE VIX formula
(Carr and Wu, 2009) applied to the same nearest-maturity options:

    QV = (2 / tau) sum_i (dK_i / K_i^2) e^{rT} Q(K_i) - (1 / tau) (F / K_0 - 1)^2

where Q(K_i) is the OTM mid price and K_0 the highest strike below F.

Time convention (Section 4.2): the paper "relies on trading, or business,
time". The (T - t) and tau in the denominators are trading days to settlement
divided by 252; option pricing (implied volatility in and out) uses calendar
time, days to expiration / 365.

All outputs are annualized decimals (0.04 = 4%). Figure 1 plots 100 * RT,
100 * LT, and 100 * sqrt(QV).
"""

from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import norm

from clean_optionmetrics import load_clean_options
from samples import REPLICATION, UPDATE, Sample, join_samples, sample_from_argv
from settings import config

DATA_DIR = Path(config("DATA_DIR"))
MEASURES_PATH = DATA_DIR / "risk_neutral_measures.parquet"

LEFT_TAIL_MONEYNESS = 0.9  # K / F for LT^Q (paper's "k = 0.9")
RIGHT_TAIL_MONEYNESS = 1.1  # K / F for RT^Q (paper's "k = 1.1")
TRADING_DAYS_PER_YEAR = 252


def black_forward_price(forward, strike, sigma, tau, cp_flag):
    """Undiscounted Black (1976) option price, i.e. e^{rT} times the option price.

    >>> round(float(black_forward_price(100.0, 100.0, 0.2, 1.0, "C")), 4)
    7.9656
    >>> # Put-call parity on forward prices: C - P = F - K
    >>> c = black_forward_price(100.0, 90.0, 0.25, 0.5, "C")
    >>> p = black_forward_price(100.0, 90.0, 0.25, 0.5, "P")
    >>> round(float(c - p), 10)
    10.0
    """
    vol = sigma * np.sqrt(tau)
    d1 = (np.log(forward / strike) + 0.5 * vol**2) / vol
    d2 = d1 - vol
    if cp_flag == "C":
        return forward * norm.cdf(d1) - strike * norm.cdf(d2)
    return strike * norm.cdf(-d2) - forward * norm.cdf(-d1)


def implied_vol_from_forward_price(forward, strikes, forward_prices, tau, cp_flag):
    """Black implied volatility from undiscounted option prices, by bisection.

    Vectorized over strikes for one maturity and one option type. Returns NaN
    where the price is outside the no-arbitrage range (no volatility fits).

    >>> K = np.array([90.0, 100.0])
    >>> prices = black_forward_price(100.0, K, 0.3, 0.25, "P")
    >>> np.round(implied_vol_from_forward_price(100.0, K, prices, 0.25, "P"), 6).tolist()
    [0.3, 0.3]
    """
    strikes = np.asarray(strikes, dtype=float)
    target = np.asarray(forward_prices, dtype=float)
    lo = np.full_like(strikes, 1e-4)
    hi = np.full_like(strikes, 5.0)
    p_lo = black_forward_price(forward, strikes, lo, tau, cp_flag)
    p_hi = black_forward_price(forward, strikes, hi, tau, cp_flag)
    solvable = (target >= p_lo) & (target <= p_hi)
    for _ in range(100):  # interval shrinks by 2^-100: far below quote precision
        mid = 0.5 * (lo + hi)
        too_low = black_forward_price(forward, strikes, mid, tau, cp_flag) < target
        lo = np.where(too_low, mid, lo)
        hi = np.where(too_low, hi, mid)
    return np.where(solvable, 0.5 * (lo + hi), np.nan)


def interpolate_iv(moneyness, implied_vols, target):
    """Linearly interpolate implied volatility to a target moneyness K/F.

    Outside the range of available strikes the nearest endpoint is used, which
    implements footnote 29: "in the absence of any deeper out-of-the-money
    option than the desired moneyness k, we use the implied volatility for the
    deepest out-of-the-money option that is available as a proxy."

    >>> round(interpolate_iv([0.85, 0.95], [0.30, 0.20], 0.90), 4)
    0.25
    >>> interpolate_iv([0.92, 0.95], [0.28, 0.20], 0.90)  # no strike below 0.90
    0.28
    """
    order = np.argsort(moneyness)
    x = np.asarray(moneyness, dtype=float)[order]
    y = np.asarray(implied_vols, dtype=float)[order]
    return float(np.interp(target, x, y))


def tail_measure(day, cp_flag, target_moneyness, tau_bus):
    """RT^Q (calls, target 1.1) or LT^Q (puts, target 0.9) for one day's options."""
    side = day[day["cp_flag"] == cp_flag]
    if side.empty:
        return np.nan
    forward = side["forward"].iloc[0]
    tau_cal = side["tau_cal"].iloc[0]
    forward_prices = side["mid"] * np.exp(side["rate"] * side["tau_cal"])
    ivs = implied_vol_from_forward_price(
        forward, side["strike_price"], forward_prices, tau_cal, cp_flag
    )
    ok = np.isfinite(ivs)
    if not ok.any():
        return np.nan
    sigma = interpolate_iv(side["moneyness"][ok], ivs[ok], target_moneyness)
    price = black_forward_price(
        forward, target_moneyness * forward, sigma, tau_cal, cp_flag
    )
    return price / (tau_bus * forward)


def implied_variance(strikes, otm_prices, cp_flags, forward, rate, tau_cal, tau):
    """Model-free implied variance from one maturity's OTM options (VIX formula).

    ``otm_prices`` are mid quotes of OTM options (puts below F, calls above F).
    At K_0, the highest strike below F, the CBOE uses the average of the put
    and call; since only the OTM put is kept, the call is recovered from
    put-call parity, C(K_0) = P(K_0) + e^{-rT}(F - K_0).

    ``tau`` is the horizon used to annualize (business time in the paper),
    ``tau_cal`` the calendar maturity used for discounting.

    With a flat 20% volatility, a dense strike grid, and tau = tau_cal, the
    result recovers sigma^2 = 0.04:

    >>> F, T = 100.0, 30 / 365
    >>> K = np.arange(40.0, 200.0, 0.5)
    >>> flags = np.where(K < F, "P", "C")
    >>> prices = [black_forward_price(F, k, 0.2, T, f) for k, f in zip(K, flags)]
    >>> round(float(implied_variance(K, prices, flags, F, 0.0, T, T)), 3)
    0.04
    """
    strikes = np.asarray(strikes, dtype=float)
    prices = np.asarray(otm_prices, dtype=float)
    cp_flags = np.asarray(cp_flags)
    order = np.argsort(strikes)
    strikes, prices, cp_flags = strikes[order], prices[order], cp_flags[order]

    below = np.where(strikes < forward)[0]
    if len(below) == 0 or len(strikes) < 3:
        return np.nan
    i0 = below[-1]
    k0 = strikes[i0]
    q = prices.copy()
    if cp_flags[i0] == "P":
        q[i0] = prices[i0] + 0.5 * np.exp(-rate * tau_cal) * (forward - k0)

    dk = np.empty_like(strikes)
    dk[1:-1] = (strikes[2:] - strikes[:-2]) / 2
    dk[0] = strikes[1] - strikes[0]
    dk[-1] = strikes[-1] - strikes[-2]

    total = np.sum(dk / strikes**2 * np.exp(rate * tau_cal) * q)
    return (2 / tau) * total - (1 / tau) * (forward / k0 - 1) ** 2


def daily_measures(clean):
    """Compute RT, LT, and QV for every day in the cleaned option panel."""
    rows = []
    for date, day in clean.groupby("date", sort=True):
        bus_days = int(day["bus_days_to_settlement"].iloc[0])
        tau_bus = bus_days / TRADING_DAYS_PER_YEAR
        forward = day["forward"].iloc[0]
        rows.append(
            {
                "date": date,
                "exdate": day["exdate"].iloc[0],
                "bus_days_to_settlement": bus_days,
                "cal_days_to_expiry": int(day["cal_days_to_expiry"].iloc[0]),
                "forward": forward,
                "RT": tail_measure(day, "C", RIGHT_TAIL_MONEYNESS, tau_bus),
                "LT": tail_measure(day, "P", LEFT_TAIL_MONEYNESS, tau_bus),
                "QV": implied_variance(
                    day["strike_price"],
                    day["mid"],
                    day["cp_flag"],
                    forward,
                    day["rate"].iloc[0],
                    day["tau_cal"].iloc[0],
                    tau_bus,
                ),
                "n_puts": int((day["cp_flag"] == "P").sum()),
                "n_calls": int((day["cp_flag"] == "C").sum()),
            }
        )
    return pd.DataFrame(rows)


def load_risk_neutral_measures(
    data_dir: Path = DATA_DIR, sample: Sample = REPLICATION
) -> pd.DataFrame:
    """
    Load a sample's daily RT^Q, LT^Q, and QV^Q series.

    Inputs:
        data_dir (Path): the data folder
        sample (Sample): REPLICATION or UPDATE

    Returns (pd.DataFrame): one row per trading day.
    """
    return pd.read_parquet(sample.path(data_dir, "risk_neutral_measures", "parquet"))


def load_full_risk_neutral_measures(data_dir: Path = DATA_DIR) -> pd.DataFrame:
    """
    The daily measures over both samples: January 1996 through UPDATE_END_DATE.

    Inputs:
        data_dir (Path): the data folder

    Returns (pd.DataFrame): the replication's days, then the update's.
    """
    return join_samples(
        load_risk_neutral_measures(data_dir, REPLICATION),
        load_risk_neutral_measures(data_dir, UPDATE),
    )


if __name__ == "__main__":
    sample = sample_from_argv()
    measures = daily_measures(load_clean_options(sample=sample))
    measures.to_parquet(sample.path(DATA_DIR, "risk_neutral_measures", "parquet"))
    print(measures.describe().T.to_string())
