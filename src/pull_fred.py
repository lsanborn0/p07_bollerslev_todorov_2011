"""Pull the CBOE VIX index (FRED series VIXCLS) for data validation, and Treasury rates.

The VIX is an independent, published estimate of S&P 500 risk-neutral
volatility. We use it to validate our own option-implied variance QV^Q_t
(see ``test_validation_options.py`` and ``validate_options.py``). FRED is free
and needs no API key. ``python pull_fred.py update`` pulls the update's span
(after END_DATE, through UPDATE_END_DATE) into ``fred_vix_update.parquet``.

``python pull_fred.py rates`` pulls the 1-month and 3-month constant-maturity
Treasury yields (DGS1MO, DGS3MO) for the live monitor's discounting, over the
LIVE_START_DATE through LIVE_BACKFILL_END_DATE (``--latest``: the last
``RATES_LOOKBACK_DAYS`` days through today).
"""

from pathlib import Path

import pandas as pd
import pandas_datareader.data as web

from samples import REPLICATION, Sample, sample_from_argv
from settings import config

DATA_DIR = Path(config("DATA_DIR"))
START_DATE = config("START_DATE")
END_DATE = config("END_DATE")
VIX_PATH = DATA_DIR / "fred_vix.parquet"
RATES_PATH = DATA_DIR / "fred_treasury_rates.parquet"
RATES_SERIES = ["DGS1MO", "DGS3MO"]  # percent, bond-equivalent yield
# The rate is read on the last day with a quote at or before the option date, so the
# window starts before the first option date (FRED has no rate on holidays).
RATES_LOOKBACK_DAYS = 10


def pull_vix(start_date=START_DATE, end_date=END_DATE):
    """Download daily VIX closes from FRED as a two-column frame (date, VIX)."""
    df = web.DataReader("VIXCLS", "fred", start_date, end_date)
    df = df.rename(columns={"VIXCLS": "VIX"}).rename_axis("date").reset_index()
    return df.dropna()


def pull_treasury_rates(start_date, end_date):
    """Download daily 1- and 3-month Treasury yields (percent) from FRED.

    Returns (pd.DataFrame): date, DGS1MO, DGS3MO; days when FRED has no quote for
    either series (holidays) are dropped, and a missing quote for one series stays NaN.
    """
    df = web.DataReader(RATES_SERIES, "fred", start_date, end_date)
    return df.rename_axis("date").reset_index().dropna(how="all", subset=RATES_SERIES)


def load_treasury_rates(data_dir=DATA_DIR):
    """Load the cached Treasury yields."""
    return pd.read_parquet(Path(data_dir) / "fred_treasury_rates.parquet")


def load_vix(data_dir: Path = DATA_DIR, sample: Sample = REPLICATION) -> pd.DataFrame:
    """
    Load a sample's cached VIX series.

    Inputs:
        data_dir (Path): the data folder
        sample (Sample): REPLICATION or UPDATE

    Returns (pd.DataFrame): the daily VIX close from FRED.
    """
    return pd.read_parquet(sample.path(data_dir, "fred_vix", "parquet"))


if __name__ == "__main__":
    import sys

    DATA_DIR.mkdir(parents=True, exist_ok=True)
    if "rates" in sys.argv[1:]:
        if "--latest" in sys.argv[1:]:
            end = pd.Timestamp.today().normalize()
            start = end - pd.DateOffset(days=RATES_LOOKBACK_DAYS)
        else:
            end = pd.Timestamp(config("LIVE_BACKFILL_END_DATE"))
            start = pd.Timestamp(config("LIVE_START_DATE")) - pd.DateOffset(
                days=RATES_LOOKBACK_DAYS
            )
        pull_treasury_rates(start, end).to_parquet(RATES_PATH)
    elif (sample := sample_from_argv()) == REPLICATION:
        pull_vix().to_parquet(VIX_PATH)
    else:
        vix = pull_vix(sample.data_start, sample.data_end)
        vix.to_parquet(sample.path(DATA_DIR, "fred_vix", "parquet"))
