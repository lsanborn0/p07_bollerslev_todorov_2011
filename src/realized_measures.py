"""
Build the physical-measure (P) panel from SPY 5-minute bars.

Implements the realized measures of Bollerslev and Todorov (2011), Section III.A
(eqs. 22-26), and the truncation levels of Appendix B (eq. A10):

- intraday log increments r_{t,i}, i = 1..80, between the 81 prices of a full day
  (09:35-16:15 ET, the paper's 8:35-15:15 CST);
- realized variance RV_t = sum_i r_{t,i}^2, split into continuous variation CV_t
  (|r| <= alpha_{t,i}) and right/left jump variation RJV_t (r > alpha_{t,i}) and
  LJV_t (r < -alpha_{t,i}), so RV = CV + RJV + LJV;
- the overnight return from one day's last price to the next day's first, with
  SPY's dividend added back on ex-dates;
- the time-of-day factor TOD_i and the time-varying jump thresholds alpha_{t,i}.

The time-of-day factor and alpha-bar are estimated on P_ESTIMATION_START_DATE to
P_ESTIMATION_END_DATE (settings.py). Deviations from the paper are listed in
docs_src/site/deviations.md.

Output (``_data/p_panel/``):
- ``increments.parquet``: every 5-minute increment with its threshold alpha_{t,i}
  and jump sign (+1, -1, 0), so the 0.6% tail cutoff or the window can be varied
  downstream without recomputing;
- ``daily_realized.parquet``: RV, CV, RJV, LJV, overnight return, counts;
- ``tod_factor.parquet``: TOD_i by bar (Figure 6).
"""

from dataclasses import dataclass
from datetime import date
from pathlib import Path

import numpy as np
import polars as pl

from settings import config

DATA_DIR = Path(config("DATA_DIR"))
P_ESTIMATION_START_DATE = config("P_ESTIMATION_START_DATE")
P_ESTIMATION_END_DATE = config("P_ESTIMATION_END_DATE")

FULL_DAY_INCREMENTS = 80  # 81 prices per day
N_PRICES = FULL_DAY_INCREMENTS + 1
DELTA_N = 1 / N_PRICES  # the paper's Delta_n = 1/n, n = 81 prices
VARPI = 0.49  # the paper's varpi in the truncation level alpha * Delta_n^varpi


@dataclass
class PPanel:
    """
    The P panel: every intraday increment, daily realized measures, and the time-of-day factor.
    """

    increments: pl.DataFrame
    daily: pl.DataFrame
    tod: pl.DataFrame


def increments_long(bars: pl.DataFrame) -> pl.DataFrame:
    """
    Intraday log increments, one row per 5-minute increment.

    Inputs:
        bars (pl.DataFrame): clean 5-minute bars with date, timestamp, close, n_trades

    Returns (pl.DataFrame): date, timestamp (end of the increment), bar (1..80),
    day_index (0-based position of the date), r, n_trades (of the ending bar).
    """
    return (
        bars.sort("timestamp")
        .with_columns(
            pl.col("close").log().diff().over("date").alias("r"),
            pl.int_range(pl.len()).over("date").alias("bar"),
            (pl.col("date").rank("dense") - 1).cast(pl.Int64).alias("day_index"),
        )
        .filter(pl.col("bar") > 0)
        .select("date", "timestamp", "bar", "day_index", "r", "n_trades")
    )


def increments_matrix(inc: pl.DataFrame) -> tuple[np.ndarray, np.ndarray]:
    """
    Arrange intraday log increments as a days x 80 matrix.

    Inputs:
        inc (pl.DataFrame): the output of increments_long

    Returns (tuple[np.ndarray, np.ndarray]): the trading dates and the days x 80 matrix of
    log increments, NaN after the last bar of a short (early-close) day.
    """
    dates = inc["date"].unique(maintain_order=True).to_numpy()
    r = np.full((len(dates), FULL_DAY_INCREMENTS), np.nan)
    r[inc["day_index"].to_numpy(), inc["bar"].to_numpy() - 1] = inc["r"].to_numpy()
    return dates, r


def bipower_alpha_bar(r: np.ndarray) -> float:
    """
    The paper's average-volatility truncation constant alpha-bar (Appendix B).

    Inputs:
        r (np.ndarray): days x 80 intraday log increments of full days

    Returns (float): 3 * sqrt(pi/2 * mean over days of sum_i |r_i||r_{i-1}|).
    """
    bipower = np.nansum(np.abs(r[:, 1:]) * np.abs(r[:, :-1]), axis=1)
    return float(3 * np.sqrt(np.pi / 2 * bipower.mean()))


def time_of_day_factor(r: np.ndarray, alpha_bar: float) -> np.ndarray:
    """
    The paper's time-of-day factor TOD_i (Appendix B, eq. A10).

    TOD_i is the mean truncated squared return in bar i divided by the mean
    truncated squared return over all bars, with one truncation level
    alpha_bar * Delta_n^0.49 for every bar. As printed, the denominator of (A10)
    has no truncation indicator and an undefined upper limit M; we truncate both
    sums (M = 80), which is what makes NOI_i put "numerator and denominator in the
    same units" and gives TOD a mean of 1 (see docs_src/site/deviations.md).

    Inputs:
        r (np.ndarray): days x 80 intraday log increments of full days
        alpha_bar (float): the truncation constant from bipower_alpha_bar

    Returns (np.ndarray): TOD_i for the 80 increments of the day.
    """
    kept = np.abs(r) <= alpha_bar * DELTA_N**VARPI
    sq_kept = np.where(kept, r**2, 0.0)
    per_bar = sq_kept.sum(axis=0) / kept.sum(axis=0)
    overall = sq_kept.sum() / kept.sum()
    return per_bar / overall


def jump_thresholds(
    r: np.ndarray, tod: np.ndarray, alpha_bar: float
) -> tuple[np.ndarray, np.ndarray]:
    """
    Time-varying jump thresholds alpha_{t,i} and continuous variation CV_t (Appendix B).

    alpha_{t,i} = 3 * sqrt(CV_{t-1} * TOD_i) * Delta_n^0.49, where CV_{t-1} is the
    previous day's continuous variation, itself truncated at alpha_{t-1,i}; the
    recursion runs day by day. The first day uses alpha_bar in place of
    3 * sqrt(CV_{t-1}). An early-close day covers only part of the day's variance,
    so its CV is scaled up by sum(TOD) / sum(TOD over the bars it has) before it
    sets the next day's threshold (our choice; the paper's futures always have 81
    prices). The CV returned for the day itself is not scaled.

    Inputs:
        r (np.ndarray): days x 80 intraday log increments, NaN where a day has no bar
        tod (np.ndarray): the time-of-day factor, length 80
        alpha_bar (float): the truncation constant from bipower_alpha_bar

    Returns (tuple[np.ndarray, np.ndarray]): alpha (days x 80) and CV (length days).
    """
    n_days = r.shape[0]
    present = ~np.isnan(r)
    full_day_share = (present * tod).sum(axis=1) / tod.sum()
    alpha = np.empty_like(r)
    cv = np.empty(n_days)
    scale = np.sqrt(tod) * DELTA_N**VARPI
    sq = np.nan_to_num(r) ** 2
    for t in range(n_days):
        if t == 0:
            level = alpha_bar
        else:
            level = 3 * np.sqrt(cv[t - 1] / full_day_share[t - 1])
        alpha[t] = level * scale
        cv[t] = np.where(sq[t] <= alpha[t] ** 2, sq[t], 0.0).sum()
    return alpha, cv


def overnight_returns(bars: pl.DataFrame, dividends: pl.DataFrame) -> pl.DataFrame:
    """
    Overnight log returns, from the previous trading day's last price to today's first.

    This is the paper's (p_{t+pi_t} - p_t): the variation between the last price of
    one day (16:15 ET, or 13:15 after an early close) and the first price of the
    next (09:35 ET). It is null on the first day of the sample. SPY's price drops
    by its dividend on the ex-date, which index futures do not, so the dividend is
    added back to the first price on that day (our adjustment).

    Inputs:
        bars (pl.DataFrame): clean bars (date, timestamp, close)
        dividends (pl.DataFrame): ex-dates and cash dividends per share (date, dividend)

    Returns (pl.DataFrame): date, r_on, r_on_sq.
    """
    first_last = (
        bars.sort("timestamp")
        .group_by("date", maintain_order=True)
        .agg(
            pl.col("close").first().alias("first"), pl.col("close").last().alias("last")
        )
        .join(dividends.select("date", "dividend"), on="date", how="left")
        .with_columns(pl.col("dividend").fill_null(0.0))
    )
    return first_last.select(
        "date",
        (
            (pl.col("first") + pl.col("dividend")).log() - pl.col("last").shift(1).log()
        ).alias("r_on"),
    ).with_columns((pl.col("r_on") ** 2).alias("r_on_sq"))


def build_p_panel(
    bars: pl.DataFrame,
    dividends: pl.DataFrame,
    est_start: date | None = None,
    est_end: date | None = None,
) -> PPanel:
    """
    Compute the P panel from clean SPY 5-minute bars.

    alpha-bar and TOD are estimated on the full (81-price) days between est_start
    and est_end; every day in ``bars`` then gets its realized measures.

    Inputs:
        bars (pl.DataFrame): clean bars (date, timestamp, close, n_trades), as clean_taq writes them
        dividends (pl.DataFrame): SPY ex-dates and cash dividends (date, dividend)
        est_start (date | None): first day of the estimation window (default: first day of bars)
        est_end (date | None): last day of the estimation window (default: last day of bars)

    Returns (PPanel): the daily realized measures and the time-of-day factor.
    """
    inc = increments_long(bars)
    dates, r = increments_matrix(inc)
    n_increments = (~np.isnan(r)).sum(axis=1)
    early_close = n_increments < FULL_DAY_INCREMENTS
    # alpha-bar and TOD come from full days in the estimation window only (an early
    # close has no late bars).
    full_days = r[~early_close & in_window(dates, est_start, est_end)]
    alpha_bar = bipower_alpha_bar(full_days)
    tod = time_of_day_factor(full_days, alpha_bar)
    alpha, cv = jump_thresholds(r, tod, alpha_bar)
    r0 = np.nan_to_num(r)
    sq = r0**2
    daily = pl.DataFrame(
        {
            "date": dates,
            "rv": sq.sum(axis=1),
            "cv": cv,
            "rjv": np.where(r0 > alpha, sq, 0).sum(axis=1),
            "ljv": np.where(r0 < -alpha, sq, 0).sum(axis=1),
            "n_increments": n_increments,
            "early_close": early_close,
        }
    )
    day_idx, bar_idx = inc["day_index"].to_numpy(), inc["bar"].to_numpy() - 1
    inc_alpha = alpha[day_idx, bar_idx]
    increments = inc.with_columns(
        pl.Series("alpha", inc_alpha),
        pl.Series(
            "jump",
            np.where(inc["r"].to_numpy() > inc_alpha, 1, 0)
            - np.where(inc["r"].to_numpy() < -inc_alpha, 1, 0),
            dtype=pl.Int8,
        ),
        pl.Series("early_close", early_close[day_idx]),
    ).drop("day_index")
    counts = increments.group_by("date").agg(
        (pl.col("jump") == 1).sum().alias("n_jump_pos"),
        (pl.col("jump") == -1).sum().alias("n_jump_neg"),
        (pl.col("n_trades") == 0).sum().alias("n_filled_bars"),
    )
    daily = daily.join(overnight_returns(bars, dividends), on="date", how="left").join(
        counts, on="date", how="left"
    )
    return PPanel(daily=daily, tod=tod_table(tod), increments=increments)


def in_window(dates: np.ndarray, start: date | None, end: date | None) -> np.ndarray:
    """
    Which dates fall inside [start, end] (an open end when None).

    Inputs:
        dates (np.ndarray): datetime64 dates
        start (date | None): first date, or None for no lower bound
        end (date | None): last date, or None for no upper bound

    Returns (np.ndarray): boolean mask, one entry per date.
    """
    day = dates.astype("datetime64[D]")
    keep = np.ones(len(day), dtype=bool)
    if start is not None:
        keep &= day >= np.datetime64(start, "D")
    if end is not None:
        keep &= day <= np.datetime64(end, "D")
    return keep


def tod_table(tod: np.ndarray) -> pl.DataFrame:
    """
    The time-of-day factor with each increment's end time in ET and in CST.

    Inputs:
        tod (np.ndarray): TOD_i, length 80

    Returns (pl.DataFrame): bar (1..80), time_et, time_cst ("HH:MM"), tod.
    """
    minutes_et = 9 * 60 + 35 + 5 * np.arange(1, FULL_DAY_INCREMENTS + 1)
    as_clock = [f"{m // 60:02d}:{m % 60:02d}" for m in minutes_et]
    as_clock_cst = [f"{(m - 60) // 60:02d}:{(m - 60) % 60:02d}" for m in minutes_et]
    return pl.DataFrame(
        {
            "bar": np.arange(1, FULL_DAY_INCREMENTS + 1),
            "time_et": as_clock,
            "time_cst": as_clock_cst,
            "tod": tod,
        }
    )


######################################################################
## Pipeline entry point: read the clean bars and CRSP, write the panel
######################################################################


def p_panel_paths(data_dir: Path = DATA_DIR) -> dict[str, Path]:
    """
    Where the three P-panel tables are written.

    Inputs:
        data_dir (Path): data directory

    Returns (dict[str, Path]): paths of the increments, daily and tod tables.
    """
    folder = Path(data_dir) / "p_panel"
    return {
        "increments": folder / "increments.parquet",
        "daily": folder / "daily_realized.parquet",
        "tod": folder / "tod_factor.parquet",
    }


def load_p_panel(data_dir: Path = DATA_DIR) -> PPanel:
    """
    Load the cached P panel.

    Inputs:
        data_dir (Path): data directory

    Returns (PPanel): increments, daily and tod tables.
    """
    paths = p_panel_paths(data_dir)
    return PPanel(**{name: pl.read_parquet(path) for name, path in paths.items()})


if __name__ == "__main__":
    from clean_taq import CLEAN_PATH
    from pull_crsp_spy import dividends_from_crsp, load_crsp_spy

    bars = pl.read_parquet(CLEAN_PATH).with_columns(
        pl.col("date").cast(pl.Date), pl.col("timestamp").cast(pl.Datetime("us"))
    )
    panel = build_p_panel(
        bars,
        dividends_from_crsp(load_crsp_spy()),
        est_start=P_ESTIMATION_START_DATE.date(),
        est_end=P_ESTIMATION_END_DATE.date(),
    )
    for name, path in p_panel_paths().items():
        path.parent.mkdir(parents=True, exist_ok=True)
        getattr(panel, name).write_parquet(path)
        print(f"{name}: {getattr(panel, name).height:,} rows -> {path}")
