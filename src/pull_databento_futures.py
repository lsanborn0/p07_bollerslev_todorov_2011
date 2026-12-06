"""Pull E-mini S&P 500 futures prices from Databento's CME Globex feed (the monitor's P side).

The live monitor's physical-measure (P) inputs are the paper's: 5-minute log returns
of S&P 500 futures. The replication builds them from SPY bars
(``realized_measures.py``); the monitor uses the E-mini futures themselves, which
are what the paper used. This module pulls the prices; ``clean_databento_futures.py``
chooses the front contract and builds the 5-minute grid and the overnight returns.

What is pulled (dataset ``GLBX.MDP3``, schema ``ohlcv-1m``)
-----------------------------------------------------------
For each session, the 1-minute bars of the next three quarterly contracts (March,
June, September, December; ``ESH6``, ``ESM6``, ...) from 8:00 a.m. Central to the
last grid time. The price at each grid time (the 81 prices of the paper's day,
8:35 a.m. to 3:15 p.m. Central, the 9:35 a.m. to 4:15 p.m. Eastern grid of
``realized_measures.py``; the last time is 15 minutes after the NYSE close, so it
is 12:15 p.m. Central on an early-close day) is the close of the last bar that
ended at or before it. Each session is saved with the prices of all three
contracts, because the front contract can change from one session to the next and
the overnight return must compare one contract's prices on both sides.

Why not Databento's continuous symbols: ``ES.v.0`` picks the contract for you, but
the overnight return needs the new front contract's price on the previous
afternoon, which only an explicit per-contract pull has.

Warm-up. The P measures need history: the VAR forecast of continuous variation uses
22 lags and each day's jump threshold uses the previous day's. The pull therefore
starts ``WARMUP_DAYS`` calendar days before LIVE_START_DATE; the monitor's
history starts at LIVE_START_DATE and the backfill ends at LIVE_BACKFILL_END_DATE.

Cost and caching are as in ``pull_databento.py``: every query is priced with the free
``get_cost`` first and the pull aborts unless it is $0.00; each session is cached
in ``DATA_DIR/databento/futures_sessions/`` as soon as it is pulled, so an
interrupted run resumes.
"""

from pathlib import Path

import numpy as np
import pandas as pd

import source_status
from pull_databento import (
    DATABENTO_API_KEY,
    DATABENTO_DIR,
    DATASET,
    START_DATE,
    assert_query_is_free,
    backfill_end_exclusive,
    dataset_end,
    sessions_between,
    with_retry,
)

FUTURES_DIR = DATABENTO_DIR / "futures_sessions"
FUTURES_PARQUET = "es_futures_prices.parquet"
SCHEMA = "ohlcv-1m"
N_CONTRACTS = 3  # next quarterly contracts requested each session
MONTH_CODES = {3: "H", 6: "M", 9: "U", 12: "Z"}
WARMUP_DAYS = (
    45  # calendar days before LIVE_START_DATE (22 trading days of lags and more)
)
FIRST_PRICE_AFTER_OPEN = pd.Timedelta(minutes=5)  # 8:35 for an 8:30 open
LAST_PRICE_AFTER_CLOSE = pd.Timedelta(minutes=15)  # 15:15 for a 15:00 close
GRID_STEP = pd.Timedelta(minutes=5)
LOOKBACK = pd.Timedelta(
    minutes=35
)  # bars before the first grid time, to fill a first price
COLUMNS = ["date", "symbol", "rank", "volume", "time", "close"]


def third_friday(year, month):
    """The third Friday of a month, when the quarterly futures expire.

    >>> str(third_friday(2025, 9).date())
    '2025-09-19'
    """
    days = pd.date_range(f"{year}-{month:02d}-01", periods=31)
    fridays = days[(days.weekday == 4) & (days.month == month)]
    return fridays[2]


def quarterly_contracts(session, n=N_CONTRACTS):
    """Raw symbols of the next ``n`` quarterly E-mini futures not yet expired.

    Ordered by expiry. A contract is listed through the morning of its expiry day.

    >>> quarterly_contracts("2025-09-15")
    ['ESU5', 'ESZ5', 'ESH6']
    >>> quarterly_contracts("2025-09-19")[0]  # the expiry day itself
    'ESU5'
    >>> quarterly_contracts("2025-09-22")
    ['ESZ5', 'ESH6', 'ESM6']
    """
    day = pd.Timestamp(session).normalize()
    symbols = []
    for year in range(day.year, day.year + 3):
        for month, code in MONTH_CODES.items():
            if third_friday(year, month) >= day:
                symbols.append(f"ES{code}{year % 10}")
    return symbols[:n]


def grid_times(session):
    """The 5-minute price times of a session as UTC timestamps, or [] if the NYSE is shut.

    From 5 minutes after the open to 15 minutes after the close: 81 prices on a
    full day, fewer after an early close.
    """
    import pandas_market_calendars as mcal

    schedule = mcal.get_calendar("NYSE").schedule(session, session)
    if schedule.empty:
        return []
    start = schedule["market_open"].iloc[0] + FIRST_PRICE_AFTER_OPEN
    end = schedule["market_close"].iloc[0] + LAST_PRICE_AFTER_CLOSE
    return list(pd.date_range(start, end, freq=GRID_STEP, tz="UTC"))


def futures_query(session, symbols, times):
    """The bar query for one session: 1-minute bars of ``symbols`` up to the last grid time."""
    start = times[0] - LOOKBACK
    return {
        "dataset": DATASET,
        "symbols": list(symbols),
        "stype_in": "raw_symbol",
        "schema": SCHEMA,
        "start": start.strftime("%Y-%m-%dT%H:%M:%S"),
        "end": times[-1].strftime("%Y-%m-%dT%H:%M:%S"),
    }


def grid_prices(bars, symbols, session, times):
    """Each contract's price at each grid time, from its 1-minute bars.

    The price at a time is the close of the last bar that ended at or before it (a
    bar stamped ``ts_event`` covers the minute after the stamp). NaN where the
    contract has no bar yet that session.

    Inputs:
        bars (pd.DataFrame): the ``ohlcv-1m`` pull (ts_event, symbol, close, volume)
        symbols (list[str]): the contracts, in expiry order (their ``rank``)
        session (str): the session date
        times (list[pd.Timestamp]): the grid times (UTC)

    Returns (pd.DataFrame): date, symbol, rank, volume (the contract's volume over
    the grid times' window, the same on each of its rows), time, close.
    """
    rows = []
    for rank, symbol in enumerate(symbols):
        own = bars[bars["symbol"] == symbol].sort_values("ts_event")
        ended = pd.to_datetime(own["ts_event"], utc=True) + pd.Timedelta(minutes=1)
        closes = own["close"].to_numpy()
        # index of the last bar that ended at or before each grid time
        idx = (
            np.searchsorted(
                ended.to_numpy(), pd.DatetimeIndex(times).to_numpy(), "right"
            )
            - 1
        )
        price = (
            np.where(idx >= 0, closes[np.maximum(idx, 0)], np.nan)
            if len(own)
            else np.nan
        )
        window = (ended > times[0]) & (ended <= times[-1])
        volume = float(own.loc[window.to_numpy(), "volume"].sum()) if len(own) else 0.0
        rows.append(
            pd.DataFrame(
                {
                    "date": pd.Timestamp(session),
                    "symbol": symbol,
                    "rank": rank,
                    "volume": volume,
                    "time": times,
                    "close": price,
                }
            )
        )
    return pd.concat(rows, ignore_index=True)[COLUMNS]


def session_cache_path(session, cache_dir=FUTURES_DIR):
    return Path(cache_dir) / f"{session}.parquet"


def load_cached_futures(cache_dir=FUTURES_DIR, sessions=None):
    """Concatenate cached sessions (all, or the given ones); sessions with no prices add nothing."""
    cache_dir = Path(cache_dir)
    paths = (
        sorted(cache_dir.glob("*.parquet"))
        if sessions is None
        else [session_cache_path(s, cache_dir) for s in sessions]
    )
    frames = [pd.read_parquet(path) for path in paths if path.exists()]
    frames = [frame for frame in frames if len(frame)]
    if not frames:
        raise ValueError(f"No cached futures prices in {cache_dir}")
    return pd.concat(frames, ignore_index=True)


def pull_es_futures(
    start_date, end_date, client=None, cache_dir=FUTURES_DIR, refresh=False
):
    """Pull the futures price grid for the weekdays in [start_date, end_date), cached by session.

    A session whose last grid time the dataset does not have yet is skipped; a
    session the NYSE is shut is cached empty. Returns the grid prices of the
    sessions in the window (see ``grid_prices``).
    """
    import databento as db

    if client is None:
        client = db.Historical(key=DATABENTO_API_KEY)
    available_end = dataset_end(client)
    sessions = []
    for day in sessions_between(start_date, end_date):
        times = grid_times(day)
        if not times or times[-1].tz_localize(None) < available_end:
            sessions.append(day)
    if not sessions:
        raise ValueError(f"No sessions with data between {start_date} and {end_date}")
    cache_dir = Path(cache_dir)
    cache_dir.mkdir(parents=True, exist_ok=True)
    pending = [
        day
        for day in sessions
        if refresh or not session_cache_path(day, cache_dir).exists()
    ]
    print(f"{len(sessions)} sessions, {len(sessions) - len(pending)} already cached")
    for session in pending:
        times = grid_times(session)
        if not times:
            pd.DataFrame(columns=COLUMNS).to_parquet(
                session_cache_path(session, cache_dir)
            )
            continue
        symbols = quarterly_contracts(session)
        query = futures_query(session, symbols, times)
        cost = with_retry(client.metadata.get_cost, **query)
        assert_query_is_free(cost, what=f"(futures, {session})")
        bars = with_retry(client.timeseries.get_range, **query).to_df().reset_index()
        grid = (
            grid_prices(bars, symbols, session, times)
            if len(bars)
            else pd.DataFrame(columns=COLUMNS)
        )
        if grid.empty:  # the NYSE was open (the shut case is above): ask again next run
            print(f"  {session}: no bars on an open day; not cached, will be retried")
            continue
        grid.to_parquet(session_cache_path(session, cache_dir))
        front = grid.loc[grid["volume"].idxmax(), "symbol"] if len(grid) else None
        print(f"  {session}: {len(bars):,} bars, front contract {front}")
    return load_cached_futures(cache_dir, sessions)


def load_es_futures(data_dir=DATABENTO_DIR):
    """Load the assembled futures price grid (every cached session)."""
    return pd.read_parquet(Path(data_dir) / FUTURES_PARQUET)


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(
        description="Pull E-mini futures prices from Databento into DATA_DIR/databento."
    )
    parser.add_argument(
        "--refresh", action="store_true", help="pull sessions again even if cached"
    )
    args = parser.parse_args()
    source_status.clear()
    if not DATABENTO_API_KEY:
        raise SystemExit(
            "DATABENTO_API_KEY is not set. Copy .env.example to .env and add "
            "your key (https://databento.com, Account > API keys)."
        )
    start_date = (pd.Timestamp(START_DATE) - pd.DateOffset(days=WARMUP_DAYS)).strftime(
        "%Y-%m-%d"
    )
    end_date = backfill_end_exclusive()
    pull_es_futures(start_date, end_date, refresh=args.refresh)
    prices = load_cached_futures()  # everything cached
    DATABENTO_DIR.mkdir(parents=True, exist_ok=True)
    prices.to_parquet(DATABENTO_DIR / FUTURES_PARQUET)
    print(
        f"Saved prices for {prices['date'].nunique()} sessions "
        f"({prices['date'].min().date()} to {prices['date'].max().date()}) "
        f"to {DATABENTO_DIR / FUTURES_PARQUET}"
    )
