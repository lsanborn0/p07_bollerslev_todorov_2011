"""
Pull the daily S&P 500 realized measures of Bollerslev, Patton and Quaedvlieg (2016).

Bollerslev, T., A. J. Patton and R. Quaedvlieg (2016), "Exploiting the Errors: A
Simple Approach for Improved Volatility Forecasting", Journal of Econometrics
192, 1-18. Their public replication package (Andrew Patton's code page, item 12)
includes ``Market/SP500_RV_5min.xlsx``: daily realized measures for the S&P 500
index from 5-minute TAQ returns, April 1997 - August 2013, in daily percent
squared. We keep:

- RV: realized variance, the sum of squared 5-minute returns;
- BPV: bipower variation, a jump-robust estimate of the continuous part;
- RJ: the jump part, max(RV - BPV, 0).

We use them to validate our P panel's RV and its continuous/jump split
(validate_bpq.py, test_validation_bpq.py). The package is free and public; the
data are written to ``_data/`` only (not committed, not redistributed).
"""

import io
import zipfile
from pathlib import Path

import pandas as pd
import requests

from settings import config

DATA_DIR = Path(config("DATA_DIR"))
BPQ_PATH = DATA_DIR / "bpq_sp500_rv_5min.parquet"

BPQ_URL = "https://public.econ.duke.edu/~ap172/BPQ_replication_code_data_20170703.zip"
INNER_ZIP = "BPQ_replication_code_data/BPQ2016_Data.zip"  # the data, inside the package
WORKBOOK = "BPQ2016_Data/Market/SP500_RV_5min.xlsx"  # inside the data zip
COLUMNS = {"Date": "date", "RV": "rv", "BPV": "bpv", "RJ": "rj"}


def read_package(package: bytes) -> pd.DataFrame:
    """
    The S&P 500 daily measures from the replication package, read in memory.

    Nothing is extracted to disk: the data zip is read out of the package and the
    workbook out of the data zip.

    Inputs:
        package (bytes): the replication package (outer zip)

    Returns (pd.DataFrame): date, rv, bpv, rj (daily percent squared), one row per day.
    """
    with zipfile.ZipFile(io.BytesIO(package)) as outer:
        inner_bytes = outer.read(INNER_ZIP)
    with zipfile.ZipFile(io.BytesIO(inner_bytes)) as inner:
        workbook = inner.read(WORKBOOK)
    raw = pd.read_excel(io.BytesIO(workbook), sheet_name=0)
    bpq = raw[list(COLUMNS)].rename(columns=COLUMNS)
    bpq["date"] = pd.to_datetime(bpq["date"].astype(str), format="%Y%m%d")
    return bpq.sort_values("date").reset_index(drop=True)


def download_package(url: str = BPQ_URL) -> bytes:
    """
    Download the replication package (about 30 MB).

    Inputs:
        url (str): the package's address

    Returns (bytes): the zip file.
    """
    response = requests.get(url, timeout=300)
    response.raise_for_status()
    return response.content


def load_bpq(data_dir: Path = DATA_DIR) -> pd.DataFrame:
    """
    The cached BPQ measures.

    Inputs:
        data_dir (Path): the data directory

    Returns (pd.DataFrame): date, rv, bpv, rj (daily percent squared).
    """
    return pd.read_parquet(Path(data_dir) / BPQ_PATH.name)


if __name__ == "__main__":
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    bpq = read_package(download_package())
    bpq.to_parquet(BPQ_PATH, index=False)
    print(
        f"BPQ: {len(bpq):,} days, {bpq['date'].min():%Y-%m-%d} to {bpq['date'].max():%Y-%m-%d}"
    )
