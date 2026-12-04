"""
Unit tests for the P-panel summary and validation exhibits (synthetic inputs).
"""

import numpy as np
import pandas as pd
import pytest

from validate_p_panel import (
    coverage_label,
    large_move_validation,
    latex_macros,
    monthly_large_moves,
    p_panel_summary,
    validation_tex,
)


def make_daily() -> pd.DataFrame:
    """
    Four trading days over two years, with known realized measures.

    Returns (pd.DataFrame): the daily_realized schema.
    """
    return pd.DataFrame(
        {
            "date": pd.to_datetime(
                ["2005-03-01", "2005-11-25", "2006-03-01", "2006-03-02"]
            ),
            "rv": [1e-4, 2e-4, 1e-4, 3e-4],
            "cv": [0.8e-4, 2e-4, 1e-4, 2e-4],
            "rjv": [0.2e-4, 0.0, 0.0, 0.5e-4],
            "ljv": [0.0, 0.0, 0.0, 0.5e-4],
            "n_increments": [80, 44, 80, 80],
            "early_close": [False, True, False, False],
            "r_on": [np.nan, 0.01, -0.01, 0.0],
            "r_on_sq": [np.nan, 1e-4, 1e-4, 0.0],
            "n_jump_pos": [1, 0, 0, 1],
            "n_jump_neg": [0, 0, 0, 2],
            "n_filled_bars": [0, 1, 0, 2],
            "n_trades": [800, 300, 500, 900],
        }
    )


def make_increments() -> pd.DataFrame:
    """
    Five 5-minute increments with known sizes and thresholds, around the July 2007 split.

    Returns (pd.DataFrame): the increments schema.
    """
    return pd.DataFrame(
        {
            "date": pd.to_datetime(
                ["2005-03-01", "2005-03-01", "2008-10-10", "2008-10-10", "2008-11-03"]
            ),
            "bar": [5, 6, 1, 2, 3],
            "r": [0.008, 0.001, -0.009, 0.007, 0.0065],
            "alpha": [0.004, 0.004, 0.012, 0.005, 0.010],
            "n_trades": [100, 0, 500, 500, 500],
        }
    )


def test_summary_reports_each_year_and_the_whole_sample() -> None:
    """
    p_panel_summary gives coverage and realized measures per year and for the sample.

    Returns (None): asserts; fails the test otherwise.
    """
    out = p_panel_summary(make_daily()).set_index("period")
    assert list(out.index) == ["2005", "2006", "All"]
    assert out.loc["2005", "days"] == 2
    assert out.loc["2005", "early_closes"] == 1
    assert out.loc["All", "filled_bars"] == 3
    # Jump share: (RJV + LJV) / RV summed over days; 2006: 1e-4 / 4e-4.
    assert out.loc["2006", "jump_share"] == pytest.approx(0.25)
    # Overnight share pi = E[r_on^2] / (E[r_on^2] + E[RV]) over days with an
    # overnight return; 2006: 0.5e-4 / (0.5e-4 + 2e-4).
    assert out.loc["2006", "overnight_share"] == pytest.approx(0.2)
    # Annualized volatility from mean RV: 2006: sqrt(252 * 2e-4) in percent.
    assert out.loc["2006", "rv_vol_pct"] == pytest.approx(100 * np.sqrt(252 * 2e-4))
    assert out.loc["All", "jumps_pos"] == 2
    assert out.loc["All", "jumps_neg"] == 2
    assert out.loc["2006", "trades_per_day"] == 700  # median of 500 and 900


def test_large_move_validation_compares_counts_and_reports_the_threshold() -> None:
    """
    large_move_validation compares counts and reports the share above alpha.

    Returns (None): asserts; fails the test otherwise.
    """
    out = large_move_validation(make_increments()).set_index("period")
    pre, crisis = out.index
    assert out.loc[pre, "ours"] == 1
    assert out.loc[pre, "instructor"] == 4
    assert out.loc[crisis, "ours"] == 3
    assert out.loc[crisis, "instructor"] == 548
    # In the crisis only 2008-10-10 bar 2 (0.7% vs alpha 0.5%) exceeds its threshold.
    assert out.loc[crisis, "above_alpha"] == 1
    assert out.loc[crisis, "share_above_alpha"] == pytest.approx(1 / 3)
    assert out.loc[crisis, "max_alpha_pct"] == pytest.approx(1.2)


def test_monthly_large_moves_split_by_the_jump_threshold() -> None:
    """
    monthly_large_moves splits each month's 0.6% moves by alpha, zero-filling empty months.

    Returns (None): asserts; fails the test otherwise.
    """
    out = monthly_large_moves(make_increments()).set_index("month")
    assert out.loc[pd.Timestamp("2005-03-01"), "above_alpha"] == 1
    assert out.loc[pd.Timestamp("2008-10-01"), "above_alpha"] == 1
    assert out.loc[pd.Timestamp("2008-10-01"), "below_alpha"] == 1
    assert out.loc[pd.Timestamp("2008-11-01"), "below_alpha"] == 1
    # Months with no large move are kept, with zero counts.
    assert (
        out.loc[pd.Timestamp("2007-01-01"), ["above_alpha", "below_alpha"]].sum() == 0
    )


def test_latex_macros_quote_the_large_move_findings() -> None:
    """
    The LaTeX macros quote the large-move counts, share and largest threshold.

    Returns (None): asserts; fails the test otherwise.
    """
    macros = latex_macros(large_move_validation(make_increments()))
    assert r"\newcommand{\PCrisisLargeMoves}{3}" in macros
    assert r"\newcommand{\PCrisisLargeMovesInstructor}{548}" in macros
    assert r"\newcommand{\PCrisisShareAboveAlpha}{33}" in macros  # percent
    assert r"\newcommand{\PCrisisMaxAlpha}{1.20}" in macros  # percent


def test_coverage_label_counts_the_early_closes() -> None:
    """
    The coverage legend gives the full-day and early-close increment counts.

    Returns (None): asserts; fails the test otherwise.
    """
    assert (
        coverage_label(make_daily())
        == "Increments per day (80; 44 on the 1 early closes)"
    )


def test_windows_without_large_moves_are_reported_as_not_available() -> None:
    """
    A window with no 0.6% move has no share above alpha: the report says "n/a"
    rather than printing "nan".

    Returns (None): asserts on the macros and the table.
    """
    calm = make_increments().assign(r=0.001)
    validation = large_move_validation(calm)
    assert r"\newcommand{\PPreShareAboveAlpha}{n/a}" in latex_macros(validation)
    assert "nan" not in validation_tex(validation)


def test_coverage_label_without_early_closes() -> None:
    """
    With no early close in the sample, the legend leaves out the early-close clause.

    Returns (None): asserts on the label.
    """
    daily = make_daily().assign(early_close=False, n_increments=80)
    assert coverage_label(daily) == "Increments per day (80)"
