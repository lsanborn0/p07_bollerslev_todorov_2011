"""
Pull daily CRSP records for SPY (permno 84398) from WRDS.

Two uses on the physical-measure (P) side:

- Dividends: SPY's price drops by its dividend on each ex-date (about four a
  year), which the paper's index futures do not. ``realized_measures`` adds the
  dividend back to that day's overnight return.
- Validation: CRSP's daily SPY price return (``retx``) is an independent record
  of the same close-to-close moves our TAQ bars imply (``validate_p_panel``).

Source: ``crsp.dsf_v2``, the CRSP daily stock file in the CIZ (2.0) format, for
SPY_START_DATE to UPDATE_END_DATE. Columns are renamed to short names:
date, prc, prevprc, ret, retx, orddivamt (ordinary cash dividend on the
ex-date), nonorddivamt (non-ordinary distributions).

Output: ``_data/crsp_spy_daily.parquet``.
"""

from pathlib import Path

import pandas as pd
import polars as pl
import wrds

from settings import config

DATA_DIR = Path(config("DATA_DIR"))
# Default "" so modules that only *load* cached data import without credentials (e.g. in CI).
WRDS_USERNAME = config("WRDS_USERNAME", default="")
SPY_START_DATE = config("SPY_START_DATE")
UPDATE_END_DATE = config("UPDATE_END_DATE")

SPY_PERMNO = (
    84398  # "SPDR TRUST" / "SPDR S&P 500 ETF TRUST" in crsp.stksecurityinfohist
)
CRSP_SPY_PATH = DATA_DIR / "crsp_spy_daily.parquet"


def pull_crsp_spy(
    start_date: pd.Timestamp = SPY_START_DATE,
    end_date: pd.Timestamp = UPDATE_END_DATE,
    wrds_username: str = WRDS_USERNAME,
) -> pd.DataFrame:
    """
    Pull SPY's daily CRSP prices, returns and distributions.

    Inputs:
        start_date (pd.Timestamp): first date
        end_date (pd.Timestamp): last date
        wrds_username (str): WRDS username

    Returns (pd.DataFrame): date, prc, prevprc, ret, retx, orddivamt, nonorddivamt.
    """
    query = f"""
    SELECT dlycaldt AS date, dlyprc AS prc, dlyprevprc AS prevprc,
           dlyret AS ret, dlyretx AS retx,
           dlyorddivamt AS orddivamt, dlynonorddivamt AS nonorddivamt
    FROM crsp.dsf_v2
    WHERE permno = {SPY_PERMNO}
      AND dlycaldt BETWEEN '{pd.Timestamp(start_date):%Y-%m-%d}' AND '{pd.Timestamp(end_date):%Y-%m-%d}'
    ORDER BY dlycaldt
    """
    db = wrds.Connection(wrds_username=wrds_username)
    df = db.raw_sql(query, date_cols=["date"])
    db.close()
    return df.astype({c: float for c in df.columns if c != "date"})


def load_crsp_spy(data_dir: Path = DATA_DIR) -> pd.DataFrame:
    """
    Load the cached CRSP daily SPY file.

    Inputs:
        data_dir (Path): data directory

    Returns (pd.DataFrame): the pulled CRSP SPY records.
    """
    return pd.read_parquet(Path(data_dir) / "crsp_spy_daily.parquet")


def dividends_from_crsp(crsp: pd.DataFrame) -> pl.DataFrame:
    """
    SPY's ex-dates and total cash distributions per share.

    Inputs:
        crsp (pd.DataFrame): CRSP daily SPY records with date, orddivamt, nonorddivamt

    Returns (pl.DataFrame): date (pl.Date), dividend, one row per ex-date.
    """
    out = pl.from_pandas(crsp[["date", "orddivamt", "nonorddivamt"]])
    return (
        out.with_columns(
            pl.col("date").cast(pl.Date),
            (
                pl.col("orddivamt").fill_null(0) + pl.col("nonorddivamt").fill_null(0)
            ).alias("dividend"),
        )
        .filter(pl.col("dividend") > 0)
        .select("date", "dividend")
    )


if __name__ == "__main__":
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    df = pull_crsp_spy()
    df.to_parquet(CRSP_SPY_PATH, index=False)
    print(f"CRSP SPY daily: {len(df):,} days -> {CRSP_SPY_PATH}")
