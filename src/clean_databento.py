"""Clean the pulled E-mini option quotes into the tidy panel the Q measures use.

The live monitor builds the paper's tail measures RT^Q and LT^Q (Bollerslev and
Todorov 2011, Section 4.2) from E-mini S&P 500 options, so the output has the
same columns as ``clean_optionmetrics.py`` and goes straight into
``risk_neutral_measures.daily_measures``: the nearest-maturity out-of-the-money
options on each day, with the forward, rate, and maturities. This module applies
the filters in order and records how many rows each one removes, so the effect of
every choice is visible (``_output/databento_filter_counts.*``).

Filters, in order (the same as the OptionMetrics cleaning, minus the contract
and implied-volatility filters, which have no counterpart here):
 1. Valid quotes: bid > 0 and ask > bid (Carr and Wu), on the closing quotes
    (the best bid and offer at 3:00 p.m. Central). A strike with no bid has a
    missing bid and is dropped, which also removes the deep out-of-the-money
    strikes that would otherwise inflate the implied variance.
 2. At least 8 calendar days to expiration (footnote 28 of the paper).
 3. Nearest remaining expiration on each day, across both option series (the
    quarterly ``ES`` and end-of-month ``EW`` options together).
 4. A forward and a rate exist. For options on futures the forward is the price of
    the underlying future, taken from the futures' own trades at the close
    (``clean_databento_futures.futures_price_at_close``). The put-call parity
    forward read off the quote midpoints is kept as ``parity_forward``, a check on
    the quotes (``test_monitor.py``): it agrees with the future to a few hundredths
    of a percent when the market is liquid, and is far off, or missing, when only a
    handful of strikes are quoted.
 5. Out-of-the-money: puts with K < F, calls with K > F.
 6. No arbitrage between strikes (the E-mini panel only): drop an option whose bid is
    above the ask of a nearer-the-money option of the same type. Out of the money,
    a farther strike cannot be worth more, and a bid above a nearer ask would let
    one buy the nearer and sell the farther for a sure profit. It removes quotes
    like a call 39% out of the money bid at 1.80 among neighbours at 0.05-0.15,
    which the interpolation would otherwise carry across the gap to the next strike
    and inflate the right-tail measure by orders of magnitude. Tick-level noise
    (bid 0.05 against ask 0.15) does not trigger it.

The price of an option is the midpoint of the closing bid and offer, as with
OptionMetrics' ``best_bid`` and ``best_offer``.

Time conventions. Option pricing uses calendar time, ``tau_cal`` = days/365, as
in the SPX pipeline. The business-time horizon (trading days to settlement /
252) follows how each series expires (set by the series, ``EW`` or not, as the
exchange specifies it): the quarterly ``ES`` options expire at 8:30 a.m. Central
(the open), like the paper's AM-settled SPX monthlies, so neither the quote day
nor the expiry day's session is counted; the end-of-month ``EW`` options expire
at 3:00 p.m. Central (the close), so the expiry day is counted. Trading days are
the NYSE calendar, as elsewhere in the project.

The rate is the Treasury yield for the option's maturity, interpolated linearly
between the 1-month (30 days) and 3-month (91 days) constant-maturity yields
from FRED and held flat outside, on the last day with a quote at or before the
option's date. It is treated as a continuously compounded rate; the difference
from compounding is below 0.01% of an option's price at these maturities.

This file only produces tidy data. All analysis is in ``risk_neutral_measures.py``.
"""

from pathlib import Path

import numpy as np
import pandas as pd

from clean_databento_futures import futures_price_at_close
from clean_optionmetrics import count_trading_days_between, trading_days
from pull_databento import DATABENTO_DIR, MIN_DAYS_TO_EXPIRY, load_es_options
from pull_databento_futures import load_es_futures
from pull_fred import load_treasury_rates
from settings import config

OUTPUT_DIR = Path(config("OUTPUT_DIR"))

MIN_CALENDAR_DAYS_TO_EXPIRY = MIN_DAYS_TO_EXPIRY  # also used by the pull
N_PARITY_STRIKES = 3  # strikes nearest at-the-money used for the forward
SHORT_RATE_DAYS, LONG_RATE_DAYS = 30, 91  # maturities of DGS1MO and DGS3MO
CLEAN_PATH = DATABENTO_DIR / "es_options_clean.parquet"
FILTER_COUNTS_STEM = OUTPUT_DIR / "databento_filter_counts"
PANEL_COLUMNS = [
    "date", "exdate", "series", "cp_flag", "strike_price", "best_bid", "best_offer",
    "mid", "forward", "parity_forward", "moneyness", "rate", "cal_days_to_expiry",
    "tau_cal", "bus_days_to_settlement", "underlying", "instrument_id",
]  # fmt: skip


def interpolate_rate(dates, days, rates):
    """Treasury rate (decimal) at each date and maturity.

    Inputs:
        dates (pd.Series): option dates
        days (pd.Series): calendar days to expiration
        rates (pd.DataFrame): date, DGS1MO, DGS3MO in percent (``pull_fred``)

    Returns (pd.Series): linear interpolation between 30 and 91 days, flat outside,
    from the last quote at or before each date. Where only one yield is quoted that
    one is used; NaN where there is no quote at all before the date.

    >>> r = pd.DataFrame({"date": pd.to_datetime(["2025-08-01"]), "DGS1MO": [4.0], "DGS3MO": [5.0]})
    >>> d = pd.Series(pd.to_datetime(["2025-08-04"] * 3))
    >>> interpolate_rate(d, pd.Series([20, 60.5, 120]), r).round(4).tolist()
    [0.04, 0.045, 0.05]
    """
    rates = rates.sort_values("date")[["date", "DGS1MO", "DGS3MO"]]
    rates = rates.assign(
        date=rates["date"].astype("datetime64[ns]")
    )  # same unit as dates
    left = pd.DataFrame(
        {"date": pd.to_datetime(dates).to_numpy().astype("datetime64[ns]")}
    ).reset_index()
    quotes = pd.merge_asof(left.sort_values("date"), rates, on="date").sort_values(
        "index"
    )
    short, long_ = quotes["DGS1MO"].to_numpy(), quotes["DGS3MO"].to_numpy()
    short = np.where(np.isnan(short), long_, short)
    long_ = np.where(np.isnan(long_), short, long_)
    weight = np.clip(
        (np.asarray(days, dtype=float) - SHORT_RATE_DAYS)
        / (LONG_RATE_DAYS - SHORT_RATE_DAYS),
        0,
        1,
    )
    return pd.Series((short + weight * (long_ - short)) / 100, index=dates.index)


def parity_forward(expiry_options, rate, tau_cal, n_strikes=N_PARITY_STRIKES):
    """Forward (price of the underlying future) from put-call parity.

    For options on futures, C - P = e^{-r tau} (F - K). At each strike with both a
    call and a put, F = K + (C - P) e^{r tau}; the median over the ``n_strikes``
    strikes nearest the money is returned. NaN if no strike has both.

    "Nearest the money" is judged against a rough forward, the median of the
    estimates over all strikes, not by the smallest |C - P|: far out of the money
    both quotes are near zero, and a stale quote on the in-the-money side (a put at
    0.11 with the strike 400 points above the forward) can make |C - P| small there
    and put the forward hundreds of points off.

    Inputs:
        expiry_options (pd.DataFrame): one expiry's options (strike, cp_flag, mid)
        rate (float): decimal rate
        tau_cal (float): calendar years to expiry
        n_strikes (int): strikes nearest at-the-money to use

    >>> k = np.array([95.0, 100.0, 105.0])
    >>> c = np.maximum(100.2 - k, 0) + 1.0  # F = 100.2, same time value on both sides
    >>> p = np.maximum(k - 100.2, 0) + 1.0
    >>> df = pd.DataFrame({"strike": np.r_[k, k], "cp_flag": ["C"] * 3 + ["P"] * 3, "mid": np.r_[c, p]})
    >>> round(float(parity_forward(df, 0.0, 0.1, n_strikes=1)), 4)
    100.2
    """
    wide = expiry_options.pivot_table(
        index="strike", columns="cp_flag", values="mid", aggfunc="last"
    )
    if not {"C", "P"} <= set(wide.columns):
        return np.nan
    wide = wide.dropna(subset=["C", "P"])
    if wide.empty:
        return np.nan
    estimates = (wide["C"] - wide["P"]) * np.exp(
        rate * tau_cal
    ) + wide.index.to_series()
    rough = estimates.median()
    nearest = (wide.index.to_series() - rough).abs().nsmallest(n_strikes).index
    return float(estimates[nearest].median())


def settlement_trading_days(dates, expirations, series, calendar):
    """Trading days to settlement, by how each series expires.

    ``ES`` (quarterly) options expire at the open, ``EW`` (end-of-month) at the
    close: the expiry day's session is counted for ``EW`` and not for ``ES``. The
    quote day is never counted.

    >>> cal = trading_days("2025-08-25", "2025-09-05")
    >>> d = pd.Series(pd.to_datetime(["2025-08-27", "2025-08-27"]))
    >>> e = pd.Series(pd.to_datetime(["2025-08-29", "2025-08-29"]))
    >>> settlement_trading_days(d, e, pd.Series(["ES", "EW"]), cal).tolist()
    [1, 2]
    """
    at_open = count_trading_days_between(dates, expirations, calendar)
    at_close = count_trading_days_between(
        dates, expirations + pd.DateOffset(days=1), calendar
    )
    return at_close.where(series == "EW", at_open)


def no_arbitrage_quotes(df):
    """Whether each out-of-the-money option passes the no-arbitrage check across strikes.

    Within a date and option type, ordered from the money outward (calls by rising
    strike, puts by falling strike), an option nearer the money must not have an ask
    below the bid of one farther out. Two quotes that conflict cannot both be right,
    but the check does not say which is wrong: one stale quote with an ask far below
    its neighbors conflicts with every farther strike, and dropping all of those
    would empty the day. So the quote in the most conflicts is dropped, then the
    conflicts are counted again, until none remain; of a lone conflicting pair the
    farther strike is dropped.

    >>> d = pd.DataFrame({"date": "d", "cp_flag": "C", "strike": [10, 11, 12, 13],
    ...                   "best_bid": [1.0, 0.5, 60.0, 0.1], "best_offer": [1.2, 0.7, 70.0, 0.3]})
    >>> no_arbitrage_quotes(d).tolist()
    [True, True, False, True]
    >>> d = pd.DataFrame({"date": "d", "cp_flag": "C", "strike": [10, 11, 12, 13],
    ...                   "best_bid": [5.0, 0.18, 4.0, 3.5], "best_offer": [5.5, 0.2, 4.5, 4.0]})
    >>> no_arbitrage_quotes(d).tolist()  # the low quote at 11 goes, not the two behind it
    [True, False, True, True]
    """
    ok = pd.Series(True, index=df.index)
    for (_, cp_flag), group in df.groupby(["date", "cp_flag"]):
        group = group.sort_values("strike", ascending=cp_flag == "C")
        bid = group["best_bid"].to_numpy()
        ask = group["best_offer"].to_numpy()
        # conflict[i, j]: i is nearer the money than j and j's bid is above i's ask
        conflict = np.triu(bid[None, :] > ask[:, None], k=1)
        keep = np.ones(len(group), dtype=bool)
        while conflict.any():
            degree = conflict.sum(axis=0) + conflict.sum(axis=1)
            worst = len(degree) - 1 - np.argmax(degree[::-1])  # ties: the farther one
            keep[worst] = False
            conflict[worst, :] = False
            conflict[:, worst] = False
        ok[group.index] = keep
    return ok


def clean_es_options(options, rates, futures=None):
    """Apply the filters in order. Returns (clean panel, filter-count table).

    Inputs:
        options (pd.DataFrame): ``pull_databento.load_es_options`` (one row per
            contract per session, with its closing quote)
        rates (pd.DataFrame): ``pull_fred.load_treasury_rates``
        futures (pd.DataFrame | None): ``pull_databento_futures`` grid prices. The
            forward is the underlying future's price at the close; without them (as
            in tests with synthetic quotes) it is the put-call parity forward.
    """
    counts = []

    def record(step, df):
        counts.append({"step": step, "rows": len(df), "days": df["date"].nunique()})

    df = options.copy()
    record("Raw pull (ES and EW options, nearest expiry >= 8 days)", df)

    df = df[(df["best_bid"] > 0) & (df["best_offer"] > df["best_bid"])]
    record("Valid quote: bid > 0 and ask > bid", df)
    df = df.assign(mid=(df["best_bid"] + df["best_offer"]) / 2)

    df = df[df["days_to_expiry"] >= MIN_CALENDAR_DAYS_TO_EXPIRY]
    record(f"At least {MIN_CALENDAR_DAYS_TO_EXPIRY} calendar days to expiry", df)

    df = df[df["expiration"] == df.groupby("date")["expiration"].transform("min")]
    record("Nearest remaining expiration", df)

    df = df.assign(
        tau_cal=df["days_to_expiry"] / 365,
        rate=interpolate_rate(df["date"], df["days_to_expiry"], rates),
    )
    forwards = {
        key: parity_forward(group, group["rate"].iloc[0], group["tau_cal"].iloc[0])
        for key, group in df.groupby(["date", "expiration"])
    }
    df["parity_forward"] = [forwards[key] for key in zip(df["date"], df["expiration"])]
    if futures is None:
        df["forward"] = df["parity_forward"]
    else:
        df["forward"] = futures_price_at_close(df["date"], df["underlying"], futures)
    df = df[df["forward"].notna() & df["rate"].notna()]
    record("Forward and rate available", df)

    otm_put = (df["cp_flag"] == "P") & (df["strike"] < df["forward"])
    otm_call = (df["cp_flag"] == "C") & (df["strike"] > df["forward"])
    df = df[otm_put | otm_call]
    record("Out-of-the-money (relative to forward)", df)

    df = df[no_arbitrage_quotes(df)]
    record("No bid above a nearer strike's ask", df)

    def finish(panel):
        table = pd.DataFrame(counts)
        table["rows_removed"] = (-table["rows"].diff()).fillna(0).astype(int)
        return panel.reset_index(drop=True), table

    if df.empty:  # e.g. no futures price on any day
        return finish(pd.DataFrame(columns=PANEL_COLUMNS))

    df = df.rename(columns={"strike": "strike_price", "expiration": "exdate"})
    df = df.assign(
        moneyness=df["strike_price"] / df["forward"],
        cal_days_to_expiry=df["days_to_expiry"],
    )
    calendar = trading_days(
        df["date"].min(), df["exdate"].max() + pd.DateOffset(days=1)
    )
    df["bus_days_to_settlement"] = settlement_trading_days(
        df["date"], df["exdate"], df["series"], calendar
    )

    df = df[PANEL_COLUMNS].sort_values(["date", "cp_flag", "strike_price"])
    return finish(df)


def load_clean_es_options(data_dir=DATABENTO_DIR):
    """Load the cleaned nearest-maturity OTM E-mini option panel."""
    return pd.read_parquet(Path(data_dir) / CLEAN_PATH.name)


def write_filter_counts(counts, stem=FILTER_COUNTS_STEM):
    """Save the filter-by-filter counts as CSV and as a LaTeX table."""
    stem.parent.mkdir(parents=True, exist_ok=True)
    counts.to_csv(stem.with_suffix(".csv"), index=False)
    table = counts.rename(
        columns={
            "step": "Filter",
            "rows": "Options",
            "days": "Trading days",
            "rows_removed": "Removed",
        }
    )
    table.to_latex(
        stem.with_suffix(".tex"),
        index=False,
        formatters={c: "{:,}".format for c in ["Options", "Trading days", "Removed"]},
        column_format="lrrr",
    )


if __name__ == "__main__":
    clean, counts = clean_es_options(
        load_es_options(), load_treasury_rates(), load_es_futures()
    )
    clean.to_parquet(CLEAN_PATH)
    write_filter_counts(counts)
    print(counts.to_string(index=False))
