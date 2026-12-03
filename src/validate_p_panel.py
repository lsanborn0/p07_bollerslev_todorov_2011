"""
Data-validation exhibits for the P panel (SPY 5-minute bars from TAQ).

- TAQ vs CRSP: daily SPY price returns from our bars, measured at the NYSE close,
  against CRSP's daily price return (``retx``).

Tested in ``test_validation_p_panel.py``.
"""

from pathlib import Path

import pandas as pd
import polars as pl

from clean_taq import CLEAN_PATH, session_closes
from settings import config

DATA_DIR = Path(config("DATA_DIR"))
OUTPUT_DIR = Path(config("OUTPUT_DIR"))


def daily_close_returns(bars: pl.DataFrame, crsp: pd.DataFrame) -> pl.DataFrame:
    """
    Close-to-close SPY price returns from TAQ bars and from CRSP, aligned by date.

    The TAQ price is the bar ending at the NYSE close (16:00, or 13:00 on early-close
    days), i.e. the last trade at or before the close; SPY's trades after the close
    are not used here. The first day of the bars has no return and is dropped.

    Inputs:
        bars (pl.DataFrame): clean bars (date, timestamp, close)
        crsp (pd.DataFrame): CRSP daily SPY records (date, retx)

    Returns (pl.DataFrame): date, r_taq, r_crsp (simple returns).
    """
    days = pd.DatetimeIndex(sorted(bars["date"].unique().to_list()))
    closes = session_closes(days)
    close_times = pl.DataFrame(
        {
            "date": pl.Series(days.date.tolist(), dtype=pl.Date),
            "timestamp": pl.Series(closes.tolist(), dtype=pl.Datetime("us")),
        }
    )
    at_close = (
        bars.select("date", "timestamp", "close")
        .with_columns(pl.col("timestamp").cast(pl.Datetime("us")))
        .join(close_times, on=["date", "timestamp"])
        .sort("date")
        .with_columns((pl.col("close") / pl.col("close").shift(1) - 1).alias("r_taq"))
        .drop_nulls("r_taq")
    )
    crsp_pl = pl.from_pandas(crsp[["date", "retx"]]).select(
        pl.col("date").cast(pl.Date), pl.col("retx").alias("r_crsp")
    )
    return at_close.join(crsp_pl, on="date").select("date", "r_taq", "r_crsp")


def taq_and_crsp_daily_returns(data_dir: Path = DATA_DIR) -> pl.DataFrame:
    """
    Daily TAQ and CRSP SPY returns over the clean-bar sample, from the cached data.

    Inputs:
        data_dir (Path): data directory

    Returns (pl.DataFrame): date, r_taq, r_crsp.
    """
    from pull_crsp_spy import load_crsp_spy

    bars = pl.read_parquet(CLEAN_PATH).with_columns(pl.col("date").cast(pl.Date))
    return daily_close_returns(bars, load_crsp_spy(data_dir))
