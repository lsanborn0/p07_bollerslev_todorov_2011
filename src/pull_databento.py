"""Pull E-mini S&P 500 option closing quotes from Databento's CME Globex feed.

These are the raw inputs for the live monitor's Q side: the same tail measures
RT^Q and LT^Q as the SPX replication (``risk_neutral_measures.py``), computed
from E-mini options instead of SPX options. The live index is therefore not the
paper's series.

What is pulled (dataset ``GLBX.MDP3``)
--------------------------------------
Two option series, together a monthly expiry cycle like the paper's SPX monthlies:

- ``ES.OPT``: the quarterly options (March, June, September, December;
  third Friday), exercising into the quarterly future;
- ``EW.OPT``: the end-of-month options.

Weekly options are in neither symbol and are not needed. Two kinds of query:

- ``definition``, once for each session pulled (a two-day window): what each ``instrument_id`` is
  (expiration, strike, call or put, underlying future). A quote record carries only
  the instrument id and a symbol like ``ESZ6 C9000``, which does not say when the
  option expires.
- ``bbo-1m``, one session at a time, only for the instruments of that session's
  nearest expiry at least 8 calendar days away (chosen from the definitions, so the
  download is a few thousand records a day rather than every listed option): the
  best bid and offer, one record per option
  per minute, stamped at the end of the minute (``ts_recv``; ``ts_event`` is only the
  time of the last trade). We keep the last record at or before 3:00 p.m. Central,
  the close of the regular equity session (4:00 p.m. Eastern; noon Central on the
  NYSE's early-close days). These are the closing
  quotes the paper's filters (bid > 0, ask > bid) are applied to, the analogue of
  OptionMetrics' ``best_bid`` and ``best_offer``. A strike with no bid has a missing
  bid price.

Definition records are not all options. Parent-symbol queries also return
multi-leg strategies and user-defined spreads (``instrument_class`` T and M). We keep
only ``instrument_class`` C and P. Do not filter on the ``user_defined_instrument``
flag instead: it is also set on ordinary calls and puts, mostly newly listed
far-from-the-money strikes (146 of the 3,294 calls and puts in the 2026-12-03
definitions), and dropping those would lose real strikes.

The exchange's settlement prices (``statistics``, ``stat_type == 3``) and the ES
futures' own settlements are not pulled: the measures use the closing quotes, and the
forward is the futures' traded price at the close (``pull_databento_futures.py``). (If a later step needs settlements: each session's is
published three times, the last after midnight UTC in the next day's query window,
so key the rows by ``ts_ref``, the session, and keep the last by ``ts_event``.)

Cost
----
Everything on ``GLBX.MDP3`` is covered by the course's Databento subscription, so
every query costs $0.00. Each query is priced with the free ``metadata.get_cost``
endpoint first, and the pull refuses to download anything whose estimate is not
$0.00, so running this script never spends money.

Conventions
-----------
``pull_*`` hits the network and, as a script, caches to ``DATA_DIR/databento``;
``load_*`` reads the cache. Each session is cached in ``options_sessions/`` as it is
pulled, so an interrupted run resumes and a finished one is not repeated, and the
script assembles every cached session into ``es_options_quotes.parquet``. As a
script it pulls every session from LIVE_START_DATE through LIVE_BACKFILL_END_DATE
(the backfill, a fixed date so every build gets the same history);
``--latest`` pulls only the last few days (the daily monitor's window,
``latest_window``).
"""

import functools
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from zoneinfo import ZoneInfo

import pandas as pd

import source_status
from settings import config

DATA_DIR = Path(config("DATA_DIR"))
DATABENTO_DIR = DATA_DIR / "databento"
START_DATE = config("LIVE_START_DATE")
BACKFILL_END_DATE = config("LIVE_BACKFILL_END_DATE")
DATABENTO_API_KEY = config("DATABENTO_API_KEY", default="")

DATASET = "GLBX.MDP3"
OPTION_SYMBOLS = ["ES.OPT", "EW.OPT"]  # parent symbology: quarterly and end-of-month
STYPE_IN = "parent"
# Footnote 28 of the paper: drop options with fewer calendar days to expiration.
# The pull uses it to choose which expiry to download; clean_databento applies it too.
MIN_DAYS_TO_EXPIRY = 8

OPTIONS_PARQUET = "es_options_quotes.parquet"
WORKERS = 8 # sessions pulled at once; each is mostly waiting on the network
LATEST_DAYS = 4  # calendar days back from today; see latest_window

QUOTE_SCHEMA = "bbo-1m"
CLOSE_TIME = pd.Timedelta(hours=15)  # 3:00 p.m. Central, the equity session close
CLOSE_ZONE = ZoneInfo("America/Chicago")
# Records read before the close; the last one is the closing quote. ``bbo-1m`` prints
# a record only for a minute in which the book changed, so an option untouched for a
# while has no record in a very short window, so the window is 30 minutes. On five
# sessions (including the thin October 2025 days) the number of valid quotes was the
# same at 30 minutes as at 2, 10 and 24 hours; reading further back only adds options
# with no valid bid and ask, and the older a record is the likelier it is to be stale.
QUOTE_LOOKBACK_MINUTES = 30

# One cached file per session. The cache is keyed by date only: after changing a query
# setting such as QUOTE_LOOKBACK_MINUTES, delete this folder (or run with --refresh) so
# old and new quotes are not mixed.
SESSION_DIR = DATABENTO_DIR / "options_sessions"


@functools.cache
def _nyse_close(session):
    """The NYSE close of a session as a UTC timestamp, or None if the NYSE is shut."""
    import pandas_market_calendars as mcal

    schedule = mcal.get_calendar("NYSE").schedule(session, session)
    return schedule["market_close"].iloc[0].tz_convert("UTC") if len(schedule) else None


def close_time_utc(session):
    """The close of the regular equity session as a UTC timestamp.

    3:00 p.m. Central (4:00 p.m. Eastern), or 12:00 p.m. Central on the NYSE's early
    closes (the day after Thanksgiving, Christmas Eve). On a day the NYSE is shut
    (no quotes are expected) it is 3:00 p.m. Central.

    >>> str(close_time_utc("2025-08-15"))  # daylight time
    '2025-08-15 20:00:00+00:00'
    >>> str(close_time_utc("2025-12-15"))  # standard time
    '2025-12-15 21:00:00+00:00'
    >>> str(close_time_utc("2025-11-28"))  # the day after Thanksgiving closes early
    '2025-11-28 18:00:00+00:00'
    """
    close = _nyse_close(pd.Timestamp(session).strftime("%Y-%m-%d"))
    if close is not None:
        return close
    local = pd.Timestamp(session).tz_localize(CLOSE_ZONE) + CLOSE_TIME
    return local.tz_convert("UTC")


def quote_window(session):
    """(start, end) of the closing-quote query for one session, as UTC strings.

    The record that holds the closing book is stamped at the close itself, so the
    window ends one second after it.
    """
    close = close_time_utc(session)
    start = close - pd.Timedelta(minutes=QUOTE_LOOKBACK_MINUTES)
    end = close + pd.Timedelta(seconds=1)
    return start.strftime("%Y-%m-%dT%H:%M:%S"), end.strftime("%Y-%m-%dT%H:%M:%S")


def definition_query(session):
    """The ``definition`` query for one session: the day before it through the session.

    Definitions are re-sent every session, so a month-long query downloads each
    option about 21 times (and times out at the gateway). One session's window is
    enough. It starts a day early because CME opens its session at 5 p.m. Central the
    evening before, and that is when the definitions go out (Sunday evening for a
    Monday, the evening before a holiday for the session after it).
    """
    day = pd.Timestamp(session)
    return {
        "dataset": DATASET,
        "symbols": OPTION_SYMBOLS,
        "stype_in": STYPE_IN,
        "schema": "definition",
        "start": (day - pd.DateOffset(days=1)).strftime("%Y-%m-%d"),
        "end": (day + pd.DateOffset(days=1)).strftime("%Y-%m-%d"),
    }


def quote_query(session, instrument_ids):
    """The closing-quote query for one session, for the given instruments only."""
    start, end = quote_window(session)
    return {
        "dataset": DATASET,
        "symbols": sorted(int(i) for i in instrument_ids),
        "stype_in": "instrument_id",
        "schema": QUOTE_SCHEMA,
        "start": start,
        "end": end,
    }


def assert_query_is_free(cost, what=""):
    """Abort (SystemExit) unless Databento's estimate for the query is $0.00.

    Do not modify or bypass this guard. Everything this project pulls is covered
    by the course's CME Globex subscription, so the estimate should always be
    $0.00. If it is not, the query was edited or the API key belongs to an
    account without the subscription, and we stop before downloading anything.
    """
    print(f"Databento cost estimate {what}: ${cost:,.4f}")
    if cost > 0:
        print(
            f"\nABORTING: the estimate is ${cost:,.4f}, but everything this "
            "project pulls should be free ($0.00) under the course's Databento "
            "subscription. Nothing was downloaded and nothing was charged.\n"
            "Check that your API key belongs to an account covered by the "
            "course subscription and that the query has not been modified."
        )
        raise SystemExit(1)


def sessions_between(start_date, end_date):
    """Weekdays in [start_date, end_date), one query window per session.

    >>> sessions_between("2025-08-01", "2025-08-05")  # Fri, Mon, Tue, Wed
    ['2025-08-01', '2025-08-04']
    """
    days = pd.bdate_range(start_date, end_date, inclusive="left")
    return [d.strftime("%Y-%m-%d") for d in days]


def latest_window(today=None):
    """[today - LATEST_DAYS, today): the window that holds the most recent session.

    Four calendar days reach Friday's session from a Monday run, and the previous
    Friday's from the Tuesday after a Monday holiday. Sessions already in the
    history are skipped downstream, so a window with two sessions costs one extra
    pull and changes nothing else.

    >>> latest_window("2025-09-02")  # the Tuesday after Labor Day
    ('2025-08-29', '2025-09-02')
    """
    today = (
        pd.Timestamp(today) if today is not None else pd.Timestamp.today().normalize()
    )
    start = today - pd.DateOffset(days=LATEST_DAYS)
    return start.strftime("%Y-%m-%d"), today.strftime("%Y-%m-%d")


def backfill_end_exclusive():
    """The end of the backfill window ``sessions_between`` takes: the day after LIVE_BACKFILL_END_DATE.

    >>> pd.Timestamp(BACKFILL_END_DATE) < pd.Timestamp(backfill_end_exclusive())
    True
    """
    return (pd.Timestamp(BACKFILL_END_DATE) + pd.DateOffset(days=1)).strftime(
        "%Y-%m-%d"
    )


def _session_date(values):
    """tz-naive session dates from UTC timestamps."""
    return pd.to_datetime(values, utc=True).dt.normalize().dt.tz_localize(None)


def closing_quotes(bbo, session):
    """The best bid and offer of each option at the close of one session.

    Inputs:
        bbo (pd.DataFrame): a ``bbo-1m`` pull as returned by ``to_df()``, reset so
            that ``ts_recv`` is a column
        session (str): the session date

    Returns (pd.DataFrame): instrument_id, date, best_bid, best_offer, bid_size,
    ask_size, bid_count, ask_count, quote_time. The last record at or before the
    close, per instrument. A missing bid or offer price (nobody quoting that side)
    stays NaN.
    """
    close = close_time_utc(session)
    q = bbo[pd.to_datetime(bbo["ts_recv"], utc=True) <= close]
    q = q.sort_values("ts_recv").drop_duplicates("instrument_id", keep="last")
    q = q.rename(
        columns={
            "bid_px_00": "best_bid",
            "ask_px_00": "best_offer",
            "bid_sz_00": "bid_size",
            "ask_sz_00": "ask_size",
            "bid_ct_00": "bid_count",
            "ask_ct_00": "ask_count",
            "ts_recv": "quote_time",
        }
    )
    q["date"] = pd.Timestamp(session)
    columns = [
        "instrument_id", "date", "best_bid", "best_offer", "bid_size", "ask_size",
        "bid_count", "ask_count", "quote_time",
    ]  # fmt: skip
    return q[columns].reset_index(drop=True)


def option_contracts(definitions):
    """One row per outright call or put in a ``definition`` pull.

    Keeps ``instrument_class`` C and P. Multi-leg strategies and user-defined
    spreads (classes T and M) are dropped; the ``user_defined_instrument`` flag is
    NOT used, because it is also set on ordinary calls and puts (see the module
    docstring).

    Inputs:
        definitions (pd.DataFrame): a ``definition`` pull as returned by ``to_df()``.

    Returns (pd.DataFrame): instrument_id, symbol, series (``asset``: ES for the
    quarterly options, EW for end-of-month), expiration (tz-naive date), strike,
    cp_flag, underlying (the future the option exercises into).
    """
    d = definitions[definitions["instrument_class"].isin(["C", "P"])].copy()
    d = d.sort_values("ts_recv").drop_duplicates("instrument_id", keep="last")
    d["expiration"] = _session_date(d["expiration"])
    d = d.rename(
        columns={
            "strike_price": "strike",
            "instrument_class": "cp_flag",
            "asset": "series",
        }
    )
    columns = [
        "instrument_id",
        "symbol",
        "series",
        "expiration",
        "strike",
        "cp_flag",
        "underlying",
    ]
    return d[columns].reset_index(drop=True)


def nearest_expiry(contracts, session, min_days=MIN_DAYS_TO_EXPIRY):
    """The nearest expiration at least ``min_days`` calendar days after ``session``.

    Inputs:
        contracts (pd.DataFrame): ``option_contracts`` output
        session (str): the session date

    Returns (pd.Timestamp or None): None if no listed contract expires that late.
    The expiry is chosen from the definitions alone, before any quote is seen, so
    if every option of that expiry were unquoted at the close the session would
    have no rows (``clean_databento`` would otherwise move on to the next expiry).

    >>> c = pd.DataFrame({"expiration": pd.to_datetime(["2025-08-08", "2025-08-15", "2025-08-15", "2025-09-19"])})
    >>> str(nearest_expiry(c, "2025-08-07").date())  # 1 day away is too near; 8 is enough
    '2025-08-15'
    >>> nearest_expiry(c, "2025-09-20") is None
    True
    """
    days = (contracts["expiration"] - pd.Timestamp(session)).dt.days
    eligible = contracts.loc[days >= min_days, "expiration"]
    return eligible.min() if len(eligible) else None


def is_transient_databento_error(error):
    """Server errors, dropped connections, and network errors: worth retrying.

    Databento's gateway times out now and then (HTTP 500 and 504), and a download
    can end early ("Response ended prematurely"), on the free cost check as well as
    on the download. A client error (HTTP 4xx), such as a rejected key or a bad
    request, is not transient.
    """
    import databento as db
    import requests

    if isinstance(error, db.common.error.BentoClientError):
        return False
    return isinstance(
        error, (db.common.error.BentoError, requests.exceptions.RequestException)
    )


def with_retry(call, *args, **kwargs):
    """Call a Databento client method, retrying transient errors.

    Retrying is safe: an error says nothing about cost, and the cost guard still
    runs on every query. See ``source_status.retry``.
    """
    return source_status.retry(
        call,
        *args,
        source="Databento",
        transient=is_transient_databento_error,
        **kwargs,
    )


def dataset_end(client):
    """The first instant the dataset does not have yet, as a tz-naive timestamp.

    Historical data lags real time by less than a day; asking past the available
    end raises, so sessions whose close is not yet in the data are skipped.
    """
    end = pd.Timestamp(with_retry(client.metadata.get_dataset_range, DATASET)["end"])
    if end.tzinfo is not None:
        end = end.tz_convert("UTC").tz_localize(None)
    return end


def session_cache_path(session, cache_dir=SESSION_DIR):
    return Path(cache_dir) / f"{session}.parquet"


def load_cached_sessions(cache_dir=SESSION_DIR, sessions=None):
    """Concatenate cached sessions (all of them, or the given ones) into one frame.

    Sessions with no rows (holidays, or no listed expiry far enough out) are cached
    as empty files so they are not asked for again; they add nothing here.
    """
    cache_dir = Path(cache_dir)
    paths = (
        sorted(cache_dir.glob("*.parquet"))
        if sessions is None
        else [session_cache_path(s, cache_dir) for s in sessions]
    )
    frames = [pd.read_parquet(path) for path in paths if path.exists()]
    frames = [frame for frame in frames if len(frame)]
    if not frames:
        raise ValueError(f"No cached closing quotes in {cache_dir}")
    return pd.concat(frames, ignore_index=True)


def pull_es_options(
    start_date,
    end_date,
    client=None,
    cache_dir=SESSION_DIR,
    refresh=False,
    workers=WORKERS,
):
    """Pull the option closing quotes for the weekdays in [start_date, end_date).

    Each session is saved to ``cache_dir`` as soon as it is pulled, so a run that
    stops (an outage, a closed laptop) resumes where it left off, and a session
    already cached is not pulled again unless ``refresh``. Each session's
    definitions are pulled in their own short window (``definition_query``), and up
    to ``workers`` sessions are pulled at once.
    Only the instruments of each session's nearest expiry at least
    ``MIN_DAYS_TO_EXPIRY`` days away are requested (``nearest_expiry``), about a
    twentieth of the listed options, since the measures use no other expiry. A
    session whose close the dataset does not have yet is skipped.

    Returns (pd.DataFrame): one row per option and session with its definition and
    closing quote, for the sessions in the window: date, symbol, instrument_id,
    series, expiration, days_to_expiry, strike, cp_flag, underlying, best_bid,
    best_offer, bid_size, ask_size, bid_count, ask_count, quote_time. Options
    without a quote record are absent.
    """
    import databento as db

    if client is None:
        client = db.Historical(key=DATABENTO_API_KEY)
    available_end = dataset_end(client)
    sessions = [
        day
        for day in sessions_between(start_date, end_date)
        if close_time_utc(day).tz_localize(None) < available_end
    ]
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

    def pull(name, query):
        started = time.monotonic()
        cost = with_retry(client.metadata.get_cost, **query)
        assert_query_is_free(cost, what=f"({name})")
        df = with_retry(client.timeseries.get_range, **query).to_df().reset_index()
        print(f"  {name}: {len(df):,} records in {time.monotonic() - started:.1f}s")
        return df

    def pull_one(session):
        contracts = option_contracts(pull(f"definitions, {session}", definition_query(session)))
        rows = pull_session(session, contracts, pull)
        if rows.empty and _nyse_close(session) is not None:
            # The NYSE was open, so quotes were expected: an outage or a
            # late-arriving session. Not caching it means the next run asks
            # again; the monitor lists the day as excluded until then.
            print(f"  {session}: no quotes on an open day; not cached, will be retried")
            return
        rows.to_parquet(session_cache_path(session, cache_dir))

    # Sessions are independent and each spends its time waiting on the network, so a
    # few run at once. A failure does not stop the others (they are cached as they
    # finish and the run resumes); the first error is raised at the end.
    errors = []
    with ThreadPoolExecutor(max_workers=max(1, workers)) as pool:
        for future in [pool.submit(pull_one, session) for session in pending]:
            try:
                future.result()
            except BaseException as error:  # SystemExit from the cost guard too
                errors.append(error)
    if errors:
        raise errors[0]
    return load_cached_sessions(cache_dir, sessions)


def pull_session(session, contracts, pull):
    """One session's closing quotes with their contract details (maybe no rows)."""
    columns = [
        "date", "symbol", "instrument_id", "series", "expiration", "days_to_expiry",
        "strike", "cp_flag", "underlying", "best_bid", "best_offer", "bid_size",
        "ask_size", "bid_count", "ask_count", "quote_time",
    ]  # fmt: skip
    expiry = nearest_expiry(contracts, session)
    if expiry is None:
        print(f"  {session}: no listed expiry far enough out")
        return pd.DataFrame(columns=columns)
    wanted = contracts[contracts["expiration"] == expiry]
    bbo = pull(
        f"closing quotes, {session}", quote_query(session, wanted["instrument_id"])
    )
    quotes = closing_quotes(bbo, session) if len(bbo) else None
    if quotes is None or quotes.empty:
        print(f"  {session}: no quotes (holiday or early close?)")
        return pd.DataFrame(columns=columns)
    merged = quotes.merge(contracts, on="instrument_id", how="inner")
    merged["days_to_expiry"] = (merged["expiration"] - merged["date"]).dt.days
    merged = merged.sort_values(["expiration", "strike", "cp_flag"])[columns]
    print(f"  {session}: {len(merged):,} quote records")
    return merged.reset_index(drop=True)


def load_es_options(data_dir=DATABENTO_DIR):
    """Load the assembled option closing quotes (one row per option per session)."""
    return pd.read_parquet(Path(data_dir) / OPTIONS_PARQUET)


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(
        description="Pull E-mini option closing quotes from Databento into DATA_DIR/databento."
    )
    parser.add_argument(
        "--latest",
        action="store_true",
        help=f"pull only the last {LATEST_DAYS} calendar days instead of everything "
        "from LIVE_START_DATE through LIVE_BACKFILL_END_DATE",
    )
    parser.add_argument(
        "--refresh",
        action="store_true",
        help="pull sessions again even if they are already cached",
    )
    args = parser.parse_args()
    source_status.clear()
    if not DATABENTO_API_KEY:
        raise SystemExit(
            "DATABENTO_API_KEY is not set. Copy .env.example to .env and add "
            "your key (https://databento.com, Account > API keys)."
        )
    if args.latest:
        start_date, end_date = latest_window()
    else:
        start_date = pd.Timestamp(START_DATE).strftime("%Y-%m-%d")
        end_date = backfill_end_exclusive()
    pull_es_options(start_date, end_date, refresh=args.refresh)
    options = load_cached_sessions()  # everything cached, not only this run's window
    DATABENTO_DIR.mkdir(parents=True, exist_ok=True)
    options.sort_values(["date", "expiration", "strike", "cp_flag"]).to_parquet(
        DATABENTO_DIR / OPTIONS_PARQUET
    )
    print(
        f"Saved {len(options):,} option quotes over "
        f"{options['date'].nunique()} sessions "
        f"({options['date'].min().date()} to {options['date'].max().date()}) "
        f"to {DATABENTO_DIR / OPTIONS_PARQUET}"
    )
