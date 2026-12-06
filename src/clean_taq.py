"""Turn the pulled SPY bars into a complete 5-minute price grid.

``pull_taq`` keeps only bars that had at least one trade. The realized-measure
calculations need a price at every grid time, so this step:

1. builds the full grid for each day, 09:35 to 15 minutes after the NYSE close
   (16:15 ET, or 13:15 ET on early-close days such as the day after Thanksgiving),
   which is 81 bars on a full day and 45 on an early-close day. SPY trades for 15
   minutes after the close, and 16:15 ET is 15:15 CST, the paper's last price;
2. drops any bar after that last bar time;
3. fills a bar with no trades with the previous bar's close (last-price
   interpolation) and sets its ``n_trades`` to 0. A bar empty at the start of
   the day takes the first later close.

Output: ``_data/taq/spy_bars_5min.parquet`` (the replication window) with columns
``date, timestamp, close, n_trades``; ``python clean_taq.py update`` writes the
update window (after END_DATE) to ``_data/taq/spy_bars_5min_update.parquet``, and
``python clean_taq.py live`` the months after it (through LIVE_SPY_END_DATE, for the
live monitor's SPY check) to ``_data/taq/spy_bars_5min_live.parquet``.
Returns are computed downstream.
"""

from pathlib import Path

import pandas as pd
import pandas_market_calendars as mcal

from pull_taq import live_months, load_bars, update_months
from settings import config

DATA_DIR = Path(config("DATA_DIR"))
CLEAN_PATH = DATA_DIR / "taq" / "spy_bars_5min.parquet"
UPDATE_CLEAN_PATH = DATA_DIR / "taq" / "spy_bars_5min_update.parquet"
LIVE_CLEAN_PATH = DATA_DIR / "taq" / "spy_bars_5min_live.parquet"

FIRST_BAR = pd.Timedelta(hours=9, minutes=35)
AFTER_CLOSE = pd.Timedelta(minutes=15)  # SPY trades this long after the NYSE close
BAR_FREQ = "5min"


def session_closes(dates):
    """Close time (ET, timezone-naive) of the NYSE session on each date.

    >>> closes = session_closes(pd.to_datetime(["2003-11-26", "2003-11-28"]))
    >>> [c.strftime("%H:%M") for c in closes]
    ['16:00', '13:00']
    """
    dates = pd.DatetimeIndex(dates)
    schedule = mcal.get_calendar("NYSE").schedule(
        start_date=dates.min(), end_date=dates.max()
    )
    close = schedule["market_close"].dt.tz_convert("America/New_York")
    close = close.dt.tz_localize(None)
    close.index = pd.DatetimeIndex(close.index).tz_localize(None)
    return close.reindex(dates)


def last_bar_times(dates):
    """Time of the last 5-minute bar on each date: the NYSE close plus 15 minutes.

    >>> [t.strftime("%H:%M") for t in last_bar_times(pd.to_datetime(["2003-11-26", "2003-11-28"]))]
    ['16:15', '13:15']
    """
    return session_closes(dates) + AFTER_CLOSE


def clean_bars(bars):
    """Complete the 5-minute grid for every day in ``bars`` (see module docstring)."""
    bars = bars.sort_values("timestamp")
    days = pd.DatetimeIndex(sorted(bars["date"].unique()))
    closes = last_bar_times(days)
    by_day = {d: g.set_index("timestamp") for d, g in bars.groupby("date")}

    frames = []
    for day in days:
        grid = pd.date_range(
            day + FIRST_BAR, closes[day], freq=BAR_FREQ, name="timestamp"
        )
        full = by_day[day].reindex(grid)
        full["close"] = full["close"].ffill().bfill()
        full["n_trades"] = full["n_trades"].fillna(0).astype(int)
        full["date"] = day
        frames.append(full.reset_index())
    return pd.concat(frames, ignore_index=True)[
        ["date", "timestamp", "close", "n_trades"]
    ]


if __name__ == "__main__":
    import sys

    if "live" in sys.argv[1:]:  # after the update, for the live monitor's SPY check
        path, months = LIVE_CLEAN_PATH, live_months()
    elif "update" in sys.argv[1:]:
        path, months = UPDATE_CLEAN_PATH, update_months()
    else:
        path, months = CLEAN_PATH, None
    clean = clean_bars(load_bars(months))
    path.parent.mkdir(parents=True, exist_ok=True)
    clean.to_parquet(path)
    print(f"{len(clean):,} bars on {clean['date'].nunique():,} days -> {path}")
