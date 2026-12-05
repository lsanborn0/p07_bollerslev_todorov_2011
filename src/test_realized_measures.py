"""
Unit tests for the P panel (realized measures and time-of-day factor).

All inputs are synthetic, so these run everywhere, including GitHub Actions.
Each test states one property the paper's definitions imply (Section III.A,
eqs. 22-26; Appendix B, eq. A10) and checks it through the public interface.
"""

import numpy as np
import pandas as pd
import pytest

from realized_measures import (
    DELTA_N,
    VARPI,
    bipower_alpha_bar,
    build_p_panel,
    join_panels,
    jump_thresholds,
    p_panel_paths,
    time_of_day_factor,
)

FULL_DAY_PRICES = 81  # 09:35 ... 16:15 ET


def make_bars(
    log_returns: np.ndarray,
    start: str = "2005-01-03",
    first_price: float = 100.0,
    overnight: np.ndarray | None = None,
) -> pd.DataFrame:
    """
    Build clean 5-minute bars (the clean_taq output schema) from intraday log returns.

    Inputs:
        log_returns (np.ndarray): days x 80 intraday log increments; NaN past a day's last bar
        start (str): first business day
        first_price (float): price at 09:35 on the first day
        overnight (np.ndarray | None): log return from each day's last price to the next day's first price

    Returns (pd.DataFrame): date, timestamp, close, n_trades, one row per bar.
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
            rows.append(
                (pd.Timestamp(dates[d]), pd.Timestamp(ts), float(np.exp(lp)), 10)
            )
        log_p = path[-1]
    return pd.DataFrame(rows, columns=["date", "timestamp", "close", "n_trades"])


NO_DIVIDENDS = pd.DataFrame(
    {"date": pd.to_datetime([]), "dividend": pd.Series([], dtype=float)}
)


def test_realized_variance_is_continuous_plus_right_and_left_jump_variation() -> None:
    """
    RV splits exactly into CV + RJV + LJV, and RV is the day's sum of squared increments.

    Returns (None): asserts; fails the test otherwise.
    """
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


def test_time_of_day_factor_is_the_intraday_variance_pattern() -> None:
    """
    Without truncation, TOD recovers a known U-shaped intraday variance pattern.

    Returns (None): asserts; fails the test otherwise.
    """
    # With the truncation far away, TOD_i is bar i's mean squared return relative
    # to the average bar, i.e. the true pattern up to sampling error (~1% here).
    r = diffusion(20_000, seed=1)
    tod = time_of_day_factor(r, alpha_bar=np.inf)
    np.testing.assert_allclose(tod, u_shape(), rtol=0.05)


def test_time_of_day_factor_screens_out_jumps() -> None:
    """
    Adding jumps leaves the (truncated) TOD essentially unchanged.

    Returns (None): asserts; fails the test otherwise.
    """
    # The paper's estimator truncates at one level for every bar, which trims some
    # diffusive moves in the busiest bars; that is its design, so here we check only
    # that adding jumps leaves it essentially unchanged.
    r = diffusion(20_000, seed=2)
    r_jumps = add_jumps(r, n_jumps=400, size=0.01, seed=3)
    clean = time_of_day_factor(r, bipower_alpha_bar(r))
    with_jumps = time_of_day_factor(r_jumps, bipower_alpha_bar(r_jumps))
    np.testing.assert_allclose(with_jumps, clean, rtol=0.02)


def test_jump_threshold_follows_the_previous_days_continuous_variation() -> None:
    """
    The same 2% move is a jump after a calm day but not after a volatile stretch.

    Returns (None): asserts; fails the test otherwise.
    """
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
    assert daily["rjv"].iloc[calm_day] == pytest.approx(0.02**2, rel=1e-9)
    assert daily["rjv"].iloc[day_after_volatile] == 0


def test_early_close_days_are_flagged_and_left_out_of_the_time_of_day_factor() -> None:
    """
    Early-close days are flagged, keep their 44 increments, and do not enter TOD.

    Returns (None): asserts; fails the test otherwise.
    """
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
    early = mixed.daily.loc[mixed.daily["early_close"], "n_increments"]
    assert early.tolist() == [44, 44, 44]


def test_day_after_an_early_close_is_not_held_to_a_lower_threshold() -> None:
    """
    A half day's CV is scaled up, so the next day's threshold is not too low.

    Returns (None): asserts; fails the test otherwise.
    """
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
    assert daily["rjv"].iloc[150] == 0
    assert daily["rjv"].iloc[101] == 0


def test_overnight_return_runs_from_the_previous_last_price_to_the_first_price() -> (
    None
):
    """
    r_on runs from the previous day's last price (13:15 after an early close) to 09:35.

    Returns (None): asserts; fails the test otherwise.
    """
    r = diffusion(4, seed=7)
    r[1, 44:] = np.nan  # day 1 closes early, so day 2's overnight starts at 13:15
    overnight = np.array([0.0, 0.004, -0.012, 0.007])
    daily = build_p_panel(make_bars(r, overnight=overnight), NO_DIVIDENDS).daily
    assert pd.isna(daily["r_on"].iloc[0])
    np.testing.assert_allclose(daily["r_on"].to_numpy()[1:], overnight[1:], rtol=1e-9)
    np.testing.assert_allclose(
        daily["r_on_sq"].to_numpy()[1:], overnight[1:] ** 2, rtol=1e-9
    )


def test_dividend_is_added_back_to_the_overnight_return_on_the_ex_date() -> None:
    """
    On an ex-date the dividend is added back, so the price drop is not an overnight return.

    Returns (None): asserts; fails the test otherwise.
    """
    # No overnight moves except that on day 2 SPY goes ex a $0.50 dividend.
    r = diffusion(4, seed=8)
    last_before_ex = 120.0 * np.exp(r[:2].sum())
    overnight = np.array(
        [0.0, 0.0, np.log((last_before_ex - 0.5) / last_before_ex), 0.0]
    )
    bars = make_bars(r, first_price=120.0, overnight=overnight)
    ex_date = sorted(bars["date"].unique())[2]
    dividends = pd.DataFrame({"date": [ex_date], "dividend": [0.5]})
    daily = build_p_panel(bars, dividends).daily
    np.testing.assert_allclose(daily["r_on"].to_numpy()[1:], 0.0, atol=1e-12)


def test_time_of_day_factor_is_estimated_on_the_estimation_window_only() -> None:
    """
    Days after the estimation window get realized measures but do not enter TOD.

    Returns (None): asserts; fails the test otherwise.
    """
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
    assert len(full_sample.daily) == 400


def test_increments_table_reconciles_with_the_daily_jump_variation() -> None:
    """
    The increments table's jump flags and trade counts add up to the daily table.

    Returns (None): asserts; fails the test otherwise.
    """
    r = add_jumps(diffusion(60, seed=11), n_jumps=8, size=0.01, seed=12)
    r[30, 44:] = np.nan
    bars = make_bars(r)
    bars.loc[np.arange(len(bars)) % 97 == 5, "n_trades"] = 0
    panel = build_p_panel(bars, NO_DIVIDENDS)
    inc = panel.increments
    assert len(inc) == int((~np.isnan(r)).sum())
    sq = inc["r"] ** 2
    by_day = (
        pd.DataFrame(
            {
                "date": inc["date"],
                "rjv": sq.where(inc["jump"] == 1, 0.0),
                "ljv": sq.where(inc["jump"] == -1, 0.0),
            }
        )
        .groupby("date", as_index=False)
        .sum()
    )
    joined = panel.daily.merge(by_day, on="date", suffixes=("", "_inc"))
    np.testing.assert_allclose(
        joined["rjv"].to_numpy(), joined["rjv_inc"].to_numpy(), rtol=1e-12
    )
    np.testing.assert_allclose(
        joined["ljv"].to_numpy(), joined["ljv_inc"].to_numpy(), rtol=1e-12
    )
    # Filled bars are counted over every bar, the opening one included.
    filled = (bars["n_trades"] == 0).groupby(bars["date"]).sum()
    assert (panel.daily.set_index("date")["n_filled_bars"] == filled).all()
    assert (inc["alpha"] > 0).all()


def test_a_day_without_continuous_variation_does_not_zero_later_thresholds() -> None:
    """
    A day whose CV is zero (e.g. one with trades in a single bar, so every
    increment is 0) must not set the next day's threshold to 0, which would flag
    every later move as a jump. That day's successor falls back to alpha-bar.

    Returns (None): asserts on the thresholds.
    """
    rng = np.random.default_rng(3)
    r = rng.normal(0, 0.001, size=(4, 80))
    r[1] = 0.0  # no variation at all on day 2
    tod = np.ones(80)
    alpha_bar = 0.01
    alpha, cv = jump_thresholds(r, tod, alpha_bar)
    assert cv[1] == 0.0
    np.testing.assert_allclose(alpha[2], alpha_bar * DELTA_N**VARPI)
    assert cv[2] > 0 and (alpha[3] > 0).all()


def test_daily_trade_and_filled_bar_counts_include_the_opening_bar() -> None:
    """
    The 09:35 price comes from the 09:30-09:35 bar, which starts no increment
    but is part of the day's trading: its trades count, and so does an empty one.

    Returns (None): asserts on the daily counts.
    """
    r = np.random.default_rng(4).normal(0, 0.001, size=(3, 80))
    bars = make_bars(r)
    opening_of_day_2 = bars.index[bars["date"] == bars["date"].unique()[1]][0]
    bars.loc[opening_of_day_2, "n_trades"] = 0
    daily = build_p_panel(bars, NO_DIVIDENDS).daily
    assert daily["n_filled_bars"].tolist() == [0, 1, 0]
    assert daily["n_trades"].tolist() == [
        10 * FULL_DAY_PRICES,
        10 * 80,
        10 * FULL_DAY_PRICES,
    ]


def test_update_panel_is_written_to_its_own_folder() -> None:
    """
    The update panel (2009 onward) has its own folder, so building it never
    overwrites the replication panel.

    Returns (None): asserts; fails the test otherwise.
    """
    replication, update = p_panel_paths(), p_panel_paths(update=True)
    assert set(replication) == set(update)
    for name in replication:
        assert replication[name].name == update[name].name
        assert replication[name].parent != update[name].parent


def test_joined_panel_runs_from_the_replication_into_the_update() -> None:
    """
    Joining the replication and update panels stacks their days in date order
    (the update's first day follows the replication's last) and refuses panels
    whose days overlap.

    Returns (None): asserts; fails the test otherwise.
    """
    rng = np.random.default_rng(0)
    first = build_p_panel(make_bars(0.001 * rng.standard_normal((3, 80))), NO_DIVIDENDS)
    second = build_p_panel(
        make_bars(0.001 * rng.standard_normal((2, 80)), start="2009-01-02"),
        NO_DIVIDENDS,
    )
    joined = join_panels(second, first)  # order of the arguments does not matter
    days = joined.daily["date"]
    assert days.is_monotonic_increasing and len(days) == 5
    assert days.iloc[3] == pd.Timestamp("2009-01-02")
    assert joined.increments["date"].is_monotonic_increasing
    assert len(joined.increments) == len(first.increments) + len(second.increments)
    with pytest.raises(ValueError):
        join_panels(first, first)


def test_days_before_keep_from_serve_only_as_the_previous_day() -> None:
    """
    With keep_from, earlier days in the bars set the first kept day's overnight
    return and jump threshold (from CV_{t-1}) but are not returned: the kept days
    equal the same days of a build on all the bars.

    Returns (None): asserts; fails the test otherwise.
    """
    rng = np.random.default_rng(3)
    bars = make_bars(0.001 * rng.standard_normal((4, 80)), overnight=np.full(4, 0.002))
    days = sorted(bars["date"].unique())
    full = build_p_panel(bars, NO_DIVIDENDS, est_start=days[1])
    kept = build_p_panel(bars, NO_DIVIDENDS, est_start=days[1], keep_from=days[1])
    assert kept.daily["date"].tolist() == days[1:]
    assert (
        kept.daily["r_on"].notna().all()
    )  # the first kept day has its overnight return
    pd.testing.assert_frame_equal(
        kept.daily.reset_index(drop=True),
        full.daily[full.daily["date"] >= days[1]].reset_index(drop=True),
    )
    pd.testing.assert_frame_equal(
        kept.increments.reset_index(drop=True),
        full.increments[full.increments["date"] >= days[1]].reset_index(drop=True),
    )
