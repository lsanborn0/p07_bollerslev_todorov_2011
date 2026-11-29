"""Pull the CBOE VIX index (FRED series VIXCLS) for data validation.

The VIX is an independent, published estimate of S&P 500 risk-neutral
volatility. We use it to validate our own option-implied variance QV^Q_t
(see ``test_validation_options.py`` and ``validate_options.py``). FRED is free
and needs no API key.
"""

from pathlib import Path

import pandas as pd
import pandas_datareader.data as web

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


def load_vix(data_dir=DATA_DIR):
    """Load the cached VIX series."""
    return pd.read_parquet(Path(data_dir) / "fred_vix.parquet")


if __name__ == "__main__":
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    pull_vix().to_parquet(VIX_PATH)
