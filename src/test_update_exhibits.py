"""
Unit tests for update_exhibits.py: the update's tables next to the paper and the replication.
"""

import matplotlib

matplotlib.use("Agg")
import numpy as np
import pandas as pd
import pytest

from update_exhibits import (
    compare_samples,
    spy_data_checks,
    update_summary,
)


def table7_like(estimates: list[float]) -> pd.DataFrame:
    """
    A two-row frame in the format of table7_q_tail_parameters.csv.

    Inputs:
        estimates (list[float]): the two estimates (left xi, right xi)

    Returns (pd.DataFrame): side, parameter, estimate, std_error, paper_estimate, paper_std_error.
    """
    return pd.DataFrame(
        {
            "side": ["left", "right"],
            "parameter": ["xi", "xi"],
            "estimate": estimates,
            "std_error": [0.01, 0.02],
            "paper_estimate": [0.2581, 0.0793],
            "paper_std_error": [0.0282, 0.0147],
        }
    )


def test_paper_replication_and_update_side_by_side() -> None:
    """
    One row per key: the paper's value, the replication's and the update's, with s.e.

    Returns (None): asserts; fails the test otherwise.
    """
    replication = table7_like([0.28, 0.10])
    update = table7_like([0.31, 0.12]).iloc[::-1]  # row order must not matter
    out = compare_samples(
        replication,
        update,
        keys=["side", "parameter"],
        value="estimate",
        paper=("paper_estimate", "paper_std_error"),
    )
    left = out.set_index(["side", "parameter"]).loc[("left", "xi")]
    assert left["paper"] == 0.2581 and left["paper_std_error"] == 0.0282
    assert left["replication"] == 0.28 and left["replication_std_error"] == 0.01
    assert left["update"] == 0.31 and left["update_std_error"] == 0.01
    assert out["side"].tolist() == ["left", "right"]  # the replication's order


def test_summary_reports_the_held_up_statistics() -> None:
    """
    The summary computes the numbers the README quotes from the update's data.

    Returns (None): asserts; fails the test otherwise.
    """
    dates = pd.bdate_range("2009-01-02", "2025-08-29")
    measures = pd.DataFrame({"date": dates, "RT": 0.01, "LT": 0.04, "QV": 0.04})
    measures.loc[measures.index[:10], "LT"] = 0.005  # 10 days with LT below RT
    measures.loc[measures["date"] == pd.Timestamp("2020-03-16"), "LT"] = 0.40
    premia = pd.DataFrame(
        {
            "date": dates, "erp": 0.05, "vrp": -0.02,
            "erp_q_left": -0.06, "erp_q_right": 0.01, "erp_p_left": 0.0001,
            "erp_p_right": 0.0, "vrp_q_left": 0.02, "vrp_q_right": 0.0,
            "vrp_p_left": 0.0, "vrp_p_right": 0.0,
        }
    )  # fmt: skip
    summary = update_summary(measures, premia)
    assert summary["n_option_days"] == len(dates)
    assert summary["share_lt_above_rt"] == pytest.approx(1 - 10 / len(dates))
    assert summary["lt_peak_ratio_covid_crash"] == pytest.approx(0.40 / 0.04)
    assert summary["mean_erp"] == pytest.approx(0.05)
    assert summary["erp_p_to_q"] == pytest.approx(0.0001 / 0.07)
    assert summary["lt_peak"] == pytest.approx(40)  # annualized percent, as Figure 1


def test_spy_data_checks_measure_what_the_update_data_tests_check() -> None:
    """The README quotes these values next to test_p_update.py's thresholds: the
    largest 5-minute move, TAQ's close against CRSP's (CRSP's price taken absolute,
    since a negative price there marks a bid-ask average), and the anchor day's
    realized variance over the median day's."""
    days = pd.to_datetime(["2025-04-07", "2025-04-08", "2025-04-09"])
    moves = [1.02, 1.001, 1.002]  # one move up and back at 10:00 each day
    frames = []
    for day, move in zip(days, moves):
        stamps = pd.date_range(day + pd.Timedelta("9h35min"), periods=81, freq="5min")
        close = np.full(81, 100.0)
        close[5] = 100.0 * move
        frames.append(
            pd.DataFrame({"date": day, "timestamp": stamps, "close": close, "n_trades": 1})
        )
    clean = pd.concat(frames, ignore_index=True)
    gaps = np.array([0.001, -0.002, 0.0005])
    crsp = pd.DataFrame({"date": days, "prc": 100.0 * (1 + gaps) * [1, -1, 1]})

    checks = spy_data_checks(clean, crsp, anchor_day="2025-04-07")

    assert checks["max_five_minute_move"] == pytest.approx(np.log(1.02))
    taq_gaps = np.abs(1 / (1 + gaps) - 1)
    assert checks["taq_crsp_median_gap"] == pytest.approx(np.median(taq_gaps))
    assert checks["taq_crsp_max_gap"] == pytest.approx(taq_gaps.max())
    assert checks["anchor_rv_multiple"] == pytest.approx(
        (np.log(1.02) / np.log(1.002)) ** 2
    )


