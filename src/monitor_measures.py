"""The live Investor Fears Index: daily measures from E-mini options and futures.

The paper's Investor Fears Index (Bollerslev and Todorov 2011, Section 6.2) is the
difference between the left- and right-tail variance risk premia,

    FI_t = VRP^-_t(k) - VRP^+_t(k),

each a jump-tail premium of the variance of the log price (eqs. 4 and 13): what the
physical measure P expects for jumps beyond k (log moves above ln 1.1 or below
ln 0.9) less what the risk-neutral measure Q expects. So

    FI = VRP^- - VRP^+ = (P left - Q left) - (P right - Q right)   (eq. 32),

as in ``jump_risk_premia.py``. The ``vrp_q_*`` and ``vrp_p_*`` columns of the history
are the Q and P parts of each premium.

How each part is computed, with the replication's code and fixed parameters
(``monitor_parameters.py``):

- Q parts: the day's option-implied tail measures RT^Q and LT^Q, from E-mini
  options (``clean_databento.py`` and ``risk_neutral_measures.daily_measures``),
  times a ratio of integrals over the Table 7 generalized Pareto tail.
- P parts: the intensity ``a + b E[avg CV]`` per tail, where E[avg CV] is the
  expected continuous variation over the days to expiry, from the VAR(22) of
  Appendix C applied to the E-mini realized measures (``var_forecasts.py``).
- Realized measures (``p_daily_measures``): the replication's jump thresholds
  and continuous variation, with the fixed time-of-day factor and truncation
  constant, on the 5-minute E-mini futures returns of ``clean_databento_futures.py``.

Changes from the replication, besides the data (E-mini options for SPX options,
E-mini futures for SPY): the parameters are fixed (nothing is re-estimated), and the
closing option quotes are at 3:00 p.m. Central instead of 4:15 p.m. Eastern.

Days the data cannot support are left out, with the reason recorded in
``_output/monitor_excluded_days.csv``: a day with fewer than ``MIN_QUOTES_PER_SIDE``
valid out-of-the-money puts or calls (mostly a thinly quoted end-of-month contract),
where the tail integrals would rest on a handful of strikes. The forward is the
traded price of the underlying future at the close.

Output ``_output/monitor_history.csv``: one row per session from LIVE_START_DATE
through LIVE_BACKFILL_END_DATE (the nightly update extends it) with the Q measures, the expected CV, the P and Q parts of both tails, the index
``fi`` and its 22-day moving average ``fi_ma22`` (as in the paper's plots, footnote
32), and the day's P measures (cv, rjv, ljv, r_on_sq) the VAR needs.
The file is published, so it carries derived values only: the futures price (``forward``)
is not in it. ``_output/monitor_p_daily.csv`` keeps those P measures for every session (the 45-day
warm-up included) with ``cv_next``, so the nightly update (``update_monitor.py``)
can continue the recursions without the old prices.
"""

from pathlib import Path

import numpy as np
import pandas as pd

from jump_risk_premia import MA_DAYS, jump_risk_premia
from monitor_parameters import load_monitor_parameters
from realized_measures import (
    FULL_DAY_INCREMENTS,
    increments_long,
    increments_matrix,
    jump_thresholds,
)
from settings import config
from var_forecasts import expected_cv

OUTPUT_DIR = Path(config("OUTPUT_DIR"))
HISTORY_PATH = OUTPUT_DIR / "monitor_history.csv"
EXCLUDED_PATH = OUTPUT_DIR / "monitor_excluded_days.csv"
P_DAILY_PATH = OUTPUT_DIR / "monitor_p_daily.csv"
P_DAILY_COLUMNS = ["date", "cv", "rjv", "ljv", "r_on_sq", "cv_next"]
MIN_QUOTES_PER_SIDE = 10  # valid out-of-the-money puts, and calls, on a usable day
START_DATE = pd.Timestamp(config("LIVE_START_DATE"))
BACKFILL_END_DATE = pd.Timestamp(config("LIVE_BACKFILL_END_DATE"))

HISTORY_COLUMNS = [
    "date", "exdate", "bus_days_to_settlement", "RT", "LT", "QV",
    "expected_cv_avg", "vrp_q_left", "vrp_p_left", "vrp_q_right", "vrp_p_right",
    "fi", "fi_ma22", "cv", "rjv", "ljv", "r_on_sq",
]  # fmt: skip


def p_daily_measures(bars, overnight, tod, alpha_bar, prior_cv=None):
    """Realized measures per day from front-contract 5-minute bars with fixed thresholds.

    The replication's ``build_p_panel`` with ``tod`` and ``alpha_bar`` given instead
    of estimated: jump thresholds from the previous day's continuous variation,
    continuous variation CV, right and left jump variation RJV and LJV.

    Inputs:
        bars (pd.DataFrame): date, timestamp, close (``clean_databento_futures``)
        overnight (pd.DataFrame): date, r_on, r_on_sq
        tod (np.ndarray): the 80 time-of-day factors
        alpha_bar (float): the truncation constant
        prior_cv (float): ``cv_next`` of the session before the first one in ``bars``,
            to continue an earlier run; None starts from ``alpha_bar``

    Returns (pd.DataFrame): date, rv, cv, rjv, ljv, n_increments, early_close, r_on,
    r_on_sq, and ``cv_next``: the day's CV scaled up for an early close, which sets
    the next day's jump threshold (``realized_measures.jump_thresholds``).
    """
    inc = increments_long(bars.assign(n_trades=1))
    dates, r = increments_matrix(inc)
    n_increments = (~np.isnan(r)).sum(axis=1)
    alpha, cv = jump_thresholds(r, tod, alpha_bar, prior_cv)
    full_day_share = ((~np.isnan(r)) * tod).sum(axis=1) / tod.sum()
    r0 = np.nan_to_num(r)
    sq = r0**2
    daily = pd.DataFrame(
        {
            "date": pd.to_datetime(dates).astype("datetime64[ns]"),
            "rv": sq.sum(axis=1),
            "cv": cv,
            "cv_next": cv / full_day_share,
            "rjv": np.where(r0 > alpha, sq, 0).sum(axis=1),
            "ljv": np.where(r0 < -alpha, sq, 0).sum(axis=1),
            "n_increments": n_increments,
            "early_close": n_increments < FULL_DAY_INCREMENTS,
        }
    )
    overnight = overnight[["date", "r_on", "r_on_sq"]].assign(
        date=lambda d: pd.to_datetime(d["date"]).astype("datetime64[ns]")
    )
    return daily.merge(overnight, on="date", how="left")


def screen_days(q):
    """Split the Q measures into usable days and excluded days with the reason.

    A day is excluded if it has fewer than ``MIN_QUOTES_PER_SIDE`` valid
    out-of-the-money puts or calls: the tail integrals would then rest on a handful
    of strikes.

    Inputs:
        q (pd.DataFrame): ``daily_measures`` (date, n_puts, n_calls, ...)

    Returns (tuple): the usable rows of ``q``, and a table of the excluded days
    (date, reason, n_puts, n_calls).
    """
    few = (q["n_puts"] < MIN_QUOTES_PER_SIDE) | (q["n_calls"] < MIN_QUOTES_PER_SIDE)
    excluded = q.loc[few, ["date", "n_puts", "n_calls"]].assign(
        reason=f"fewer than {MIN_QUOTES_PER_SIDE} puts or calls"
    )
    return q[~few].reset_index(drop=True), excluded[
        ["date", "reason", "n_puts", "n_calls"]
    ].reset_index(drop=True)


def sessions_without_futures(bar_dates, start, end):
    """NYSE sessions from ``start`` to ``end`` with no futures bars.

    A session the P side lacks drops out of the history, shifts the next day's
    overnight return across two nights and shifts the VAR's lags, so the monitor
    refuses to build (backfill) or stops before it (nightly) until it is pulled.
    """
    import pandas_market_calendars as mcal

    sessions = mcal.get_calendar("NYSE").valid_days(start, end).tz_localize(None)
    return list(sessions[~sessions.isin(pd.to_datetime(bar_dates))])


def missing_sessions(q_dates, start, end):
    """NYSE sessions from ``start`` to ``end`` with no option quotes, as excluded days.

    A session that returned nothing (an outage; the pull does not cache it) would
    otherwise vanish from the history without a trace.

    Returns (pd.DataFrame): date, reason, n_puts, n_calls (0 and 0).
    """
    import pandas_market_calendars as mcal

    sessions = mcal.get_calendar("NYSE").valid_days(start, end).tz_localize(None)
    absent = sessions[~sessions.isin(pd.to_datetime(q_dates))]
    return pd.DataFrame(
        {"date": absent, "reason": "no option quotes", "n_puts": 0, "n_calls": 0}
    )


def investor_fears_index(premia):
    """FI and its 22-day average from ``jump_risk_premia``'s parts.

    FI = VRP^- - VRP^+ (eq. 32), the left-tail variance risk premium less the
    right-tail one, each measured as physical minus risk-neutral (eqs. 4 and 13):
    FI = (P left - Q left) - (P right - Q right).
    """
    premia = premia.sort_values("date").copy()
    premia["fi"] = (premia["vrp_p_left"] - premia["vrp_q_left"]) - (
        premia["vrp_p_right"] - premia["vrp_q_right"]
    )
    premia["fi_ma22"] = premia["fi"].rolling(MA_DAYS, min_periods=MA_DAYS).mean()
    return premia


def compute_history(q_measures, p_daily, params, start=START_DATE):
    """The monitor's daily history from the Q measures and the realized P measures.

    Inputs:
        q_measures (pd.DataFrame): ``daily_measures`` of the cleaned E-mini options
            (date, exdate, bus_days_to_settlement, forward, RT, LT, QV)
        p_daily (pd.DataFrame): ``p_daily_measures`` (includes warm-up days before ``start``)
        params (dict): ``load_monitor_parameters()``
        start (pd.Timestamp): first date of the history

    Returns (pd.DataFrame): ``HISTORY_COLUMNS``, for the option days from ``start``
    that have a full 22-day lag history of the realized measures.
    """
    q = q_measures.assign(
        date=pd.to_datetime(q_measures["date"]).astype("datetime64[ns]")
    )
    forecast = expected_cv(p_daily, q, params["var"])
    premia = jump_risk_premia(q, forecast, params["p_params"], params["q_params"])
    premia = investor_fears_index(premia.dropna(subset=["expected_cv_avg"]))
    out = q.merge(
        premia[
            [
                "date",
                "expected_cv_avg",
                "vrp_q_left",
                "vrp_p_left",
                "vrp_q_right",
                "vrp_p_right",
                "fi",
                "fi_ma22",
            ]
        ],
        on="date",
    ).merge(p_daily[["date", "cv", "rjv", "ljv", "r_on_sq"]], on="date", how="left")
    out = out[out["date"] >= pd.Timestamp(start)]
    return out[HISTORY_COLUMNS].sort_values("date").reset_index(drop=True)


def load_monitor_history(path=HISTORY_PATH):
    return pd.read_csv(path, parse_dates=["date", "exdate"])


if __name__ == "__main__":
    from clean_databento import load_clean_es_options
    from clean_databento_futures import load_es_futures_bars, load_es_futures_overnight
    from risk_neutral_measures import daily_measures

    params = load_monitor_parameters()
    p_daily = p_daily_measures(
        load_es_futures_bars(),
        load_es_futures_overnight(),
        params["tod"],
        params["alpha_bar"],
    )
    clean = load_clean_es_options()
    clean = clean[clean["date"] <= BACKFILL_END_DATE]  # a fixed build: see settings.py
    p_daily = p_daily[p_daily["date"] <= BACKFILL_END_DATE]
    gaps = sessions_without_futures(p_daily["date"], START_DATE, BACKFILL_END_DATE)
    if gaps:
        raise SystemExit(
            f"No futures prices for {len(gaps)} NYSE session(s), first "
            f"{gaps[0]:%Y-%m-%d}: rerun `python src/pull_databento_futures.py`"
        )
    measures = daily_measures(clean)
    q, excluded = screen_days(measures)
    excluded = pd.concat(
        [excluded, missing_sessions(measures["date"], START_DATE, BACKFILL_END_DATE)],
        ignore_index=True,
    ).sort_values("date")
    history = compute_history(q, p_daily, params)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    history.to_csv(HISTORY_PATH, index=False)
    excluded.to_csv(EXCLUDED_PATH, index=False)
    p_daily[P_DAILY_COLUMNS].to_csv(P_DAILY_PATH, index=False)
    print(
        f"Investor Fears Index on {len(history):,} sessions "
        f"({history['date'].min():%Y-%m-%d} to {history['date'].max():%Y-%m-%d}) "
        f"to {HISTORY_PATH}\n"
        f"fi: mean {history['fi'].mean():.4f}, min {history['fi'].min():.4f}, "
        f"max {history['fi'].max():.4f}\n"
        f"{len(excluded)} days excluded ({EXCLUDED_PATH.name}): "
        f"{excluded['reason'].value_counts().to_dict()}"
    )
