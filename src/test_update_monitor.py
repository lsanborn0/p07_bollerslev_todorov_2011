"""Tests for the monitor's nightly update: it must continue the history exactly.

The check that matters is that updating day by day gives the same numbers as
computing everything at once, so the live history never differs from a backfill.
"""

import numpy as np
import pandas as pd
import pytest

from monitor_measures import (
    HISTORY_COLUMNS,
    P_DAILY_COLUMNS,
    compute_history,
    p_daily_measures,
)
from monitor_parameters import PARAMETERS_PATH, load_monitor_parameters
from test_monitor import synthetic_bars
from update_monitor import append_sessions, load_state, save_state


def test_continued_threshold_recursion_matches_one_run():
    """Starting day 3 from day 2's saved ``cv_next`` gives day 3 and 4 as in one run."""
    bars, overnight = synthetic_bars(n_days=4, jump_day=1, seed=3)
    tod = np.ones(80)
    whole = p_daily_measures(bars, overnight, tod, alpha_bar=0.03)
    first = p_daily_measures(
        bars[bars["date"] <= whole["date"].iloc[1]], overnight, tod, alpha_bar=0.03
    )
    rest = p_daily_measures(
        bars[bars["date"] > whole["date"].iloc[1]],
        overnight,
        tod,
        alpha_bar=0.03,
        prior_cv=first["cv_next"].iloc[-1],
    )
    assert np.allclose(rest["cv"], whole["cv"].iloc[2:])
    assert np.allclose(rest["rjv"], whole["rjv"].iloc[2:])
    assert np.allclose(rest["cv_next"], whole["cv_next"].iloc[2:])
    tight = p_daily_measures(
        bars[bars["date"] > whole["date"].iloc[1]],
        overnight,
        tod,
        alpha_bar=0.03,
        prior_cv=1e-12,
    )
    assert (
        tight["cv"].iloc[0] < rest["cv"].iloc[0]
    )  # the seed sets the first day's thresholds


def synthetic_inputs(n_p=70, n_q=30, seed=1):
    rng = np.random.default_rng(seed)
    dates = pd.bdate_range("2025-06-02", periods=n_p)
    p_daily = pd.DataFrame(
        {
            "date": dates,
            "cv": rng.uniform(0.5e-4, 1.5e-4, n_p),
            "rjv": rng.uniform(0, 1e-6, n_p),
            "ljv": rng.uniform(0, 1e-6, n_p),
            "r_on_sq": rng.uniform(0, 5e-5, n_p),
        }
    )
    p_daily["cv_next"] = p_daily["cv"]
    q_dates = dates[-n_q:]
    q = pd.DataFrame(
        {
            "date": q_dates,
            "exdate": q_dates + pd.Timedelta(days=15),
            "bus_days_to_settlement": 10,
            "forward": 6500.0 + rng.normal(0, 20, n_q),
            "RT": rng.uniform(0.0008, 0.0012, n_q),
            "LT": rng.uniform(0.015, 0.025, n_q),
            "QV": 0.035,
            "n_puts": 40,
            "n_calls": 40,
        }
    )
    return p_daily, q


def test_updating_in_two_steps_equals_computing_everything_at_once():
    params = load_monitor_parameters(PARAMETERS_PATH)
    p_daily, q = synthetic_inputs()
    q.loc[25, ["n_puts"]] = 3  # a thin day: excluded, not in the history
    start = q["date"].iloc[0]
    usable = q[q["n_puts"] >= 10]
    full = compute_history(usable, p_daily, params, start=start)
    full["fi_ma22"] = full["fi"].rolling(22, min_periods=22).mean()

    split = q["date"].iloc[14]  # the saved state ends here
    old_q = usable[usable["date"] <= split]
    state = {
        "history": compute_history(
            old_q, p_daily[p_daily["date"] <= split], params, start=start
        ),
        "excluded": pd.DataFrame(columns=["date", "reason", "n_puts", "n_calls"]),
        "p_daily": p_daily.loc[p_daily["date"] <= split, P_DAILY_COLUMNS],
    }
    p_new = p_daily[p_daily["date"] > split]
    # the pulled window overlaps the saved days: those must be ignored
    counts, new = append_sessions(
        state, q[q["date"] >= q["date"].iloc[10]], p_new, params
    )

    assert counts == {"history": len(usable) - len(old_q), "excluded": 1}
    assert new["excluded"]["date"].tolist() == [q["date"].iloc[25]]
    assert new["history"].columns.tolist() == HISTORY_COLUMNS
    pd.testing.assert_frame_equal(new["history"], full, check_exact=False)
    assert len(new["p_daily"]) == len(p_daily)

    # running the same update again changes nothing
    again, same = append_sessions(new, q, p_new.iloc[:0], params)
    assert again == {"history": 0, "excluded": 0}
    pd.testing.assert_frame_equal(same["history"], new["history"])


def test_state_round_trips_through_csv_and_a_missing_state_is_refused(tmp_path):
    with pytest.raises(FileNotFoundError, match="fill_history"):
        load_state(tmp_path)
    p_daily, _ = synthetic_inputs(n_p=5, n_q=2)
    history = pd.DataFrame({name: [0.5] for name in HISTORY_COLUMNS}).assign(
        date=pd.Timestamp("2025-08-04"), exdate=pd.Timestamp("2025-09-19")
    )
    state = {
        "history": history,
        "excluded": pd.DataFrame(
            {
                "date": [pd.Timestamp("2025-08-05")],
                "reason": ["thin"],
                "n_puts": [3],
                "n_calls": [20],
            }
        ),
        "p_daily": p_daily[P_DAILY_COLUMNS],
    }
    save_state(state, tmp_path)
    loaded = load_state(tmp_path)
    pd.testing.assert_frame_equal(
        loaded["p_daily"], state["p_daily"], check_exact=False
    )
    assert loaded["history"]["exdate"].iloc[0] == pd.Timestamp("2025-09-19")


def test_a_history_file_with_the_old_forward_column_is_read_without_it(tmp_path):
    """The published file no longer carries the futures price; an older copy still loads."""
    p_daily, _ = synthetic_inputs(n_p=5, n_q=2)
    history = pd.DataFrame({name: [0.5] for name in HISTORY_COLUMNS}).assign(
        date=pd.Timestamp("2025-08-04"),
        exdate=pd.Timestamp("2025-09-19"),
        forward=6263.5,
    )
    state = {
        "history": history,
        "excluded": pd.DataFrame(columns=["date", "reason", "n_puts", "n_calls"]),
        "p_daily": p_daily[P_DAILY_COLUMNS],
    }
    save_state(state, tmp_path)
    assert "forward" not in load_state(tmp_path)["history"].columns
    assert "forward" not in HISTORY_COLUMNS


def test_a_session_with_prices_but_no_option_quotes_is_listed_as_excluded():
    params = load_monitor_parameters(PARAMETERS_PATH)
    p_daily, q = synthetic_inputs()
    split = q["date"].iloc[14]
    state = {
        "history": compute_history(
            q[q["date"] <= split],
            p_daily[p_daily["date"] <= split],
            params,
            start=q["date"].iloc[0],
        ),
        "excluded": pd.DataFrame(columns=["date", "reason", "n_puts", "n_calls"]),
        "p_daily": p_daily.loc[p_daily["date"] <= split, P_DAILY_COLUMNS],
    }
    after = q[q["date"] > split]
    missing = after["date"].iloc[2]
    counts, new = append_sessions(
        state, after[after["date"] != missing], p_daily[p_daily["date"] > split], params
    )
    assert counts["excluded"] == 1
    row = new["excluded"].iloc[0]
    assert row["date"] == missing and row["reason"] == "no option quotes"
    assert missing not in set(new["history"]["date"])


def test_an_outage_day_is_tried_again_and_enters_the_history_when_its_quotes_arrive():
    params = load_monitor_parameters(PARAMETERS_PATH)
    p_daily, q = synthetic_inputs()
    split = q["date"].iloc[14]
    state = {
        "history": compute_history(
            q[q["date"] <= split],
            p_daily[p_daily["date"] <= split],
            params,
            start=q["date"].iloc[0],
        ),
        "excluded": pd.DataFrame(columns=["date", "reason", "n_puts", "n_calls"]),
        "p_daily": p_daily.loc[p_daily["date"] <= split, P_DAILY_COLUMNS],
    }
    after = q[q["date"] > split]
    outage = after["date"].iloc[2]
    p_new = p_daily[p_daily["date"] <= after["date"].iloc[5]]
    p_new = p_new[p_new["date"] > split]

    # night 1: the day's quotes are missing
    _, night1 = append_sessions(state, after[after["date"] != outage], p_new, params)
    assert night1["excluded"]["reason"].tolist() == ["no option quotes"]

    # still missing on night 2: stays listed once, nothing doubled
    _, still = append_sessions(night1, after.iloc[:0], p_new.iloc[:0], params)
    assert still["excluded"]["date"].tolist() == [outage]

    # night 2: the quotes are there
    counts, night2 = append_sessions(night1, after, p_new.iloc[:0], params)
    assert counts == {"history": 1, "excluded": -1}
    assert night2["excluded"].empty
    assert outage in set(night2["history"]["date"])
    full = compute_history(
        q[q["date"] <= after["date"].iloc[5]],
        p_daily,
        params,
        start=q["date"].iloc[0],
    )
    full["fi_ma22"] = full["fi"].rolling(22, min_periods=22).mean()
    pd.testing.assert_frame_equal(night2["history"], full, check_exact=False)
