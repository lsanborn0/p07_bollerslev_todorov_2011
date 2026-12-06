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
P_ESTIMATION_END_DATE (settings.py). Deviations from the paper are listed in the
README's "Deviations from the paper" section.

The update (``python realized_measures.py update``) builds a second panel from the
bars after END_DATE through UPDATE_END_DATE, with the time-of-day factor and
alpha-bar re-estimated on that window, into ``_data/p_panel_update/``. The
replication panel is never touched; ``join_panels`` stacks the two for windows
that span both. ``python realized_measures.py live`` builds the same panel through
LIVE_SPY_END_DATE instead, into ``_data/p_panel_live/``, for the live monitor's
E-mini vs SPY check only (that check needs SPY after UPDATE_END_DATE).

Output (``_data/p_panel/``, and ``_data/p_panel_update/`` for the update):
- ``increments.parquet``: every 5-minute increment with its threshold alpha_{t,i}
  and jump sign (+1, -1, 0), so the 0.6% tail cutoff or the window can be varied
  downstream without recomputing;
- ``daily_realized.parquet``: RV, CV, RJV, LJV, overnight return, counts;
- ``tod_factor.parquet``: TOD_i by bar (Figure 6).
"""

from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd

from settings import config

DATA_DIR = Path(config("DATA_DIR"))
P_ESTIMATION_START_DATE = config("P_ESTIMATION_START_DATE")
P_ESTIMATION_END_DATE = config("P_ESTIMATION_END_DATE")
END_DATE = config("END_DATE")
UPDATE_END_DATE = config("UPDATE_END_DATE")
LIVE_SPY_END_DATE = config("LIVE_SPY_END_DATE")

FULL_DAY_INCREMENTS = 80  # 81 prices per day
N_PRICES = FULL_DAY_INCREMENTS + 1
DELTA_N = 1 / N_PRICES  # the paper's Delta_n = 1/n, n = 81 prices
VARPI = 0.49  # the paper's varpi in the truncation level alpha * Delta_n^varpi


@dataclass
class PPanel:
    """
    The P panel: every intraday increment, daily realized measures, and the time-of-day factor.
    """

    increments: pd.DataFrame
    daily: pd.DataFrame
    tod: pd.DataFrame


def increments_long(bars: pd.DataFrame) -> pd.DataFrame:
    """
    Intraday log increments, one row per 5-minute increment.

    Inputs:
        bars (pd.DataFrame): clean 5-minute bars with date, timestamp, close, n_trades

    Returns (pd.DataFrame): date, timestamp (end of the increment), bar (1..80),
    day_index (0-based position of the date), r, n_trades (of the ending bar).
    """
    bars = bars.sort_values("timestamp", ignore_index=True)
    out = bars.assign(
        r=np.log(bars["close"]).groupby(bars["date"]).diff(),
        bar=bars.groupby("date").cumcount(),
        day_index=bars["date"].rank(method="dense").astype(int) - 1,
    )
    out = out[out["bar"] > 0]
    return out[["date", "timestamp", "bar", "day_index", "r", "n_trades"]].reset_index(
        drop=True
    )


def increments_matrix(inc: pd.DataFrame) -> tuple[np.ndarray, np.ndarray]:
    """
    Arrange intraday log increments as a days x 80 matrix.

    Inputs:
        inc (pd.DataFrame): the output of increments_long

    Returns (tuple[np.ndarray, np.ndarray]): the trading dates and the days x 80 matrix of
    log increments, NaN after the last bar of a short (early-close) day.
    """
    dates = inc["date"].unique()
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
    same units" and gives TOD a mean of 1 (see "Deviations from the paper" in
    the README).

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
    r: np.ndarray, tod: np.ndarray, alpha_bar: float, prior_cv: float | None = None
) -> tuple[np.ndarray, np.ndarray]:
    """
    Time-varying jump thresholds alpha_{t,i} and continuous variation CV_t (Appendix B).

    alpha_{t,i} = 3 * sqrt(CV_{t-1} * TOD_i) * Delta_n^0.49, where CV_{t-1} is the
    previous day's continuous variation, itself truncated at alpha_{t-1,i}; the
    recursion runs day by day. The first day uses alpha_bar in place of
    3 * sqrt(CV_{t-1}), and so does any day after one whose CV is zero (a day
    with no price variation, e.g. trades in a single bar), which would otherwise
    set every later threshold to 0 (our safeguard; it never binds in 2003-2008,
    where the smallest daily CV is about 4e-6). An early-close day covers only part of the day's variance,
    so its CV is scaled up by sum(TOD) / sum(TOD over the bars it has) before it
    sets the next day's threshold (our choice; the paper does not discuss short
    days). The CV returned for the day itself is not scaled.

    Inputs:
        r (np.ndarray): days x 80 intraday log increments, NaN where a day has no bar
        tod (np.ndarray): the time-of-day factor, length 80
        alpha_bar (float): the truncation constant from bipower_alpha_bar
        prior_cv (float): the continuous variation, already scaled up if that day was an
            early close, of the day before the first row, to continue an earlier run
            (the live monitor's nightly update); None starts from ``alpha_bar``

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
            previous = prior_cv
        else:
            previous = cv[t - 1] / full_day_share[t - 1]
        if previous is None or not previous > 0:
            level = alpha_bar
        else:
            level = 3 * np.sqrt(previous)
        alpha[t] = level * scale
        cv[t] = np.where(sq[t] <= alpha[t] ** 2, sq[t], 0.0).sum()
    return alpha, cv


def overnight_returns(bars: pd.DataFrame, dividends: pd.DataFrame) -> pd.DataFrame:
    """
    Overnight log returns, from the previous trading day's last price to today's first.

    This is the paper's (p_{t+pi_t} - p_t): the variation between the last price of
    one day (16:15 ET, or 13:15 after an early close) and the first price of the
    next (09:35 ET). It is NaN on the first day of the sample. SPY's price drops
    by its dividend on the ex-date, which index futures do not, so the dividend is
    added back to the first price on that day (our adjustment). Every trading day
    must have bars, or r_on would span the missing day and drop its dividend;
    test_taq.py checks that every NYSE session is present.

    Inputs:
        bars (pd.DataFrame): clean bars (date, timestamp, close)
        dividends (pd.DataFrame): ex-dates and cash dividends per share (date, dividend)

    Returns (pd.DataFrame): date, r_on, r_on_sq.
    """
    by_day = bars.sort_values("timestamp").groupby("date")["close"]
    first, last = by_day.first(), by_day.last()
    dividend = (
        dividends.groupby("date")["dividend"].sum().reindex(first.index, fill_value=0.0)
    )
    r_on = np.log(first + dividend) - np.log(last.shift(1))
    return pd.DataFrame(
        {"date": first.index, "r_on": r_on.to_numpy(), "r_on_sq": r_on.to_numpy() ** 2}
    )


def build_p_panel(
    bars: pd.DataFrame,
    dividends: pd.DataFrame,
    est_start: pd.Timestamp | None = None,
    est_end: pd.Timestamp | None = None,
    keep_from: pd.Timestamp | None = None,
) -> PPanel:
    """
    Compute the P panel from clean SPY 5-minute bars.

    alpha-bar and TOD are estimated on the full (81-price) days between est_start
    and est_end; every day in ``bars`` then gets its realized measures.

    Inputs:
        bars (pd.DataFrame): clean bars (date, timestamp, close, n_trades), as clean_taq writes them
        dividends (pd.DataFrame): SPY ex-dates and cash dividends (date, dividend)
        est_start (pd.Timestamp | None): first day of the estimation window (default: first day of bars)
        est_end (pd.Timestamp | None): last day of the estimation window (default: last day of bars)
        keep_from (pd.Timestamp | None): first day returned; earlier days only set the next
            day's overnight return and jump threshold (default: return every day)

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
    daily = pd.DataFrame(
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
    r_inc = inc["r"].to_numpy()
    jump = (r_inc > inc_alpha).astype(np.int8) - (r_inc < -inc_alpha).astype(np.int8)
    increments = inc.drop(columns="day_index").assign(
        alpha=inc_alpha, jump=jump, early_close=early_close[day_idx]
    )
    jumps = (
        pd.DataFrame(
            {
                "date": increments["date"],
                "n_jump_pos": increments["jump"] == 1,
                "n_jump_neg": increments["jump"] == -1,
            }
        )
        .groupby("date", as_index=False)
        .sum()
    )
    # Trades over all bars, including the 09:30-09:35 bar that sets the first price.
    trading = (
        bars.assign(n_filled_bars=bars["n_trades"] == 0)
        .groupby("date", as_index=False)[["n_trades", "n_filled_bars"]]
        .sum()
    )
    counts = jumps.merge(trading, on="date", how="left")
    daily = daily.merge(
        overnight_returns(bars, dividends), on="date", how="left"
    ).merge(counts, on="date", how="left")
    if keep_from is not None:
        daily = daily[daily["date"] >= keep_from].reset_index(drop=True)
        increments = increments[increments["date"] >= keep_from].reset_index(drop=True)
    return PPanel(daily=daily, tod=tod_table(tod), increments=increments)


def in_window(
    dates: np.ndarray, start: pd.Timestamp | None, end: pd.Timestamp | None
) -> np.ndarray:
    """
    Which dates fall inside [start, end] (an open end when None).

    Inputs:
        dates (np.ndarray): datetime64 dates
        start (pd.Timestamp | None): first date, or None for no lower bound
        end (pd.Timestamp | None): last date, or None for no upper bound

    Returns (np.ndarray): boolean mask, one entry per date.
    """
    day = pd.DatetimeIndex(dates).normalize()
    keep = np.ones(len(day), dtype=bool)
    if start is not None:
        keep &= day >= pd.Timestamp(start).normalize()
    if end is not None:
        keep &= day <= pd.Timestamp(end).normalize()
    return keep


def tod_table(tod: np.ndarray) -> pd.DataFrame:
    """
    The time-of-day factor with each increment's end time in ET and in CST.

    Inputs:
        tod (np.ndarray): TOD_i, length 80

    Returns (pd.DataFrame): bar (1..80), time_et, time_cst ("HH:MM"), tod.
    """
    minutes_et = 9 * 60 + 35 + 5 * np.arange(1, FULL_DAY_INCREMENTS + 1)
    as_clock = [f"{m // 60:02d}:{m % 60:02d}" for m in minutes_et]
    as_clock_cst = [f"{(m - 60) // 60:02d}:{(m - 60) % 60:02d}" for m in minutes_et]
    return pd.DataFrame(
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


def p_panel_paths(
    data_dir: Path = DATA_DIR, update: bool = False, live: bool = False
) -> dict[str, Path]:
    """
    Where the three P-panel tables are written.

    Inputs:
        data_dir (Path): data directory
        update (bool): the update panel (after END_DATE) instead of the replication's
        live (bool): the live monitor's SPY panel (the update's, through
            LIVE_SPY_END_DATE); takes precedence over ``update``

    Returns (dict[str, Path]): paths of the increments, daily and tod tables.
    """
    name = "p_panel_live" if live else "p_panel_update" if update else "p_panel"
    folder = Path(data_dir) / name
    return {
        "increments": folder / "increments.parquet",
        "daily": folder / "daily_realized.parquet",
        "tod": folder / "tod_factor.parquet",
    }


def load_p_panel(data_dir: Path = DATA_DIR, update: bool = False) -> PPanel:
    """
    Load the cached P panel.

    Inputs:
        data_dir (Path): data directory
        update (bool): the update panel (after END_DATE) instead of the replication's

    Returns (PPanel): increments, daily and tod tables.
    """
    paths = p_panel_paths(data_dir, update)
    return PPanel(**{name: pd.read_parquet(path) for name, path in paths.items()})


def join_panels(*panels: PPanel) -> PPanel:
    """
    Stack P panels that cover different days (the replication and the update), so
    a window can run across both. Each keeps its own thresholds alpha_{t,i}; the
    time-of-day table is the earliest panel's.

    Inputs:
        panels (PPanel): panels with no day in common, in any order

    Returns (PPanel): daily and increments in date order.
    """
    panels = sorted(panels, key=lambda p: p.daily["date"].min())
    days = pd.concat([p.daily["date"] for p in panels])
    if days.duplicated().any():
        raise ValueError("the panels share days; join only panels of distinct windows")
    return PPanel(
        daily=pd.concat([p.daily for p in panels], ignore_index=True),
        increments=pd.concat([p.increments for p in panels], ignore_index=True),
        tod=panels[0].tod,
    )


def load_full_p_panel(data_dir: Path = DATA_DIR) -> PPanel:
    """
    The replication and update panels joined: SPY_START_DATE through UPDATE_END_DATE.

    Inputs:
        data_dir (Path): data directory

    Returns (PPanel): daily and increments for every day of both panels.
    """
    return join_panels(load_p_panel(data_dir), load_p_panel(data_dir, update=True))


if __name__ == "__main__":
    import sys

    from clean_taq import CLEAN_PATH, LIVE_CLEAN_PATH, UPDATE_CLEAN_PATH
    from pull_crsp_spy import dividends_from_crsp, load_crsp_spy

    live = "live" in sys.argv[1:]
    update = live or "update" in sys.argv[1:]
    if update:  # after END_DATE; TOD and alpha-bar re-estimated on the update window
        # The replication's last day is read too, only for the first update day's
        # overnight return and jump threshold (CV_{t-1}); it is not in the output.
        first = pd.Timestamp(END_DATE) + pd.Timedelta(days=1)
        replication = pd.read_parquet(CLEAN_PATH)
        last_day = replication[replication["date"] == replication["date"].max()]
        after = [pd.read_parquet(UPDATE_CLEAN_PATH)]
        if live:  # the same panel, through LIVE_SPY_END_DATE
            after.append(pd.read_parquet(LIVE_CLEAN_PATH))
        bars = pd.concat([last_day, *after], ignore_index=True)
        end = LIVE_SPY_END_DATE if live else UPDATE_END_DATE
        window, keep_from = (first, end), first
    else:
        bars = pd.read_parquet(CLEAN_PATH)
        window, keep_from = (P_ESTIMATION_START_DATE, P_ESTIMATION_END_DATE), None
    panel = build_p_panel(
        bars,
        dividends_from_crsp(load_crsp_spy()),
        est_start=window[0],
        est_end=window[1],
        keep_from=keep_from,
    )
    for name, path in p_panel_paths(update=update, live=live).items():
        path.parent.mkdir(parents=True, exist_ok=True)
        getattr(panel, name).to_parquet(path, index=False)
        print(f"{name}: {len(getattr(panel, name)):,} rows -> {path}")
