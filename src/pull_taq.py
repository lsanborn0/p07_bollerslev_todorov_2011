"""Pull SPY 5-minute bars from TAQ on WRDS.

These bars stand in for the 5-minute S&P 500 futures returns that Bollerslev and
Todorov (2011) buy from Tick Data Inc. ("81 prices per day, 8:35-15:15 CST",
Section IV.A). They feed the physical-measure (P) side of the paper: realized
continuous, right-jump and left-jump variation, the time-of-day factor and the
HAR-VAR forecast. TAQ has no index futures, so SPY is a proxy.

Source: ``taqm_YYYY.ctm_YYYYMMDD``, the WRDS millisecond TAQ trade tables, one
table per trading day. They start on 2003-09-10. Each month is pulled with one
query that aggregates *on the server*, so only the 5-minute bars come back, not
the hundreds of thousands of SPY trades a day.

Bars
----
- Trades after 09:30:00 and at or before 16:15:00 ET. SPY keeps trading for 15
  minutes after the 16:00 NYSE close, which is the 15:15 CST end of the paper's
  futures day, and this window includes the closing auction print.
- Bar ``t`` covers (t - 5 min, t] and is stamped with its end time, 09:35 to 16:15,
  so a full day has 81 bars, the paper's "81 prices per day" (8:35-15:15 CST =
  9:35-16:15 ET). The grid starts at the first 5-minute price after the open in
  the same way. The 16:05-16:15 bars are thin (tens to hundreds of trades).
- ``close`` is the last trade in the bar; ``n_trades`` is the number of trades.
- Bars with no trades are absent here. The cleaning step fills them.

Trade filters (applied in the SQL, since only bars are kept):
- ``tr_corr = '00'``: regular trades that were never corrected or cancelled.
- Sale conditions (``tr_scond``): keep a trade only if every code on it is blank,
  ``@``, ``E``, ``F`` or ``6``. A trade can carry up to four codes, stored space separated
  (e.g. ``F E``). Meanings follow the NYSE Daily TAQ spec; the tape that reported the
  trade decides which list applies: blank/``@`` regular trade (CTA/UTP), ``E``
  automatic execution (CTA; a placeholder in UTP), ``F`` intermarket sweep (both),
  ``6`` closing trade/print from the exchange's closing auction (both).
  Everything else is dropped, e.g. extended-hours ``T``/``U``, out-of-sequence ``Z``,
  odd-lot ``I``, average-price ``B`` (CTA) / ``W`` (UTP), bunched ``B`` (UTP),
  price-variation ``H``, and the official open/close price records (``O``, ``Q``,
  ``M``). The closing-auction trade (``6``) is kept on purpose, so the closing
  auction print enters the bars; ``M`` is not, because it may be a price record
  without trade size (not verified).

Output: one parquet file per month, hive-partitioned,
``_data/taq/bars/year=YYYY/month=MM/bars.parquet``, with columns
``date, timestamp, close, n_trades``.

Run ``python pull_taq.py`` for the replication window (SPY_START_DATE to
END_DATE) or ``python pull_taq.py update`` for the months after END_DATE up to
UPDATE_END_DATE. ``python pull_taq.py live`` pulls the months after that, through
LIVE_SPY_END_DATE, for the live monitor's E-mini vs SPY check. A month whose file already exists is skipped, so an
interrupted pull resumes where it stopped. To re-pull a month (for example
after changing the query), delete its file.

Data dictionary: https://wrds-www.wharton.upenn.edu/data-dictionary/taqm_2024/
"""

import os
import sys
from pathlib import Path

import pandas as pd
import wrds

from settings import config

DATA_DIR = Path(config("DATA_DIR"))
# Default "" so modules that only *load* cached data import without credentials (e.g. in CI).
WRDS_USERNAME = config("WRDS_USERNAME", default="")
SPY_START_DATE = config("SPY_START_DATE")
END_DATE = config("END_DATE")
UPDATE_END_DATE = config("UPDATE_END_DATE")
LIVE_SPY_END_DATE = config("LIVE_SPY_END_DATE")

SYMBOL = "SPY"
BAR_SECONDS = 300
SESSION_OPEN = "09:30:00"
SESSION_CLOSE = "16:15:00"  # 15:15 CST, the paper's last price of the day
# Sale-condition codes kept (see module docstring). Blank/missing is also kept.
# The trailing space matters: a trade with several conditions stores them space
# separated (e.g. "F E"), and a pattern without the space silently drops those trades.
KEPT_SALE_CONDITIONS = "@EF6 "

BARS_DIR = DATA_DIR / "taq" / "bars"


def taq_months(start_date=SPY_START_DATE, end_date=END_DATE):
    """Return the (year, month) pairs from start_date's month to end_date's month.

    >>> taq_months("2003-09-10", "2004-02-28")
    [(2003, 9), (2003, 10), (2003, 11), (2003, 12), (2004, 1), (2004, 2)]
    """
    periods = pd.period_range(
        pd.Timestamp(start_date), pd.Timestamp(end_date), freq="M"
    )
    return [(p.year, p.month) for p in periods]


def update_months():
    """Months after END_DATE, up to UPDATE_END_DATE (the post-paper update)."""
    return taq_months(pd.Timestamp(END_DATE) + pd.Timedelta(days=1), UPDATE_END_DATE)


def live_months() -> list[tuple[int, int]]:
    """
    Months after the update's, through LIVE_SPY_END_DATE (the live monitor's SPY check).

    Returns (list[tuple[int, int]]): (year, month) pairs, starting the month after
        UPDATE_END_DATE's, so no month file is shared with the update.
    """
    first = pd.Timestamp(UPDATE_END_DATE) + pd.offsets.MonthBegin(1)
    return taq_months(first, LIVE_SPY_END_DATE)


def taq_file_path(year, month, data_dir=DATA_DIR):
    """Path of the parquet file holding one month of SPY 5-minute bars."""
    return (
        Path(data_dir)
        / "taq"
        / "bars"
        / f"year={year}"
        / f"month={month:02d}"
        / "bars.parquet"
    )


def bins_to_timestamp(date, bin_number):
    """Convert a bin number (bar end time in 5-minute units since midnight) to a timestamp.

    >>> bins_to_timestamp(pd.Series(pd.to_datetime(["2004-03-16"])), pd.Series([115]))[0]
    Timestamp('2004-03-16 09:35:00')
    """
    return date + pd.to_timedelta(bin_number * BAR_SECONDS, unit="s")


def daily_query(table, schema):
    """SQL for one day's 5-minute bars from the trade table ``schema.table``."""
    return f"""
    SELECT date,
           ceil(extract(epoch FROM time_m) / {BAR_SECONDS})::int AS bin,
           (array_agg(price ORDER BY time_m DESC, tr_seqnum DESC))[1] AS close,
           count(*) AS n_trades
    FROM {schema}.{table}
    WHERE sym_root = '{SYMBOL}' AND sym_suffix IS NULL
      AND tr_corr = '00'
      AND coalesce(trim(tr_scond::text), '') ~ '^[{KEPT_SALE_CONDITIONS}]*$'
      AND time_m > '{SESSION_OPEN}' AND time_m <= '{SESSION_CLOSE}'
    GROUP BY date, bin
    """


def month_query(year, tables):
    """One query for a month: the daily aggregations joined with UNION ALL."""
    schema = f"taqm_{year}"
    return "\nUNION ALL\n".join(daily_query(t, schema) for t in tables)


def trade_tables(db, year, month, start_date, end_date):
    """Names of the daily trade tables (``ctm_YYYYMMDD``) in a month, clipped to the window."""
    names = db.raw_sql(f"""
        SELECT c.relname AS name
        FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace
        WHERE n.nspname = 'taqm_{year}'
          AND c.relname ~ '^ctm_{year}{month:02d}[0-9]{{2}}$'
        """)["name"]
    days = pd.to_datetime(names.str[4:], format="%Y%m%d")
    keep = (days >= pd.Timestamp(start_date)) & (days <= pd.Timestamp(end_date))
    return sorted(names[keep])


def pull_month(year, month, db, start_date=SPY_START_DATE, end_date=END_DATE):
    """Pull one month of SPY 5-minute bars (non-empty bars only)."""
    tables = trade_tables(db, year, month, start_date, end_date)
    if not tables:
        raise ValueError(f"No TAQ trade tables found for {year}-{month:02d}")
    df = db.raw_sql(month_query(year, tables), date_cols=["date"])
    df["timestamp"] = bins_to_timestamp(df["date"], df["bin"])
    df["n_trades"] = df["n_trades"].astype(int)
    df["close"] = df["close"].astype(float)
    return df.sort_values("timestamp").reset_index(drop=True)[
        ["date", "timestamp", "close", "n_trades"]
    ]


def pull_months(months, db, start_date=SPY_START_DATE, end_date=END_DATE):
    """Pull each month not already on disk, writing each file atomically."""
    for year, month in months:
        path = taq_file_path(year, month)
        if path.exists():
            print(f"SPY bars {year}-{month:02d}: already pulled, skipping")
            continue
        df = pull_month(year, month, db, start_date, end_date)
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp = path.with_suffix(".tmp")
        df.to_parquet(tmp)
        os.replace(tmp, path)  # a crash can never leave a half-written month
        print(f"SPY bars {year}-{month:02d}: {len(df):,} bars")


def load_bars(months=None, data_dir=DATA_DIR):
    """Load the pulled bars for the given months (default: replication window)."""
    months = taq_months() if months is None else months
    frames = [pd.read_parquet(taq_file_path(y, m, data_dir)) for y, m in months]
    return pd.concat(frames, ignore_index=True)


if __name__ == "__main__":
    if "update" in sys.argv[1:]:
        months = update_months()
        window = (pd.Timestamp(END_DATE) + pd.Timedelta(days=1), UPDATE_END_DATE)
    elif "live" in sys.argv[1:]:
        months = live_months()
        window = (
            pd.Timestamp(UPDATE_END_DATE) + pd.Timedelta(days=1),
            LIVE_SPY_END_DATE,
        )
    else:
        months = taq_months()
        window = (SPY_START_DATE, END_DATE)
    db = wrds.Connection(wrds_username=WRDS_USERNAME)
    pull_months(months, db, *window)
    db.close()
