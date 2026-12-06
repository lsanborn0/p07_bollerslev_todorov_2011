"""Tests of the live monitor's P side and the index: unit tests, and data validation.

Unit tests check the code against inputs built here (they run in GitHub Actions):
the futures contract calendar and price grid, the roll-day overnight return, the
realized measures, the sign of the index, and the frozen parameters.

Data validation checks the pulled data against independent facts and sources. These
tests skip unless the pipeline has built the data (``doit fill_history``), and the
comparison with the replication's SPY panel also needs the TAQ-based panel
(``_data/p_panel_live/``, through LIVE_SPY_END_DATE). Their tolerances are in ``monitor_tolerances.py``.
"""

from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from clean_databento_futures import clean_es_futures, futures_price_at_close
from monitor_measures import (
    HISTORY_COLUMNS,
    compute_history,
    investor_fears_index,
    missing_sessions,
    p_daily_measures,
    screen_days,
)
from monitor_parameters import PARAMETERS_PATH, load_monitor_parameters
from monitor_tolerances import (
    CV_RATIO_BOUNDS,
    MAX_ABS_OVERNIGHT_RETURN,
    MAX_PARITY_GAP,
    MIN_CV_CORRELATION,
    MIN_OVERLAP_DAYS,
    MIN_OVERNIGHT_CORRELATION,
    MIN_SHARE_WITHIN_PARITY_GAP,
    ROLL_DAYS_BEFORE_EXPIRY,
)
from pull_databento_futures import (
    grid_prices,
    grid_times,
    quarterly_contracts,
    third_friday,
)
from settings import config

DATA_DIR = Path(config("DATA_DIR"))
OUTPUT_DIR = Path(config("OUTPUT_DIR"))


def ts(text):
    return pd.Timestamp(text, tz="UTC")


## Futures: contracts, grid, prices


def test_quarterly_contracts_are_the_next_three_unexpired_ones():
    assert quarterly_contracts("2025-09-15") == ["ESU5", "ESZ5", "ESH6"]
    assert (
        quarterly_contracts("2025-09-19")[0] == "ESU5"
    )  # still listed on its expiry day
    assert quarterly_contracts("2025-09-22")[0] == "ESZ5"
    assert quarterly_contracts("2025-12-30")[:2] == ["ESH6", "ESM6"]


def test_grid_has_81_prices_on_a_full_day_and_fewer_on_an_early_close():
    full = grid_times("2025-09-15")
    assert len(full) == 81
    assert (full[0], full[-1]) == (ts("2025-09-15 13:35"), ts("2025-09-15 20:15"))
    assert (
        len(grid_times("2025-11-28")) == 45
    )  # day after Thanksgiving: NYSE closes 1 p.m. ET
    assert grid_times("2025-12-25") == []


def test_grid_price_is_the_close_of_the_last_bar_that_ended_at_or_before():
    times = [ts("2025-09-15 13:35"), ts("2025-09-15 13:40")]
    bars = pd.DataFrame(
        {
            "ts_event": [
                ts("2025-09-15 13:34"),
                ts("2025-09-15 13:35"),
                ts("2025-09-15 13:39"),
            ],
            "symbol": "ESU5",
            "close": [100.0, 101.0, 102.0],
            "volume": [5, 6, 7],
        }
    )
    out = grid_prices(bars, ["ESU5", "ESZ5"], "2025-09-15", times)
    u = out[out["symbol"] == "ESU5"]
    # the 13:34 bar ended at 13:35 and sets the 13:35 price; the 13:39 bar sets 13:40
    assert u["close"].tolist() == [100.0, 102.0]
    assert out[out["symbol"] == "ESZ5"]["close"].isna().all()  # no bars: no price


def test_third_friday():
    assert str(third_friday(2026, 3).date()) == "2026-03-20"


def test_futures_price_is_looked_up_at_the_close_for_the_options_underlying():
    from pull_databento import close_time_utc

    day = pd.Timestamp("2025-09-15")
    close = close_time_utc("2025-09-15")
    prices = pd.DataFrame(
        {
            "date": day,
            "symbol": ["ESU5", "ESZ5", "ESZ5"],
            "time": [close, close, close - pd.Timedelta(minutes=5)],
            "close": [6600.0, 6660.0, 6650.0],
        }
    )
    out = futures_price_at_close(
        pd.Series([day, day]), pd.Series(["ESZ5", "ESH6"]), prices
    )
    assert out.iloc[0] == 6660.0 and np.isnan(out.iloc[1])  # ESH6 has no price


def prices_for(date, symbol, rank, volume, first, last):
    return pd.DataFrame(
        {
            "date": pd.Timestamp(date),
            "symbol": symbol,
            "rank": rank,
            "volume": volume,
            "time": [ts(f"{date} 13:35"), ts(f"{date} 20:15")],
            "close": [first, last],
        }
    )


def test_overnight_return_compares_the_same_contract_across_a_roll():
    """The new front contract's price a few dozen points above the old one's must not
    enter the return: on the roll day the overnight return is Z's, Z to Z."""
    prices = pd.concat(
        [
            prices_for("2025-09-12", "ESU5", 0, 9e5, 6600.0, 6590.0),
            prices_for("2025-09-12", "ESZ5", 1, 8e4, 6660.0, 6650.0),
            prices_for("2025-09-15", "ESU5", 0, 3e5, 6595.0, 6600.0),
            prices_for("2025-09-15", "ESZ5", 1, 6e5, 6655.0, 6660.0),
        ]
    )
    bars, overnight = clean_es_futures(prices)
    assert overnight["contract"].tolist() == ["ESU5", "ESZ5"]
    assert np.isnan(overnight["r_on"].iloc[0])  # no previous session
    assert overnight["r_on"].iloc[1] == pytest.approx(np.log(6655.0 / 6650.0))
    assert bars.groupby("date")["contract"].first().tolist() == ["ESU5", "ESZ5"]


## Realized measures with fixed thresholds


def synthetic_bars(n_days=4, jump_day=2, jump=0.01, seed=0):
    rng = np.random.default_rng(seed)
    dates = pd.bdate_range("2025-09-02", periods=n_days)
    frames = []
    for i, day in enumerate(dates):
        r = rng.normal(0, 0.0004, 80)
        if i == jump_day:
            r[40] = jump
        price = 6500 * np.exp(np.r_[0.0, np.cumsum(r)])
        frames.append(
            pd.DataFrame(
                {
                    "date": day,
                    "timestamp": pd.date_range(
                        f"{day:%Y-%m-%d} 13:35", periods=81, freq="5min", tz="UTC"
                    ),
                    "contract": "ESU5",
                    "close": price,
                }
            )
        )
    bars = pd.concat(frames, ignore_index=True)
    overnight = pd.DataFrame({"date": dates, "r_on": 0.001, "r_on_sq": 1e-6})
    return bars, overnight


def test_realized_measures_split_variance_and_flag_a_jump():
    bars, overnight = synthetic_bars()
    daily = p_daily_measures(bars, overnight, np.ones(80), alpha_bar=0.03)
    assert len(daily) == 4 and (daily["n_increments"] == 80).all()
    assert np.allclose(daily["rv"], daily["cv"] + daily["rjv"] + daily["ljv"])
    jump_day = daily.iloc[2]
    assert jump_day["rjv"] == pytest.approx(0.01**2, rel=0.05)  # the jump is not in CV
    assert (daily.drop(index=2)["rjv"] == 0).all()
    assert daily["r_on_sq"].eq(1e-6).all()


def test_early_close_day_has_fewer_increments():
    bars, overnight = synthetic_bars(n_days=2, jump_day=-1)
    cut = bars["date"] == bars["date"].max()
    short = pd.concat([bars[~cut], bars[cut].iloc[:49]])
    daily = p_daily_measures(short, overnight, np.ones(80), alpha_bar=0.03)
    assert daily["n_increments"].tolist() == [80, 48]
    assert daily["early_close"].tolist() == [False, True]


## The index


def test_index_is_the_papers_left_minus_right_premium_measured_as_p_minus_q():
    premia = pd.DataFrame(
        {
            "date": pd.bdate_range("2025-09-01", periods=30),
            "vrp_q_left": 0.020,
            "vrp_p_left": 0.001,
            "vrp_q_right": 0.004,
            "vrp_p_right": 0.001,
        }
    )
    out = investor_fears_index(premia)
    # eq. 32: VRP^- - VRP^+ with VRP = P - Q: (0.001 - 0.020) - (0.001 - 0.004) = -0.016
    assert out["fi"].iloc[0] == pytest.approx(-0.016)
    assert out["fi_ma22"].isna().sum() == 21 and out["fi_ma22"].iloc[
        -1
    ] == pytest.approx(-0.016)


def test_screen_excludes_days_with_too_few_puts_or_calls():
    q = pd.DataFrame(
        {
            "date": pd.bdate_range("2025-09-02", periods=3),
            "n_puts": [100, 5, 100],
            "n_calls": [50, 50, 9],
        }
    )
    kept, excluded = screen_days(q)
    assert kept["date"].tolist() == [q["date"].iloc[0]]
    assert excluded["date"].tolist() == q["date"].iloc[1:].tolist()
    assert set(excluded["reason"]) == {"fewer than 10 puts or calls"}


def test_sessions_with_no_option_quotes_are_listed_as_excluded():
    # Sep 1, 2025 is Labor Day: not a session, so not missing; Sep 3 has no quotes
    out = missing_sessions(
        pd.to_datetime(["2025-09-02", "2025-09-04"]), "2025-09-01", "2025-09-04"
    )
    assert out["date"].tolist() == [pd.Timestamp("2025-09-03")]
    assert out["reason"].tolist() == ["no option quotes"]
    assert out[["n_puts", "n_calls"]].iloc[0].tolist() == [0, 0]


def test_frozen_parameters_have_the_expected_shapes():
    params = load_monitor_parameters(PARAMETERS_PATH)
    assert params["tod"].shape == (80,) and params["tod"].mean() == pytest.approx(
        1.0, abs=0.05
    )
    assert params["alpha_bar"] > 0
    assert params["var"]["A0"].shape == (4,)
    assert all(params["var"][m].shape == (4, 4) for m in ("A1", "A5", "A22"))
    for side in ("left", "right"):
        assert (
            params["p_params"][(side, "xi")] > 0
            and params["q_params"][(side, "xi")] > 0
        )
        assert (
            params["p_params"][(side, "sigma")] > 0
            and params["q_params"][(side, "sigma")] > 0
        )
    assert 0 < params["p_params"][("both", "pi")] < 1


def test_history_from_synthetic_inputs_has_the_documented_columns():
    params = load_monitor_parameters(PARAMETERS_PATH)
    dates = pd.bdate_range("2025-06-02", periods=70)
    rng = np.random.default_rng(1)
    p_daily = pd.DataFrame(
        {
            "date": dates,
            "cv": rng.uniform(0.5e-4, 1.5e-4, 70),
            "rjv": rng.uniform(0, 1e-6, 70),
            "ljv": rng.uniform(0, 1e-6, 70),
            "r_on_sq": rng.uniform(0, 5e-5, 70),
        }
    )
    q_dates = dates[-30:]
    q = pd.DataFrame(
        {
            "date": q_dates,
            "exdate": q_dates + pd.Timedelta(days=15),
            "bus_days_to_settlement": 10,
            "forward": 6500.0,
            "RT": 0.0010,
            "LT": 0.0200,
            "QV": 0.035,
        }
    )
    out = compute_history(q, p_daily, params, start=q_dates[0])
    assert out.columns.tolist() == HISTORY_COLUMNS
    assert len(out) == 30 and out["date"].is_monotonic_increasing
    assert (out["fi"] < 0).all()  # LT^Q far above RT^Q: the left premium is the larger
    assert out["fi_ma22"].notna().sum() == 30 - 21


## Data validation (needs `doit fill_history`)

HISTORY = OUTPUT_DIR / "monitor_history.csv"
BARS = DATA_DIR / "databento" / "es_futures_bars.parquet"
OVERNIGHT = DATA_DIR / "databento" / "es_futures_overnight.parquet"
SPY_PANEL = DATA_DIR / "p_panel_live" / "daily_realized.parquet"
needs_history = pytest.mark.skipif(
    not (HISTORY.exists() and OVERNIGHT.exists()),
    reason="run `doit fill_history` first (needs Databento)",
)
needs_spy = pytest.mark.skipif(
    not (SPY_PANEL.exists() and BARS.exists()),
    reason="needs the live SPY panel (`doit p_panel_live`) and `doit fill_history`",
)


@needs_history
def test_history_is_complete_and_the_left_tail_is_priced_above_the_right():
    h = pd.read_csv(HISTORY, parse_dates=["date", "exdate"])
    assert h["date"].is_unique and h["date"].is_monotonic_increasing
    assert h["date"].min() >= pd.Timestamp(config("LIVE_START_DATE"))
    assert h[[c for c in HISTORY_COLUMNS if c != "fi_ma22"]].notna().all().all()
    assert np.isfinite(h["fi"]).all()
    # the paper's central finding: the left-tail premium exceeds the right-tail one
    assert h["fi"].median() < 0


@needs_history
def test_puts_reach_the_left_tail_on_every_usable_day():
    """On the days the screens keep, the cleaned puts reach below K/F = 0.9, the level the
    left-tail measure LT^Q(0.9) is read at (otherwise it would be extrapolated from
    strikes nearer the money)."""
    from clean_databento import load_clean_es_options
    from risk_neutral_measures import daily_measures

    clean = load_clean_es_options()
    kept, _ = screen_days(daily_measures(clean))
    puts = clean[(clean["cp_flag"] == "P") & clean["date"].isin(kept["date"])]
    assert (puts.groupby("date")["moneyness"].min() < 0.9).all()


@needs_history
def test_parity_forward_matches_the_traded_future_on_usable_days():
    from clean_databento import load_clean_es_options
    from risk_neutral_measures import daily_measures

    clean = load_clean_es_options()
    kept, _ = screen_days(daily_measures(clean))
    days = (
        clean[clean["date"].isin(kept["date"])]
        .groupby("date")[["forward", "parity_forward"]]
        .first()
    )
    gap = (days["parity_forward"] / days["forward"] - 1).abs()
    assert (gap <= MAX_PARITY_GAP).mean() >= MIN_SHARE_WITHIN_PARITY_GAP


@needs_history
def test_front_contract_rolls_a_week_before_expiry():
    o = pd.read_parquet(OVERNIGHT).sort_values("date")
    changed = o[o["contract"] != o["contract"].shift()].iloc[1:]
    previous = o["contract"].shift().loc[changed.index]
    lo, hi = ROLL_DAYS_BEFORE_EXPIRY
    for date, old in zip(changed["date"], previous):
        month = {"H": 3, "M": 6, "U": 9, "Z": 12}[old[2]]
        expiry = third_friday(2020 + int(old[3]), month)  # ESU5 is September 2025
        assert lo <= (expiry - date).days <= hi, (date, old, expiry)


@needs_history
def test_overnight_returns_are_present_and_plausible():
    o = pd.read_parquet(OVERNIGHT).sort_values("date")
    assert o["r_on"].iloc[1:].notna().all()
    assert o["r_on"].abs().max() < MAX_ABS_OVERNIGHT_RETURN


@needs_spy
def test_emini_realized_measures_agree_with_the_spy_panel():
    from clean_databento_futures import load_es_futures_bars, load_es_futures_overnight

    params = load_monitor_parameters()
    es = p_daily_measures(
        load_es_futures_bars(),
        load_es_futures_overnight(),
        params["tod"],
        params["alpha_bar"],
    )
    spy = pd.read_parquet(SPY_PANEL)
    both = es.merge(spy, on="date", suffixes=("_es", "_spy"))
    assert len(both) >= MIN_OVERLAP_DAYS
    assert both["cv_es"].corr(both["cv_spy"]) >= MIN_CV_CORRELATION
    assert (
        CV_RATIO_BOUNDS[0]
        <= both["cv_es"].mean() / both["cv_spy"].mean()
        <= CV_RATIO_BOUNDS[1]
    )
    both = both.dropna(subset=["r_on_es", "r_on_spy"])
    assert both["r_on_es"].corr(both["r_on_spy"]) >= MIN_OVERNIGHT_CORRELATION


def test_validation_table_reports_a_failed_check_as_not_met():
    from validate_monitor import coverage_by_month, parity_gaps, validation_table

    clean = pd.DataFrame(
        {
            "date": pd.to_datetime(["2025-09-02", "2025-09-03", "2025-09-04"]),
            "forward": [100.0, 100.0, 100.0],
            "parity_forward": [100.0, 101.0, 99.0],  # 0%, +1%, -1% gaps
        }
    )
    usable = ["2025-09-02", "2025-09-03", "2025-09-04"]
    parity = parity_gaps(clean, usable)
    assert parity["gap"].round(4).tolist() == [0.0, 0.01, -0.01]
    assert parity["usable"].all()

    coverage = coverage_by_month("2025-09-02", "2025-09-04", usable, [])
    overnight = pd.DataFrame(
        {
            "date": pd.to_datetime(usable),
            "contract": ["ESU5"] * 3,
            "r_on": [0.001, -0.002, 0.003],
        }
    )
    table = validation_table(coverage, parity, None, pd.Series(dtype=float), overnight)
    parity_row = table[table["Check"].str.startswith("Parity forward")].iloc[0]
    assert parity_row["Met"] == "no"  # only 1 of 3 days is within the tolerance
    assert table.loc[0, "Result"] == "3 of 3"


def test_validation_table_says_when_the_spy_overlap_is_too_short():
    """A SPY panel that ends soon after the monitor starts must show up as a failed
    check with its day count, not as a missing panel or a dropped row."""
    from validate_monitor import coverage_by_month, parity_gaps, validation_table

    days = pd.bdate_range("2025-08-01", periods=MIN_OVERLAP_DAYS - 1)
    clean = pd.DataFrame({"date": days, "forward": 100.0, "parity_forward": 100.0})
    parity = parity_gaps(clean, days)
    coverage = coverage_by_month(days[0], days[-1], days, [])
    overnight = pd.DataFrame({"date": days, "contract": "ESU5", "r_on": 0.001})
    spy_both = pd.DataFrame(
        {"date": days, "cv_es": 1.0, "cv_spy": 1.0, "r_on_es": 0.0, "r_on_spy": 0.0}
    )
    table = validation_table(
        coverage, parity, spy_both, pd.Series(dtype=float), overnight
    )
    spy_rows = table[table["Check"].str.contains("SPY")]
    assert len(spy_rows) == 1
    assert spy_rows.iloc[0]["Met"] == "no"
    assert f"{MIN_OVERLAP_DAYS - 1} days" in spy_rows.iloc[0]["Result"]


def test_roll_timing_counts_days_before_the_old_contracts_expiry():
    from validate_monitor import roll_timing

    overnight = pd.DataFrame(
        {
            "date": pd.to_datetime(["2025-09-12", "2025-09-15"]),
            "contract": ["ESU5", "ESZ5"],
        }
    )
    assert roll_timing(overnight).tolist() == [4.0]  # Sep 15 to the Sep 19 expiry


def test_a_session_without_futures_prices_is_found():
    from monitor_measures import sessions_without_futures

    # 2025-09-01 is Labor Day (not a session); 09-03 has no bars
    have = pd.to_datetime(["2025-09-02", "2025-09-04", "2025-09-05"])
    gaps = sessions_without_futures(have, "2025-09-01", "2025-09-05")
    assert gaps == [pd.Timestamp("2025-09-03")]


def test_a_day_whose_first_price_is_missing_is_dropped_not_skipped_over():
    times = pd.date_range("2025-09-02 14:35", periods=3, freq="5min", tz="UTC")
    prices = pd.DataFrame(
        {
            "date": pd.Timestamp("2025-09-02"),
            "symbol": "ESU5",
            "rank": 0,
            "volume": 1.0,
            "time": times,
            "close": [np.nan, 6400.0, 6401.0],  # .first() would skip the NaN
        }
    )
    bars, _ = clean_es_futures(prices)
    assert bars.empty
