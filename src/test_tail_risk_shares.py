"""Unit tests for tail_risk_shares.py (no data needed)."""

import numpy as np
import pandas as pd
import pytest

from tail_risk_shares import (
    PAPER_TABLE2,
    expected_total_variance_sums,
    macro_file,
    realized_total_variance_sums,
    share_macros,
    split_latex,
    variance_split,
)
from var_forecasts import N_LAGS, expected_cv_sums


def var_coef(a0, a1=None):
    """VAR coefficients with only an intercept and (optionally) a first lag."""
    n = len(a0)
    zero = np.zeros((n, n))
    return {
        "A0": np.asarray(a0, dtype=float),
        "A1": zero if a1 is None else np.asarray(a1, dtype=float),
        "A5": zero,
        "A22": zero,
    }


def test_the_papers_table2_gives_the_papers_shares():
    # Section 5.2: 14.8% rises, 88.4% falls, "close to 3/4" for falls minus rises
    s = variance_split(PAPER_TABLE2)
    assert round(s["vrp"], 4) == 0.0203
    assert round(100 * s["right_share"], 1) == 14.8
    assert round(100 * s["left_share"], 1) == 88.4
    assert round(100 * s["fear_share"], 1) == 73.6


def test_a_constant_var_forecasts_its_intercept_every_day():
    # With no lags, every forecast is A0, so h days add up to h * sum(A0)
    x = np.ones((30, 4))
    horizons = np.full(30, np.nan)
    horizons[25], horizons[29] = 3, 1
    sums = expected_total_variance_sums(x, var_coef([1.0, 0.2, 0.3, 0.5]), horizons)
    assert sums[25] == pytest.approx(3 * 2.0)
    assert sums[29] == pytest.approx(2.0)
    assert np.isnan(sums[N_LAGS - 2])  # fewer than 22 lags
    assert np.isnan(sums[26])  # no option that day


def test_with_only_cv_moving_it_matches_the_pipelines_cv_forecast():
    # If the other three variables are zero and stay zero, total variance is CV,
    # so the sum must equal var_forecasts.expected_cv_sums (same days, same lags)
    rng = np.random.default_rng(0)
    x = np.zeros((60, 4))
    x[:, 0] = 1 + rng.random(60)
    a1 = np.zeros((4, 4))
    a1[0, 0] = 0.6
    coef = var_coef([0.4, 0, 0, 0], a1)
    horizons = np.where(np.arange(60) % 7 == 0, 5.0, np.nan)
    ours = expected_total_variance_sums(x, coef, horizons)
    np.testing.assert_allclose(ours, expected_cv_sums(x, coef, horizons))


def test_realized_sums_add_the_next_h_days():
    x = np.zeros((5, 4))
    x[:, 0] = [1, 2, 3, 4, 5]
    x[:, 3] = 1  # overnight part, added to each day
    horizons = np.array([2, np.nan, 2, 1, 1])
    sums = realized_total_variance_sums(x, horizons)
    assert sums[0] == (2 + 1) + (3 + 1)  # days 1 and 2
    assert np.isnan(sums[1])  # no horizon
    assert sums[2] == (4 + 1) + (5 + 1)
    assert sums[3] == 5 + 1
    assert np.isnan(sums[4])  # runs past the data


def test_macros_and_table_report_the_shares():
    ours = variance_split(
        pd.Series(
            {
                "qv_q": 0.02,
                "qv_p": 0.01,
                "q_right": 0.0006,
                "q_left": 0.0075,
                "p_right": 0.0001,
                "p_left": 0.0005,
            }
        )
    )
    ours["qv_p_realized"] = 0.011
    ours["first_date"], ours["last_date"] = (
        pd.Timestamp("2003-10-10"),
        pd.Timestamp("2007-06-29"),
    )
    paper = variance_split(PAPER_TABLE2)
    m = share_macros(0.044, ours, paper, 0.0178)
    assert m["TailShareERP"] == "55" and m["TailShareERPPaper"] == "65"
    assert m["TailShareVRPRight"] == "5" and m["TailShareVRPLeft"] == "70"
    assert m["TailShareVRPLeftPaper"] == "88.4"
    assert m["TailShareStart"] == "October 2003" and m["TailShareEnd"] == "June 2007"
    assert m["TailShareQVPFigureTwoVAR"] == "0.0178"
    tex = split_latex(ours, paper)
    assert "Oct 2003 -- Jun 2007" in tex and "0.0005 (5.0\\%)" in tex
    assert "\\newcommand{\\TailShareERP}{55}" in macro_file(m)
    with pytest.raises(ValueError):
        macro_file({"TailShare2": "1"})
