"""Turn the pulled SPY bars into a complete 5-minute price grid.

``pull_taq`` keeps only bars that had at least one trade. The realized-measure
calculations need a price at every grid time, so this step:

1. builds the full grid for each day, 09:35 to the day's close (16:00 ET, or
   13:00 ET on NYSE early-close days such as the day after Thanksgiving), which
   is 78 bars on a full day;
2. drops any bar after the day's close (ETFs trade a few minutes past 13:00 on
   early-close days);
3. fills a bar with no trades with the previous bar's close (last-price
   interpolation) and sets its ``n_trades`` to 0. A bar empty at the start of
   the day takes the first later close.

Output: ``_data/taq/spy_bars_5min.parquet`` with columns
``date, timestamp, close, n_trades``. Returns are computed downstream.
"""

from pathlib import Path

import pandas as pd
import pandas_market_calendars as mcal

from pull_taq import load_bars
from settings import config

DATA_DIR = Path(config("DATA_DIR"))
CLEAN_PATH = DATA_DIR / "taq" / "spy_bars_5min.parquet"

FIRST_BAR = pd.Timedelta(hours=9, minutes=35)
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


def clean_bars(bars):
    """Complete the 5-minute grid for every day in ``bars`` (see module docstring)."""
    bars = bars.sort_values("timestamp")
    days = pd.DatetimeIndex(sorted(bars["date"].unique()))
    closes = session_closes(days)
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
    clean = clean_bars(load_bars())
    CLEAN_PATH.parent.mkdir(parents=True, exist_ok=True)
    clean.to_parquet(CLEAN_PATH)
    print(f"{len(clean):,} bars on {clean['date'].nunique():,} days -> {CLEAN_PATH}")
