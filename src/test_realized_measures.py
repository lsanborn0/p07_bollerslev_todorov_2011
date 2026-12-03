"""
Unit tests for the P panel (realized measures and time-of-day factor).

All inputs are synthetic, so these run everywhere, including GitHub Actions.
Each test states one property the paper's definitions imply (Section III.A,
eqs. 22-26; Appendix B, eq. A10) and checks it through the public interface.
"""

import numpy as np
import polars as pl
import pytest

from realized_measures import (
    bipower_alpha_bar,
    build_p_panel,
    time_of_day_factor,
)

FULL_DAY_PRICES = 81  # 09:35 ... 16:15 ET


def make_bars(
    log_returns: np.ndarray,
    start: str = "2005-01-03",
    first_price: float = 100.0,
    overnight: np.ndarray | None = None,
) -> pl.DataFrame:
    """
    Build clean 5-minute bars (the clean_taq output schema) from intraday log returns.

    Inputs:
        log_returns (np.ndarray): days x 80 intraday log increments; NaN past a day's last bar
        start (str): first business day
        first_price (float): price at 09:35 on the first day
        overnight (np.ndarray | None): log return from each day's last price to the next day's first price

    Returns (pl.DataFrame): date, timestamp, close, n_trades, one row per bar.
    """
    n_days = log_returns.shape[0]
    dates = np.busday_offset(np.datetime64(start), np.arange(n_days), roll="forward")
    overnight = np.zeros(n_days) if overnight is None else overnight
    rows = []
    log_p = np.log(first_price)
    for d in range(n_days):
        if d > 0:
            log_p += overnight[d]
        day_r = log_returns[d][~np.isnan(log_returns[d])]
        path = log_p + np.concatenate([[0.0], np.cumsum(day_r)])
        first_bar = np.datetime64(dates[d], "us") + np.timedelta64(9 * 60 + 35, "m")
        for i, lp in enumerate(path):
            ts = (first_bar + np.timedelta64(5 * i, "m")).astype("datetime64[us]")
            rows.append((dates[d].item(), ts.item(), float(np.exp(lp)), 10))
        log_p = path[-1]
    return pl.DataFrame(
        rows, schema=["date", "timestamp", "close", "n_trades"], orient="row"
    ).with_columns(
        pl.col("date").cast(pl.Date), pl.col("timestamp").cast(pl.Datetime("us"))
    )


NO_DIVIDENDS = pl.DataFrame(
    {"date": [], "dividend": []}, schema={"date": pl.Date, "dividend": pl.Float64}
)


def test_realized_variance_is_continuous_plus_right_and_left_jump_variation():
    rng = np.random.default_rng(0)
    r = rng.normal(0, 0.001, size=(30, 80))
    r[10, 40] = 0.02  # a clear positive jump
    r[20, 5] = -0.02  # a clear negative jump
    panel = build_p_panel(make_bars(r), NO_DIVIDENDS)
    daily = panel.daily
    np.testing.assert_allclose(
        daily["rv"].to_numpy(),
        (daily["cv"] + daily["rjv"] + daily["ljv"]).to_numpy(),
        rtol=1e-12,
    )
    np.testing.assert_allclose(daily["rv"].to_numpy(), (r**2).sum(axis=1), rtol=1e-9)


def u_shape(n: int = 80) -> np.ndarray:
    """
    A known U-shaped intraday variance pattern with mean 1.

    Inputs:
        n (int): number of 5-minute increments per day

    Returns (np.ndarray): the true time-of-day factor, length n.
    """
    x = np.linspace(-1, 1, n)
    tod = 0.6 + 1.2 * x**2
    return tod / tod.mean()


def diffusion(n_days: int, seed: int, daily_var: float = 1e-4) -> np.ndarray:
    """
    Simulate intraday log increments with the known U-shaped variance pattern.

    Inputs:
        n_days (int): number of days
        seed (int): random seed
        daily_var (float): variance of a full day's diffusive return

    Returns (np.ndarray): days x 80 increments.
    """
    rng = np.random.default_rng(seed)
    return rng.normal(size=(n_days, 80)) * np.sqrt(daily_var * u_shape() / 80)


def add_jumps(r: np.ndarray, n_jumps: int, size: float, seed: int) -> np.ndarray:
    """
    Add jumps of +-size at random (day, bar) positions.

    Inputs:
        r (np.ndarray): days x 80 increments
        n_jumps (int): number of jumps
        size (float): absolute jump size in log price
        seed (int): random seed

    Returns (np.ndarray): a copy of r with the jumps added.
    """
    rng = np.random.default_rng(seed)
    out = r.copy()
    days = rng.choice(r.shape[0], size=n_jumps, replace=False)
    out[days, rng.integers(0, 80, size=n_jumps)] += rng.choice([-1, 1], n_jumps) * size
    return out


def test_time_of_day_factor_is_the_intraday_variance_pattern():
    # With the truncation far away, TOD_i is bar i's mean squared return relative
    # to the average bar, i.e. the true pattern up to sampling error (~1% here).
    r = diffusion(20_000, seed=1)
    tod = time_of_day_factor(r, alpha_bar=np.inf)
    np.testing.assert_allclose(tod, u_shape(), rtol=0.05)


def test_time_of_day_factor_screens_out_jumps():
    # The paper's estimator truncates at one level for every bar, which trims some
    # diffusive moves in the busiest bars; that is its design, so here we check only
    # that adding jumps leaves it essentially unchanged.
    r = diffusion(20_000, seed=2)
    r_jumps = add_jumps(r, n_jumps=400, size=0.01, seed=3)
    clean = time_of_day_factor(r, bipower_alpha_bar(r))
    with_jumps = time_of_day_factor(r_jumps, bipower_alpha_bar(r_jumps))
    np.testing.assert_allclose(with_jumps, clean, rtol=0.02)


def test_jump_threshold_follows_the_previous_days_continuous_variation():
    # Daily volatility 1% for 20 days, ramps up 25%/day to ~9%, stays there, then
    # one calm day. A 2% move is a jump after a calm day (threshold ~0.35%) but
    # continuous right after the volatile stretch (threshold ~3%).
    rng = np.random.default_rng(4)
    daily_sd = np.r_[
        np.full(20, 0.01), 0.01 * 1.25 ** np.arange(1, 11), np.full(5, 0.093), 0.01
    ]
    r = rng.normal(size=(len(daily_sd), 80)) * daily_sd[:, None] / np.sqrt(80)
    calm_day, day_after_volatile = 10, len(daily_sd) - 1
    r[calm_day, 40] = 0.02
    r[day_after_volatile, 40] = 0.02
    daily = build_p_panel(make_bars(r), NO_DIVIDENDS).daily
    assert daily["rjv"][calm_day] == pytest.approx(0.02**2, rel=1e-9)
    assert daily["rjv"][day_after_volatile] == 0


def test_early_close_days_are_flagged_and_left_out_of_the_time_of_day_factor():
    r_full = diffusion(200, seed=5)
    half_days = diffusion(3, seed=6)
    half_days[:, 44:] = np.nan  # 13:15 ET close: 45 prices, 44 increments
    r_mixed = np.vstack(
        [r_full[:50], half_days[:1], r_full[50:120], half_days[1:], r_full[120:]]
    )
    full_only = build_p_panel(make_bars(r_full), NO_DIVIDENDS)
    mixed = build_p_panel(make_bars(r_mixed), NO_DIVIDENDS)
    np.testing.assert_allclose(
        mixed.tod["tod"].to_numpy(), full_only.tod["tod"].to_numpy(), rtol=1e-12
    )
    assert mixed.daily["early_close"].sum() == 3
    assert mixed.daily.filter(pl.col("early_close"))["n_increments"].to_list() == [
        44,
        44,
        44,
    ]


def test_day_after_an_early_close_is_not_held_to_a_lower_threshold():
    # Every bar moves exactly +-1%/sqrt(80), so a full day's CV is 1e-4, TOD = 1 and
    # the threshold is 3 * 0.01 * Delta_n^0.49 ~ 0.35%. A half day has about half the
    # CV; unscaled, the next day's threshold would drop to ~0.26% and the 0.30% move
    # below would be called a jump.
    # 200 days keep the two planted moves from moving TOD much (TOD_40 ~ 1.06).
    signs = np.where(np.arange(80) % 2 == 0, 1.0, -1.0)
    r = np.tile(signs * 0.01 / np.sqrt(80), (200, 1))
    r[100, 44:] = np.nan  # early close on day 100
    r[101, 40] = 0.003  # day after the early close
    r[150, 40] = 0.003  # same move after a full day
    daily = build_p_panel(make_bars(r), NO_DIVIDENDS).daily
    assert daily["rjv"][150] == 0
    assert daily["rjv"][101] == 0


def test_overnight_return_runs_from_the_previous_last_price_to_the_first_price():
    r = diffusion(4, seed=7)
    r[1, 44:] = np.nan  # day 1 closes early, so day 2's overnight starts at 13:15
    overnight = np.array([0.0, 0.004, -0.012, 0.007])
    daily = build_p_panel(make_bars(r, overnight=overnight), NO_DIVIDENDS).daily
    assert daily["r_on"][0] is None
    np.testing.assert_allclose(daily["r_on"].to_numpy()[1:], overnight[1:], rtol=1e-9)
    np.testing.assert_allclose(
        daily["r_on_sq"].to_numpy()[1:], overnight[1:] ** 2, rtol=1e-9
    )


def test_dividend_is_added_back_to_the_overnight_return_on_the_ex_date():
    # No overnight moves except that on day 2 SPY goes ex a $0.50 dividend.
    r = diffusion(4, seed=8)
    last_before_ex = 120.0 * np.exp(r[:2].sum())
    overnight = np.array(
        [0.0, 0.0, np.log((last_before_ex - 0.5) / last_before_ex), 0.0]
    )
    bars = make_bars(r, first_price=120.0, overnight=overnight)
    ex_date = bars["date"].unique().sort()[2]
    dividends = pl.DataFrame({"date": [ex_date], "dividend": [0.5]})
    daily = build_p_panel(bars, dividends).daily
    np.testing.assert_allclose(daily["r_on"].to_numpy()[1:], 0.0, atol=1e-12)


def test_time_of_day_factor_is_estimated_on_the_estimation_window_only():
    # Later days have a flat (not U-shaped) pattern; they get realized measures but
    # do not enter TOD when the estimation window ends before them.
    r_window = diffusion(300, seed=9)
    r_later = np.random.default_rng(10).normal(0, 0.01 / np.sqrt(80), size=(100, 80))
    bars_window = make_bars(r_window)
    bars_all = make_bars(np.vstack([r_window, r_later]))
    window_end = bars_window["date"].max()
    window_only = build_p_panel(bars_window, NO_DIVIDENDS)
    full_sample = build_p_panel(bars_all, NO_DIVIDENDS, est_end=window_end)
    np.testing.assert_allclose(
        full_sample.tod["tod"].to_numpy(), window_only.tod["tod"].to_numpy(), rtol=1e-12
    )
    assert full_sample.daily.height == 400


def test_increments_table_reconciles_with_the_daily_jump_variation():
    r = add_jumps(diffusion(60, seed=11), n_jumps=8, size=0.01, seed=12)
    r[30, 44:] = np.nan
    bars = make_bars(r).with_columns(
        pl.when(pl.int_range(pl.len()) % 97 == 5)
        .then(0)
        .otherwise(pl.col("n_trades"))
        .alias("n_trades")
    )
    panel = build_p_panel(bars, NO_DIVIDENDS)
    inc = panel.increments
    assert inc.height == int((~np.isnan(r)).sum())
    by_day = inc.group_by("date").agg(
        (pl.col("r") ** 2).filter(pl.col("jump") == 1).sum().alias("rjv"),
        (pl.col("r") ** 2).filter(pl.col("jump") == -1).sum().alias("ljv"),
        (pl.col("n_trades") == 0).sum().alias("n_filled_bars"),
    )
    joined = panel.daily.join(by_day, on="date", suffix="_inc")
    np.testing.assert_allclose(
        joined["rjv"].to_numpy(), joined["rjv_inc"].to_numpy(), rtol=1e-12
    )
    np.testing.assert_allclose(
        joined["ljv"].to_numpy(), joined["ljv_inc"].to_numpy(), rtol=1e-12
    )
    assert (joined["n_filled_bars"] == joined["n_filled_bars_inc"]).all()
    assert (inc["alpha"] > 0).all()
