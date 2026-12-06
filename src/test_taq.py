"""Tests for the SPY 5-minute bars pulled from TAQ.

Unit tests check our code against inputs we construct. The data tests check the
pulled bars against independent facts: the NYSE trading calendar, the SPX index
level from OptionMetrics, and known market events. Tolerances were fixed before
the comparisons were first run. Data tests skip when the bars have not been
pulled (for example in GitHub Actions).
"""

from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from clean_optionmetrics import trading_days
from clean_taq import clean_bars, last_bar_times, session_closes
from pull_taq import (
    END_DATE,
    SPY_START_DATE,
    bins_to_timestamp,
    live_months,
    load_bars,
    month_query,
    taq_file_path,
    taq_months,
    update_months,
)
from settings import config

DATA_DIR = Path(config("DATA_DIR"))

## Tolerances (fixed in advance)
FULL_DAY_BARS = 81  # 09:35 ... 16:15, the paper's 81 prices per day
EARLY_CLOSE_BARS = 45  # 09:35 ... 13:15
# SPY trades at roughly SPX/10; fees, accrued dividends and ex-dividend days keep the
# ratio within a fraction of a percent.
MEDIAN_SPY_SPX_DEVIATION = 0.005
MAX_SPY_SPX_DEVIATION = 0.02
# No 5-minute SPY move in 2003-2008 comes close to 5%; larger values mean a bad print.
MAX_ABS_5MIN_RETURN = 0.05
# 2008-10-13 was one of the most volatile days of the crisis.
ANCHOR_DAY = "2008-10-13"
ANCHOR_RV_MULTIPLE = 5


########################################################
## Unit tests (no data needed)
########################################################


def test_taq_months_covers_partial_first_and_last_month():
    months = taq_months("2003-09-10", "2004-02-28")
    assert months[0] == (2003, 9)
    assert months[-1] == (2004, 2)
    assert len(months) == 6


def test_live_months_continue_the_update_through_the_live_spy_end():
    """The live monitor's SPY check needs SPY after the update's end. Those months start
    the month after the update's last one, so no month file belongs to both, and run
    through LIVE_SPY_END_DATE's month."""
    live, update = live_months(), update_months()
    year, month = update[-1]
    assert live[0] == ((year, month + 1) if month < 12 else (year + 1, 1))
    end = pd.Timestamp(config("LIVE_SPY_END_DATE"))
    assert live[-1] == (end.year, end.month)
    assert not set(live) & set(update)


def test_taq_file_path_is_hive_partitioned():
    path = taq_file_path(2004, 3, data_dir="data")
    assert path.parts[-3:] == ("year=2004", "month=03", "bars.parquet")


def test_bins_to_timestamp_converts_bar_end_times():
    date = pd.Series(pd.to_datetime(["2004-03-16", "2004-03-16"]))
    bins = pd.Series([115, 195])  # 09:35 and 16:15
    out = bins_to_timestamp(date, bins)
    assert out.dt.strftime("%H:%M").tolist() == ["09:35", "16:15"]


def test_month_query_joins_each_day_and_applies_trade_filters():
    sql = month_query(2004, ["ctm_20040315", "ctm_20040316", "ctm_20040317"])
    assert sql.count("UNION ALL") == 2
    assert "taqm_2004.ctm_20040316" in sql
    assert "sym_root = 'SPY' AND sym_suffix IS NULL" in sql
    assert "tr_corr = '00'" in sql
    # Multi-condition trades are stored space separated ("F E"); the space must be allowed.
    # The closing-auction trade (code 6) is kept; the official close record (M) is not.
    assert "~ '^[@EF6 ]*$'" in sql
    assert "time_m > '09:30:00' AND time_m <= '16:15:00'" in sql


def test_session_closes_flags_early_close_day():
    closes = session_closes(pd.to_datetime(["2003-11-26", "2003-11-28"]))
    assert [c.strftime("%H:%M") for c in closes] == ["16:00", "13:00"]


def test_last_bar_times_are_15_minutes_after_the_close():
    times = last_bar_times(pd.to_datetime(["2003-11-26", "2003-11-28"]))
    assert [t.strftime("%H:%M") for t in times] == ["16:15", "13:15"]


def _bars(day, times, closes, n_trades=None):
    ts = pd.to_datetime([f"{day} {t}" for t in times])
    return pd.DataFrame(
        {
            "date": pd.Timestamp(day),
            "timestamp": ts,
            "close": closes,
            "n_trades": n_trades if n_trades is not None else [10] * len(times),
        }
    )


def test_clean_bars_fills_empty_bars_with_last_close():
    # Bars at 09:40 and 09:50 only, so 09:35 is empty at the start and 09:45 mid-day.
    bars = _bars("2004-03-16", ["09:40", "09:50", "16:15"], [100.0, 101.0, 102.0])
    out = clean_bars(bars).set_index("timestamp")
    assert len(out) == FULL_DAY_BARS
    assert out.loc["2004-03-16 09:35", "close"] == 100.0  # takes first later close
    assert out.loc["2004-03-16 09:45", "close"] == 100.0  # last close carried forward
    assert out.loc["2004-03-16 09:55", "close"] == 101.0
    assert out.loc["2004-03-16 09:45", "n_trades"] == 0
    assert out.loc["2004-03-16 09:50", "n_trades"] == 10


def test_clean_bars_truncates_early_close_day_at_13_15():
    # 2003-11-28 closes at 13:00, so the last bar is 13:15; a 13:20 bar is dropped.
    bars = _bars("2003-11-28", ["09:35", "13:15", "13:20"], [50.0, 51.0, 99.0])
    out = clean_bars(bars)
    assert len(out) == EARLY_CLOSE_BARS
    assert out["timestamp"].iloc[-1] == pd.Timestamp("2003-11-28 13:15")
    assert 99.0 not in out["close"].values


########################################################
## Data tests (need the pulled bars)
########################################################


@pytest.fixture(scope="module")
def raw_bars():
    if not taq_file_path(*taq_months()[0]).exists():
        pytest.skip("SPY bars not pulled; run `doit pull:taq_spy` with WRDS access")
    return load_bars()


@pytest.fixture(scope="module")
def clean(raw_bars):
    return clean_bars(raw_bars)


def test_every_month_is_pulled(raw_bars):
    missing = [m for m in taq_months() if not taq_file_path(*m).exists()]
    assert not missing, f"months not pulled: {missing}"


def test_sample_starts_when_taq_starts_and_ends_by_end_date(raw_bars):
    assert raw_bars["date"].min() == pd.Timestamp(SPY_START_DATE)
    assert raw_bars["date"].max() <= pd.Timestamp(END_DATE)


def test_raw_bars_are_on_the_5_minute_grid_in_the_session(raw_bars):
    ts = raw_bars["timestamp"]
    assert not ts.duplicated().any()
    assert (ts.dt.minute % 5 == 0).all() and (ts.dt.second == 0).all()
    tod = ts - ts.dt.normalize()
    assert tod.min() >= pd.Timedelta(hours=9, minutes=35)
    assert tod.max() <= pd.Timedelta(hours=16, minutes=15)
    assert (raw_bars["close"] > 0).all()
    assert (raw_bars["n_trades"] > 0).all()


def test_every_nyse_trading_day_has_bars(raw_bars):
    expected = trading_days(raw_bars["date"].min(), raw_bars["date"].max())
    have = pd.DatetimeIndex(raw_bars["date"].unique())
    assert expected.difference(have).empty, "trading days without bars"
    assert have.difference(expected).empty, "bars on non-trading days"


def test_clean_grid_has_full_and_early_close_bar_counts(clean):
    counts = clean.groupby("date").size()
    closes = last_bar_times(counts.index)
    first = counts.index + pd.Timedelta(hours=9, minutes=35)
    expected = ((closes.values - first.values) / np.timedelta64(5, "m")).astype(int) + 1
    assert (counts.values == expected).all()
    assert counts.max() == FULL_DAY_BARS


def test_no_extreme_5_minute_returns(clean):
    r = clean.groupby("date")["close"].apply(lambda p: np.log(p).diff().dropna())
    assert r.abs().max() < MAX_ABS_5MIN_RETURN


def test_spy_tracks_the_spx_index(clean):
    from pull_optionmetrics import load_spx_index

    spx_path = DATA_DIR / "optionmetrics" / "spx_index.parquet"
    if not spx_path.exists():
        pytest.skip("SPX index not pulled; run `doit pull:optionmetrics_spx`")
    spx = load_spx_index().set_index("date")["close"]
    # SPX closes at the NYSE close, not 15 minutes later, so compare SPY at that bar.
    closes = session_closes(pd.DatetimeIndex(clean["date"].unique()))
    at_close = clean[clean["timestamp"].isin(closes.values)]
    spy_close = at_close.set_index("date")["close"]
    ratio = (10 * spy_close / spx.reindex(spy_close.index)).dropna()
    dev = (ratio - 1).abs()
    assert len(dev) > 0.9 * len(spy_close)
    assert dev.median() < MEDIAN_SPY_SPX_DEVIATION
    assert dev.max() < MAX_SPY_SPX_DEVIATION


def test_realized_variance_spikes_on_a_known_crisis_day(clean):
    r = clean.groupby("date")["close"].apply(lambda p: np.log(p).diff().dropna())
    rv = r.groupby(level=0).apply(lambda x: (x**2).sum())
    assert rv.loc[ANCHOR_DAY] > ANCHOR_RV_MULTIPLE * rv.median()
