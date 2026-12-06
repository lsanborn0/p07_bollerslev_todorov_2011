"""Clean the raw OptionMetrics SPX pull into a tidy panel of nearest-maturity OTM options.

Bollerslev and Todorov (2011, Section 4.2) build their risk-neutral measures
from "the closest to maturity options for day t with at least eight calendar
days to expiration", after applying quote filters "similar to the ones used by
Carr and Wu (2003, 2009)". This module applies those filters in order and
records how many rows each one removes, so the effect of every choice is
visible in the report (``_output/optionmetrics_filter_counts.*``).

Filters, in order:
 1. Standard monthly contracts: AM-settled, no OptionMetrics expiry indicator
    (drops weeklies 'w', end-of-month 'm', and PM-settled quarterlies). These
    are the Saturday-expiring options the paper describes in footnote 28.
 2. Valid quotes: bid > 0 and ask > bid (Carr and Wu).
 3. OptionMetrics implied volatility available. OptionMetrics leaves it blank
    when a quote violates no-arbitrage bounds, so this screens out bad quotes.
    (The tail measures re-solve vols from mid prices; see risk_neutral_measures.py.)
 4. At least 8 calendar days to expiration.
 5. Nearest remaining expiration on each day.
 6. Out-of-the-money: puts with K < F, calls with K > F, where F is the
    OptionMetrics forward price for that expiration (Carr and Wu use OTM only).

The output adds, per row: the forward F, the zero-coupon rate r interpolated
to the option's calendar maturity, the calendar maturity in years
(``tau_cal`` = days/365), the settlement date, and the number of trading days
to settlement (``bus_days_to_settlement``), which the paper uses for its
business-time convention.

This file only produces tidy data. All analysis is in ``risk_neutral_measures.py``.
"""

from pathlib import Path

import numpy as np
import pandas as pd
import pandas_market_calendars as mcal

from pull_optionmetrics import (
    load_spx_forward_prices,
    load_spx_options,
    load_zero_curve,
)
from samples import REPLICATION, Sample, sample_from_argv
from settings import config

DATA_DIR = Path(config("DATA_DIR"))
OUTPUT_DIR = Path(config("OUTPUT_DIR"))

MIN_CALENDAR_DAYS_TO_EXPIRY = 8
CLEAN_PATH = DATA_DIR / "spx_options_clean.parquet"
FILTER_COUNTS_STEM = OUTPUT_DIR / "optionmetrics_filter_counts"


def trading_days(start, end):
    """NYSE trading days between start and end (inclusive), as a DatetimeIndex.

    Uses the exchange calendar so holidays and unscheduled closures
    (e.g. 9/11, the 2004 and 2007 presidential funerals) are excluded.

    >>> days = trading_days("2001-09-07", "2001-09-18")  # closed Sep 11-14
    >>> [d.strftime("%m-%d") for d in days]
    ['09-07', '09-10', '09-17', '09-18']
    """
    nyse = mcal.get_calendar("NYSE")
    return nyse.valid_days(start_date=start, end_date=end).tz_localize(None)


def settlement_date(exdate):
    """Date on which a standard SPX option is settled (at the open).

    OptionMetrics records standard monthlies as expiring on Saturday before
    February 2015 and on Friday afterwards; both settle at Friday's open.

    >>> settlement_date(pd.Series(pd.to_datetime(["2008-10-18", "2016-01-15"]))).dt.strftime("%Y-%m-%d").tolist()
    ['2008-10-17', '2016-01-15']
    """
    is_saturday = exdate.dt.dayofweek == 5
    return exdate - pd.to_timedelta(is_saturday.astype(int), unit="D")


def count_trading_days_between(dates, settlements, calendar):
    """Number of trading days strictly after ``dates`` and strictly before ``settlements``.

    AM-settled options settle at Friday's open, so neither the quote day nor
    the settlement day's session is counted. With this convention the median
    option in the paper's sample has 14 days left, matching footnote 28.

    >>> cal = trading_days("2008-10-01", "2008-10-31")
    >>> d = pd.Series(pd.to_datetime(["2008-10-08"]))
    >>> s = pd.Series(pd.to_datetime(["2008-10-17"]))
    >>> count_trading_days_between(d, s, cal).tolist()
    [6]
    """
    cal = calendar.values
    after_quote = np.searchsorted(cal, dates.values, side="right")
    before_settle = np.searchsorted(cal, settlements.values, side="left")
    return pd.Series(before_settle - after_quote, index=dates.index)


def interpolate_zero_rate(options, zero_curve):
    """Zero-coupon rate (decimal, continuously compounded) at each option's maturity.

    OptionMetrics' ``zerocd`` gives rates in percent at a set of maturities
    (in calendar days) for each date; we interpolate linearly in maturity and
    hold the rate flat beyond the shortest or longest available point.

    The curve is missing on days the bond market is closed but stocks trade
    (Columbus Day, Veterans Day); on those days we use the most recent
    earlier curve.
    """
    rates = {}
    for date, curve in zero_curve.groupby("date"):
        rates[date] = (curve["days"].to_numpy(), curve["rate"].to_numpy() / 100)
    curve_dates = pd.DatetimeIndex(sorted(rates))
    out = np.full(len(options), np.nan)
    days = options["cal_days_to_expiry"].to_numpy()
    for date, idx in options.groupby("date").indices.items():
        pos = curve_dates.searchsorted(date, side="right") - 1
        if pos >= 0:
            x, y = rates[curve_dates[pos]]
            out[idx] = np.interp(days[idx], x, y)
    return pd.Series(out, index=options.index)


def clean_spx_options(options, forwards, zero_curve):
    """Apply the paper's filters in order. Returns (clean panel, filter-count table)."""
    counts = []

    def record(step, df):
        counts.append({"step": step, "rows": len(df), "days": df["date"].nunique()})

    df = options.copy()
    record("Raw pull (SPX, <= 60 days to expiry)", df)

    df = df[df["expiry_indicator"].isna() & (df["am_settlement"] == 1)]
    record("Standard AM-settled monthly contracts", df)

    df = df[(df["best_bid"] > 0) & (df["best_offer"] > df["best_bid"])]
    record("Valid quote: bid > 0 and ask > bid", df)

    df = df[df["impl_volatility"].notna()]
    record("Implied volatility available", df)

    df = df.assign(cal_days_to_expiry=(df["exdate"] - df["date"]).dt.days)
    df = df[df["cal_days_to_expiry"] >= MIN_CALENDAR_DAYS_TO_EXPIRY]
    record(f"At least {MIN_CALENDAR_DAYS_TO_EXPIRY} calendar days to expiry", df)

    nearest = df.groupby("date")["exdate"].transform("min")
    df = df[df["exdate"] == nearest]
    record("Nearest remaining expiration", df)

    fwd = forwards[forwards["amsettlement"] == 1][
        ["date", "expiration", "forwardprice"]
    ]
    fwd = fwd.rename(columns={"expiration": "exdate", "forwardprice": "forward"})
    df = df.merge(fwd, on=["date", "exdate"], how="inner")
    otm_put = (df["cp_flag"] == "P") & (df["strike_price"] < df["forward"])
    otm_call = (df["cp_flag"] == "C") & (df["strike_price"] > df["forward"])
    df = df[otm_put | otm_call]
    record("Out-of-the-money (relative to forward)", df)

    df = df.assign(
        mid=(df["best_bid"] + df["best_offer"]) / 2,
        moneyness=df["strike_price"] / df["forward"],
        tau_cal=df["cal_days_to_expiry"] / 365,
        settlement=settlement_date(df["exdate"]),
    )
    calendar = trading_days(df["date"].min(), df["settlement"].max())
    df["bus_days_to_settlement"] = count_trading_days_between(
        df["date"], df["settlement"], calendar
    )
    df["rate"] = interpolate_zero_rate(df, zero_curve)

    columns = [
        "date", "exdate", "settlement", "cp_flag", "strike_price", "best_bid",
        "best_offer", "mid", "impl_volatility", "volume", "open_interest",
        "forward", "moneyness", "rate", "cal_days_to_expiry", "tau_cal",
        "bus_days_to_settlement", "optionid",
    ]  # fmt: skip
    df = df[columns].sort_values(["date", "cp_flag", "strike_price"])
    counts = pd.DataFrame(counts)
    counts["rows_removed"] = (-counts["rows"].diff()).fillna(0).astype(int)
    return df.reset_index(drop=True), counts


def load_clean_options(
    data_dir: Path = DATA_DIR, sample: Sample = REPLICATION
) -> pd.DataFrame:
    """
    Load a sample's cleaned nearest-maturity OTM SPX option panel.

    Inputs:
        data_dir (Path): the data folder
        sample (Sample): REPLICATION or UPDATE

    Returns (pd.DataFrame): one row per kept option quote.
    """
    return pd.read_parquet(sample.path(data_dir, "spx_options_clean", "parquet"))


def write_filter_counts(counts, stem=FILTER_COUNTS_STEM):
    """Save the filter-by-filter counts as CSV and as a LaTeX table for the report."""
    stem.parent.mkdir(parents=True, exist_ok=True)
    counts.to_csv(stem.with_suffix(".csv"), index=False)
    table = counts.rename(
        columns={"step": "Filter", "rows": "Options", "days": "Trading days",
                 "rows_removed": "Removed"}
    )  # fmt: skip
    table.to_latex(
        stem.with_suffix(".tex"),
        index=False,
        formatters={c: "{:,}".format for c in ["Options", "Trading days", "Removed"]},
        column_format="lrrr",
    )


if __name__ == "__main__":
    # The update's raw pull already keeps only standard monthlies (pull_optionmetrics.py),
    # so its first two filter counts are equal.
    sample = sample_from_argv()
    clean, counts = clean_spx_options(
        load_spx_options(sample=sample),
        load_spx_forward_prices(sample=sample),
        load_zero_curve(sample=sample),
    )
    clean.to_parquet(sample.path(DATA_DIR, "spx_options_clean", "parquet"))
    write_filter_counts(
        counts, OUTPUT_DIR / f"optionmetrics_filter_counts{sample.suffix}"
    )
    print(counts.to_string(index=False))
