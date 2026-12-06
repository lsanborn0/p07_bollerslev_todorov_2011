"""The live monitor's nightly update: add the sessions since the last one to the history.

``doit fill_history`` builds the history once from every session since
LIVE_START_DATE. This script continues it, so a scheduled job (``.github/workflows/
update_monitor.yml``) needs only a few days of data, not the whole history:

1. Read the saved state from ``--state-dir`` (default ``_output``): the history, the
   excluded days, and ``monitor_p_daily.csv`` (the P measures of every session, and
   the ``cv_next`` that sets the next day's jump threshold).
2. Pull the sessions after the last saved one: E-mini option closing quotes, E-mini
   futures prices (from a week earlier, for the overnight return and the roll),
   and Treasury rates. Everything is cached per session, so a rerun repeats nothing.
3. Compute the new days exactly as the backfill does (``monitor_measures.py``), the
   realized measures continuing the threshold recursion from the saved ``cv_next``,
   and the VAR forecast reading its 22 lags from the saved P measures.
4. Write the three files back, ``fi_ma22`` recomputed over the whole history.

Nothing is rewritten for a session already in the state, and nothing is written when
there is nothing new, so the job can run every night, holidays and weekends included.
A session saved as "no option quotes" (an outage) is pulled again each night until its
quotes arrive; a session screened out with quotes in hand is final.
Run ``doit fill_history`` first: without a saved state there is nothing to continue.

The parameters stay fixed (``data_manual/monitor_parameters.json``), and only derived
values are saved: no Databento quotes or prices leave the machine that pulled them.
"""

import argparse
from pathlib import Path

import pandas as pd

from jump_risk_premia import MA_DAYS
from monitor_measures import (
    EXCLUDED_PATH,
    HISTORY_COLUMNS,
    HISTORY_PATH,
    OUTPUT_DIR,
    P_DAILY_COLUMNS,
    P_DAILY_PATH,
    START_DATE,
    compute_history,
    p_daily_measures,
    screen_days,
    sessions_without_futures,
)
from monitor_parameters import load_monitor_parameters

FUTURES_LOOKBACK_DAYS = (
    7  # before the last saved session: its prices start the overnight return
)
STATE_FILES = {
    "history": HISTORY_PATH.name,
    "excluded": EXCLUDED_PATH.name,
    "p_daily": P_DAILY_PATH.name,
}


def load_state(state_dir=OUTPUT_DIR):
    """The saved history, excluded days and P measures, from ``state_dir``."""
    state_dir = Path(state_dir)
    missing = [n for n in STATE_FILES.values() if not (state_dir / n).exists()]
    if missing:
        raise FileNotFoundError(
            f"{missing} not in {state_dir}: run `doit fill_history` first, or point "
            "--state-dir at the monitor_history branch"
        )
    return {
        "history": pd.read_csv(
            state_dir / STATE_FILES["history"], parse_dates=["date", "exdate"]
        )[HISTORY_COLUMNS],  # only the published columns; anything else is dropped
        "excluded": pd.read_csv(
            state_dir / STATE_FILES["excluded"], parse_dates=["date"]
        ),
        "p_daily": pd.read_csv(
            state_dir / STATE_FILES["p_daily"], parse_dates=["date"]
        ),
    }


def save_state(state, state_dir=OUTPUT_DIR):
    state_dir = Path(state_dir)
    state_dir.mkdir(parents=True, exist_ok=True)
    for key, name in STATE_FILES.items():
        state[key].to_csv(state_dir / name, index=False)


NO_QUOTES = "no option quotes"


def retry_dates(state):
    """Saved sessions that were excluded only because no option quotes were there.

    Only sessions with saved P measures qualify: without them the day could not be
    computed even when the quotes arrive.
    """
    ex = state["excluded"]
    dates = pd.to_datetime(ex.loc[ex["reason"] == NO_QUOTES, "date"])
    return sorted(set(dates) & set(pd.to_datetime(state["p_daily"]["date"])))


def append_sessions(state, q_measures, p_new, params):
    """The state with the new sessions added.

    Inputs:
        state (dict): ``load_state``
        q_measures (pd.DataFrame): ``daily_measures`` of the new option sessions; days
            already in the state are ignored
        p_new (pd.DataFrame): ``p_daily_measures`` of the sessions after the last saved
            P day, seeded with its ``cv_next``
        params (dict): ``load_monitor_parameters()``

    Returns (pd.DataFrame, dict): the number of new history rows and excluded days,
    and the new state. The history's ``fi_ma22`` is recomputed over all rows.
    """
    p_daily = pd.concat(
        [state["p_daily"], p_new[P_DAILY_COLUMNS]], ignore_index=True
    ).drop_duplicates("date", keep="first")
    # sessions listed only for want of option quotes are tried again: the quotes may
    # have arrived since (a screened-out day, with quotes, is final)
    retry = retry_dates(state)
    kept = state["excluded"][~state["excluded"]["date"].isin(retry)]
    done = pd.concat([state["history"]["date"], kept["date"]])
    q = q_measures[~q_measures["date"].isin(done)]
    if q.empty:
        usable, excluded = (
            q,
            pd.DataFrame(columns=["date", "reason", "n_puts", "n_calls"]),
        )
    else:
        usable, excluded = screen_days(q)
    # a session with futures prices but no option quotes (an outage) is listed, not lost
    candidates = pd.concat([pd.Series(retry, dtype="datetime64[ns]"), p_new["date"]])
    absent = candidates[
        ~candidates.isin(pd.concat([done, q["date"]]))
    ].drop_duplicates()
    excluded = pd.concat(
        [
            excluded,
            pd.DataFrame(
                {
                    "date": absent,
                    "reason": NO_QUOTES,
                    "n_puts": 0,
                    "n_calls": 0,
                }
            ),
        ],
        ignore_index=True,
    )
    if len(usable):
        new = compute_history(usable, p_daily, params, start=START_DATE)
        history = pd.concat([state["history"], new], ignore_index=True)
    else:
        history = state["history"]
    history = history.sort_values("date").reset_index(drop=True)
    history["fi_ma22"] = history["fi"].rolling(MA_DAYS, min_periods=MA_DAYS).mean()
    excluded = pd.concat([kept, excluded], ignore_index=True)
    counts = {
        "history": len(history) - len(state["history"]),
        "excluded": len(excluded) - len(state["excluded"]),
    }
    return counts, {
        "history": history,
        "excluded": excluded.sort_values("date").reset_index(drop=True),
        "p_daily": p_daily.sort_values("date").reset_index(drop=True),
    }


def update(state_dir=OUTPUT_DIR):
    """Pull the new sessions, compute them, and save the state; returns the counts."""
    from clean_databento import clean_es_options
    from clean_databento_futures import clean_es_futures
    from pull_databento import (
        DATABENTO_API_KEY,
        load_cached_sessions,
        pull_es_options,
    )
    from pull_databento_futures import load_cached_futures, pull_es_futures
    from pull_fred import pull_treasury_rates
    from risk_neutral_measures import daily_measures

    if not DATABENTO_API_KEY:
        raise SystemExit("DATABENTO_API_KEY is not set (see .env.example)")
    state = load_state(state_dir)
    last = state["p_daily"]["date"].max()
    today = pd.Timestamp.today().normalize()
    retry = retry_dates(state)
    first = min([last + pd.Timedelta(days=1), *retry])  # earliest day to (re)try
    start = first.strftime("%Y-%m-%d")
    end = today.strftime("%Y-%m-%d")
    print(f"Saved state ends {last:%Y-%m-%d}; pulling sessions from {start}")
    if retry:
        print(f"  {len(retry)} saved session(s) without option quotes are tried again")

    rates = pull_treasury_rates(
        min(today - pd.DateOffset(days=30), first - pd.DateOffset(days=10)), today
    )
    futures_start = (
        min(last, first) - pd.Timedelta(days=FUTURES_LOOKBACK_DAYS)
    ).strftime("%Y-%m-%d")
    try:
        pull_es_futures(futures_start, end)
        pull_es_options(start, end)
    except ValueError as err:  # no session in the window has data yet
        print(f"Nothing new: {err}")
        return {"history": 0, "excluded": 0}

    prices = load_cached_futures()
    prices = prices[prices["date"] >= pd.Timestamp(futures_start)]
    bars, overnight = clean_es_futures(prices)
    # Stop before the first session without futures prices: later sessions would
    # skip it (a two-night overnight return, shifted VAR lags) and, as ``last``
    # would move past it, it would never be retried. Tomorrow's run starts there.
    gaps = sessions_without_futures(bars["date"], last + pd.Timedelta(days=1), today)
    stop = gaps[0] if gaps else pd.Timestamp.max
    if gaps and gaps[0] < today:
        print(f"No futures prices for {gaps[0]:%Y-%m-%d}: stopping before it")
    bars = bars[bars["date"] < stop]
    new_bars = bars[bars["date"] > last]
    if new_bars.empty and not retry:
        print("Nothing new: no session after the saved state has prices yet")
        return {"history": 0, "excluded": 0}
    params = load_monitor_parameters()
    if new_bars.empty:
        p_new = pd.DataFrame(columns=P_DAILY_COLUMNS)
    else:
        prior_cv = float(state["p_daily"].sort_values("date")["cv_next"].iloc[-1])
        p_new = p_daily_measures(
            new_bars, overnight, params["tod"], params["alpha_bar"], prior_cv
        )

    options = load_cached_sessions()
    options = options[(options["date"] >= first) & (options["date"] < stop)]
    if options.empty:
        q_measures = pd.DataFrame(columns=["date"])
    else:
        clean, _ = clean_es_options(options, rates, prices)
        q_measures = (
            daily_measures(clean) if len(clean) else pd.DataFrame(columns=["date"])
        )
    counts, new_state = append_sessions(state, q_measures, p_new, params)
    save_state(new_state, state_dir)
    return counts


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument(
        "--state-dir",
        default=OUTPUT_DIR,
        help="folder with monitor_history.csv, monitor_excluded_days.csv and "
        "monitor_p_daily.csv (default: OUTPUT_DIR; in the nightly job, a checkout "
        "of the monitor_history branch)",
    )
    args = parser.parse_args()
    result = update(args.state_dir)
    print(
        f"Added {result['history']} history rows and {result['excluded']} excluded days"
    )
