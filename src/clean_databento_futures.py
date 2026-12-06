"""Clean the pulled E-mini futures prices into the 5-minute bars and overnight returns of the P side.

The output has the shape of the replication's SPY panel inputs
(``realized_measures.py``): one row per 5-minute price with the date, time and
price, plus each day's overnight return, so the same realized-measure code runs on it.

Rules
-----
1. Front contract. The paper (Section 5.1) says its prices are S&P 500 futures at
   five-minute intervals from 8:35 to 15:15 Central, but not which contract month
   or how contracts are rolled, so the rule here is our choice: each session uses
   the quarterly contract with the most volume that day (ties go to the nearer
   expiry). Volume moves to the next contract in the week or so before expiry; in
   September 2025 it crossed on the Monday before the Friday expiry, and
   ``test_monitor.py`` allows a roll between 3 and 14 days before expiry. Choosing by
   the same day's volume looks ahead within the day, but the contract is used only
   for that day's own returns.
2. Prices. The price at each of a day's grid times is the contract's last bar at or
   before it (``pull_databento_futures.grid_prices``), so a quiet five minutes
   repeats the previous price. A day whose first price is missing (no bar before
   the first grid time) is dropped.
3. Overnight return. The log change from the previous session's last price to
   today's first price of the SAME contract: on the day the front contract rolls,
   both prices are the new contract's, so the roll's basis (about 50 index points)
   never enters a return. NaN on the first session. Futures pay no dividends, so
   unlike SPY there is no ex-dividend adjustment.

This file only produces tidy data. The realized measures are in
``monitor_measures.py``.
"""

from pathlib import Path

import numpy as np
import pandas as pd

from pull_databento import DATABENTO_DIR
from pull_databento_futures import load_es_futures

BARS_PATH = DATABENTO_DIR / "es_futures_bars.parquet"
OVERNIGHT_PATH = DATABENTO_DIR / "es_futures_overnight.parquet"


def front_contracts(prices):
    """The most-traded contract of each session (ties: the nearer expiry).

    Inputs:
        prices (pd.DataFrame): the grid prices of ``pull_databento_futures``

    Returns (pd.Series): symbol by date.

    >>> p = pd.DataFrame({"date": pd.to_datetime(["2025-09-12"] * 2 + ["2025-09-15"] * 2),
    ...                   "symbol": ["ESU5", "ESZ5"] * 2, "rank": [0, 1] * 2,
    ...                   "volume": [9.0, 1.0, 4.0, 6.0]})
    >>> front_contracts(p).tolist()
    ['ESU5', 'ESZ5']
    """
    contracts = prices.drop_duplicates(["date", "symbol"]).sort_values(
        ["date", "volume", "rank"], ascending=[True, False, True]
    )
    return contracts.groupby("date")["symbol"].first()


def clean_es_futures(prices):
    """Front-contract 5-minute bars and overnight returns.

    Returns (bars, overnight): ``bars`` has date, timestamp, contract, close, for
    the days with a first price; ``overnight`` has date, contract, r_on, r_on_sq.
    """
    prices = prices.sort_values(["date", "symbol", "time"])
    front = front_contracts(prices)
    bars = prices.merge(front.rename("contract"), left_on="date", right_index=True)
    bars = bars[bars["symbol"] == bars["contract"]]
    # the day's first row, not its first non-missing price (``.first()`` skips NaN)
    first_ok = bars.groupby("date")["close"].apply(lambda s: pd.notna(s.iloc[0]))
    bars = bars[bars["date"].isin(first_ok[first_ok].index)]
    bars = bars.rename(columns={"time": "timestamp"})
    bars = bars[["date", "timestamp", "contract", "close"]].reset_index(drop=True)

    first = prices.groupby(["date", "symbol"])["close"].first()
    last = prices.groupby(["date", "symbol"])["close"].last()
    days = sorted(bars["date"].unique())
    rows = []
    for i, day in enumerate(days):
        contract = front[day]
        previous = days[i - 1] if i else None
        last_price = (
            last.get((previous, contract), np.nan) if previous is not None else np.nan
        )
        r_on = np.log(first[(day, contract)]) - np.log(last_price)
        rows.append(
            {"date": day, "contract": contract, "r_on": r_on, "r_on_sq": r_on**2}
        )
    return bars, pd.DataFrame(rows)


def futures_price_at_close(dates, underlyings, prices):
    """The traded price of each day's underlying future at the equity close.

    Inputs:
        dates (pd.Series): session dates
        underlyings (pd.Series): the future each day's options exercise into (``ESZ5``)
        prices (pd.DataFrame): ``pull_databento_futures`` grid prices (date, symbol, time, close)

    Returns (pd.Series): the price at the close (the NYSE close is a grid time), aligned
    with ``dates``; NaN where the future has no price that day.
    """
    from pull_databento import close_time_utc

    close = [close_time_utc(d.strftime("%Y-%m-%d")) for d in dates]
    lookup = prices.assign(date=pd.to_datetime(prices["date"]).astype("datetime64[ns]"))
    lookup = lookup.set_index(["date", "symbol", "time"])["close"]
    keys = list(zip(pd.to_datetime(dates).astype("datetime64[ns]"), underlyings, close))
    return pd.Series(lookup.reindex(keys).to_numpy(), index=dates.index)


def load_es_futures_bars(data_dir=DATABENTO_DIR):
    return pd.read_parquet(Path(data_dir) / BARS_PATH.name)


def load_es_futures_overnight(data_dir=DATABENTO_DIR):
    return pd.read_parquet(Path(data_dir) / OVERNIGHT_PATH.name)


if __name__ == "__main__":
    bars, overnight = clean_es_futures(load_es_futures())
    bars.to_parquet(BARS_PATH)
    overnight.to_parquet(OVERNIGHT_PATH)
    rolls = (overnight["contract"] != overnight["contract"].shift()).sum() - 1
    print(
        f"{bars['date'].nunique()} sessions ({bars['date'].min().date()} to "
        f"{bars['date'].max().date()}), {rolls} front-contract rolls"
    )
