"""Pull S&P 500 index (SPX) option data from OptionMetrics IvyDB US on WRDS.

These are the raw inputs for the risk-neutral (Q) side of Bollerslev and
Todorov (2011), "Tails, Fears, and Risk Premia": the daily left- and right-tail
measures LT^Q_t(k) and RT^Q_t(k), and the implied total variance QV^Q_t
(Figure 1), which feed the Q tail estimates (Table 7) and Table 1.

The paper uses "closing bid and ask quotes for all S&P 500 options traded on
the CBOE" from OptionMetrics, January 1996 through December 2008, and builds
its measures from the closest-to-maturity options with at least eight calendar
days to expiration (working paper, Section 4.2).

This module only *pulls* data. It applies a single size-reducing restriction
in SQL (options expiring within ``MAX_DAYS_TO_EXPIRY`` calendar days), because
the measures only ever use the nearest maturity. Every other filter (the
8-day rule, standard monthly vs. weekly/quarterly contracts, Carr-Wu style
quote filters) belongs in the cleaning step, so it is not applied here.

Tables pulled (all for secid 108105 = SPX):
 - ``optionm.opprcdYYYY``: daily option quotes, implied vols, and greeks
 - ``optionm.secprd``: daily SPX index level
 - ``optionm.idxdvd``: SPX implied dividend yield
 - ``optionm.fwdprdYYYY``: OptionMetrics forward prices by expiration
 - ``optionm.zerocd``: zero-coupon interest rate curve (not security-specific)

Data dictionary: https://wrds-www.wharton.upenn.edu/data-dictionary/optionm/
"""

from pathlib import Path

import pandas as pd
import wrds

from settings import config

DATA_DIR = Path(config("DATA_DIR"))
# Default "" so modules that only *load* cached data import without credentials (e.g. in CI).
WRDS_USERNAME = config("WRDS_USERNAME", default="")
START_DATE = config("START_DATE")
END_DATE = config("END_DATE")

SPX_SECID = 108105
# OptionMetrics IvyDB US coverage begins in January 1996.
OPTIONMETRICS_FIRST_YEAR = 1996
# Keep options expiring within this many calendar days. The nearest monthly
# expiration with >= 8 days left is never more than ~40 days away, so 60 days
# leaves a comfortable margin while cutting the raw pull by roughly 2/3.
MAX_DAYS_TO_EXPIRY = 60

OPTION_COLUMNS = [
    "secid",
    "date",
    "exdate",
    "last_date",
    "cp_flag",
    "strike_price",
    "best_bid",
    "best_offer",
    "volume",
    "open_interest",
    "impl_volatility",
    "delta",
    "vega",
    "optionid",
    "am_settlement",
    "ss_flag",
    "forward_price",
    "expiry_indicator",
    "root",
    "suffix",
]

OPTIONS_DIR = DATA_DIR / "optionmetrics"

# The live monitor's validation window (LIVE_START_DATE to LIVE_END_DATE in the
# settings): the last month OptionMetrics has SPX data, which the E-mini option
# measures are compared with. Cached apart from the paper-window pull above.
LIVE_START_DATE = config("LIVE_START_DATE")
LIVE_END_DATE = config("LIVE_END_DATE")
LIVE_DIR = DATA_DIR / "optionmetrics_live"
LIVE_FILES = ["spx_options.parquet", "spx_forward_prices.parquet", "zero_curve.parquet"]
# The zero curve is read on the last day with a quote at or before an option's date.
ZERO_CURVE_LOOKBACK_DAYS = 10


def option_years(start_date=START_DATE, end_date=END_DATE):
    """Return the calendar years of OptionMetrics data to pull.

    OptionMetrics stores option quotes in one table per year, and coverage
    starts in 1996, so earlier start dates are clipped to 1996.

    >>> from datetime import datetime
    >>> option_years(datetime(1990, 1, 1), datetime(1998, 6, 30))
    [1996, 1997, 1998]
    >>> option_years(datetime(2007, 3, 1), datetime(2008, 12, 31))
    [2007, 2008]
    """
    first = max(pd.Timestamp(start_date).year, OPTIONMETRICS_FIRST_YEAR)
    last = pd.Timestamp(end_date).year
    return list(range(first, last + 1))


def option_file_path(year, data_dir=DATA_DIR):
    """Path of the cached parquet file holding one year of SPX options."""
    return Path(data_dir) / "optionmetrics" / f"spx_options_{year}.parquet"


def pull_spx_options_year(
    year,
    start_date=START_DATE,
    end_date=END_DATE,
    db=None,
    wrds_username=WRDS_USERNAME,
):
    """Pull one year of SPX option quotes expiring within MAX_DAYS_TO_EXPIRY days.

    Rows are clipped to [start_date, end_date] so a partial first or last
    year is handled correctly.
    """
    own_connection = db is None
    if own_connection:
        db = wrds.Connection(wrds_username=wrds_username)

    lo = max(pd.Timestamp(start_date), pd.Timestamp(f"{year}-01-01"))
    hi = min(pd.Timestamp(end_date), pd.Timestamp(f"{year}-12-31"))
    query = f"""
    SELECT {", ".join(OPTION_COLUMNS)}
    FROM optionm.opprcd{year}
    WHERE secid = {SPX_SECID}
      AND date BETWEEN '{lo:%Y-%m-%d}' AND '{hi:%Y-%m-%d}'
      AND exdate - date BETWEEN 0 AND {MAX_DAYS_TO_EXPIRY}
    """
    df = db.raw_sql(query, date_cols=["date", "exdate", "last_date"])
    if own_connection:
        db.close()

    # OptionMetrics reports strikes multiplied by 1000.
    df["strike_price"] = df["strike_price"] / 1000
    return df


def pull_spx_index(
    start_date=START_DATE, end_date=END_DATE, db=None, wrds_username=WRDS_USERNAME
):
    """Pull the daily SPX index level and its implied dividend yield."""
    own_connection = db is None
    if own_connection:
        db = wrds.Connection(wrds_username=wrds_username)
    query = f"""
    SELECT p.secid, p.date, p.open, p.high, p.low, p.close, p.return,
           d.rate AS dividend_yield
    FROM optionm.secprd AS p
    LEFT JOIN optionm.idxdvd AS d
      ON p.secid = d.secid AND p.date = d.date
    WHERE p.secid = {SPX_SECID}
      AND p.date BETWEEN '{start_date:%Y-%m-%d}' AND '{end_date:%Y-%m-%d}'
    """
    df = db.raw_sql(query, date_cols=["date"])
    if own_connection:
        db.close()
    return df.sort_values("date").reset_index(drop=True)


def pull_spx_forward_prices(
    start_date=START_DATE, end_date=END_DATE, db=None, wrds_username=WRDS_USERNAME
):
    """Pull OptionMetrics' SPX forward prices, one row per date and expiration."""
    own_connection = db is None
    if own_connection:
        db = wrds.Connection(wrds_username=wrds_username)
    frames = []
    for year in option_years(start_date, end_date):
        query = f"""
        SELECT secid, date, expiration, amsettlement, forwardprice
        FROM optionm.fwdprd{year}
        WHERE secid = {SPX_SECID}
          AND date BETWEEN '{start_date:%Y-%m-%d}' AND '{end_date:%Y-%m-%d}'
          AND expiration - date BETWEEN 0 AND {MAX_DAYS_TO_EXPIRY}
        """
        frames.append(db.raw_sql(query, date_cols=["date", "expiration"]))
    if own_connection:
        db.close()
    return pd.concat(frames, ignore_index=True)


def pull_zero_curve(
    start_date=START_DATE, end_date=END_DATE, db=None, wrds_username=WRDS_USERNAME
):
    """Pull the OptionMetrics zero-coupon curve (rates in percent, maturity in days)."""
    own_connection = db is None
    if own_connection:
        db = wrds.Connection(wrds_username=wrds_username)
    query = f"""
    SELECT date, days, rate
    FROM optionm.zerocd
    WHERE date BETWEEN '{start_date:%Y-%m-%d}' AND '{end_date:%Y-%m-%d}'
    """
    df = db.raw_sql(query, date_cols=["date"])
    if own_connection:
        db.close()
    return df.sort_values(["date", "days"]).reset_index(drop=True)


def load_spx_options(data_dir=DATA_DIR, start_date=START_DATE, end_date=END_DATE):
    """Load the cached SPX option quotes for all years in [start_date, end_date]."""
    frames = [
        pd.read_parquet(option_file_path(y, data_dir))
        for y in option_years(start_date, end_date)
    ]
    return pd.concat(frames, ignore_index=True)


def load_spx_index(data_dir=DATA_DIR):
    """Load the cached daily SPX index level and dividend yield."""
    return pd.read_parquet(Path(data_dir) / "optionmetrics" / "spx_index.parquet")


def load_spx_forward_prices(data_dir=DATA_DIR):
    """Load the cached OptionMetrics SPX forward prices."""
    return pd.read_parquet(
        Path(data_dir) / "optionmetrics" / "spx_forward_prices.parquet"
    )


def load_zero_curve(data_dir=DATA_DIR):
    """Load the cached OptionMetrics zero-coupon curve."""
    return pd.read_parquet(Path(data_dir) / "optionmetrics" / "zero_curve.parquet")


def pull_live_window(db=None, wrds_username=WRDS_USERNAME):
    """Pull SPX options, forwards, and the zero curve for the live validation window.

    Returns (options, forwards, zero_curve): the same tables as the paper-window pull,
    over LIVE_START_DATE to LIVE_END_DATE (the zero curve starts a few days earlier).
    """
    own_connection = db is None
    if own_connection:
        db = wrds.Connection(wrds_username=wrds_username)
    start, end = pd.Timestamp(LIVE_START_DATE), pd.Timestamp(LIVE_END_DATE)
    options = pd.concat(
        [
            pull_spx_options_year(year, start, end, db=db)
            for year in option_years(start, end)
        ],
        ignore_index=True,
    )
    forwards = pull_spx_forward_prices(start, end, db=db)
    lookback = start - pd.Timedelta(days=ZERO_CURVE_LOOKBACK_DAYS)
    zero_curve = pull_zero_curve(lookback, end, db=db)
    if own_connection:
        db.close()
    return options, forwards, zero_curve


def load_live_window(data_dir=DATA_DIR):
    """Load the cached live validation window: (options, forwards, zero_curve)."""
    folder = Path(data_dir) / "optionmetrics_live"
    return tuple(pd.read_parquet(folder / name) for name in LIVE_FILES)


if __name__ == "__main__":
    import sys

    if "live" in sys.argv[1:]:
        LIVE_DIR.mkdir(parents=True, exist_ok=True)
        for name, table in zip(LIVE_FILES, pull_live_window()):
            table.to_parquet(LIVE_DIR / name)
            print(f"{name}: {len(table):,} rows")
        sys.exit()

    OPTIONS_DIR.mkdir(parents=True, exist_ok=True)
    db = wrds.Connection(wrds_username=WRDS_USERNAME)

    for year in option_years():
        df = pull_spx_options_year(year, db=db)
        df.to_parquet(option_file_path(year))
        print(f"SPX options {year}: {len(df):,} rows")

    pull_spx_index(db=db).to_parquet(OPTIONS_DIR / "spx_index.parquet")
    pull_spx_forward_prices(db=db).to_parquet(
        OPTIONS_DIR / "spx_forward_prices.parquet"
    )
    pull_zero_curve(db=db).to_parquet(OPTIONS_DIR / "zero_curve.parquet")
    db.close()
