"""Pull the CBOE VIX index (FRED series VIXCLS) for data validation.

The VIX is an independent, published estimate of S&P 500 risk-neutral
volatility. We use it to validate our own option-implied variance QV^Q_t
(see ``test_validation_options.py`` and ``validate_options.py``). FRED is free
and needs no API key. ``python pull_fred.py update`` pulls the update's span
(after END_DATE, through UPDATE_END_DATE) into ``fred_vix_update.parquet``.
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


def pull_vix(start_date=START_DATE, end_date=END_DATE):
    """Download daily VIX closes from FRED as a two-column frame (date, VIX)."""
    df = web.DataReader("VIXCLS", "fred", start_date, end_date)
    df = df.rename(columns={"VIXCLS": "VIX"}).rename_axis("date").reset_index()
    return df.dropna()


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
    sample = sample_from_argv()
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    if sample == REPLICATION:
        pull_vix().to_parquet(VIX_PATH)
    else:
        vix = pull_vix(sample.data_start, sample.data_end)
        vix.to_parquet(sample.path(DATA_DIR, "fred_vix", "parquet"))
