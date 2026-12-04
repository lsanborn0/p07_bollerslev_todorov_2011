"""
Unit tests for the comparison with Bollerslev, Patton and Quaedvlieg (2016)
(validate_bpq.py), on small synthetic inputs, so they run in CI.
"""

import numpy as np
import pandas as pd
import pytest

from validate_bpq import (
    comparison_table,
    latex_macros,
    plot_comparison,
    yearly_comparison,
    yearly_tex,
)


def make_increments() -> pd.DataFrame:
    """
    Three days of five 5-minute bars each; the last three bars of a day are post-close.

    Day 1 (2005-03-01): kept bars r = 0.01 and 0.02; the 0.02 bar is a jump (beyond
    its threshold alpha = 0.015). Day 2 (2005-03-02): kept bars 0.01 and 0.01, no
    jump. Day 3 (2010-01-04) is outside the comparison window.

    Returns (pd.DataFrame): date, timestamp, r, alpha (the P panel's increments schema).
    """
    rows = []
    days = {
        "2005-03-01": [0.01, 0.02, 0.05, 0.05, 0.05],
        "2005-03-02": [0.01, 0.01, 0.05, 0.05, 0.05],
        "2010-01-04": [0.01, 0.01, 0.05, 0.05, 0.05],
    }
    for day, returns in days.items():
        for i, r in enumerate(returns):
            stamp = pd.Timestamp(f"{day} 15:50") + pd.Timedelta(minutes=5 * i)
            rows.append((pd.Timestamp(day), stamp, r, 0.015))
    return pd.DataFrame(rows, columns=["date", "timestamp", "r", "alpha"])


def make_daily() -> pd.DataFrame:
    """
    Our full-day RV for the same three days (decimal), as in the daily table.

    Returns (pd.DataFrame): date, rv.
    """
    return pd.DataFrame(
        {
            "date": pd.to_datetime(["2005-03-01", "2005-03-02", "2010-01-04"]),
            "rv": [0.008, 0.0077, 0.0077],
        }
    )


def make_bpq() -> pd.DataFrame:
    """
    BPQ measures (daily %^2) for day 1, day 3 and a day we do not have.

    Returns (pd.DataFrame): date, rv, bpv, rj.
    """
    return pd.DataFrame(
        {
            "date": pd.to_datetime(["2005-03-01", "2005-03-03", "2010-01-04"]),
            "rv": [5.5, 1.0, 2.0],
            "bpv": [1.2, 0.9, 1.8],
            "rj": [4.3, 0.1, 0.2],
        }
    )


def test_comparison_aligns_our_session_and_units_with_bpq() -> None:
    """
    Days in both sources and in the window, our measures on bars up to the close, in %^2.

    Returns (None): asserts; fails the test otherwise.
    """
    table = comparison_table(
        make_increments(),
        make_daily(),
        make_bpq(),
        start=pd.Timestamp("2003-09-10"),
        end=pd.Timestamp("2008-12-31"),
    )
    assert table["date"].tolist() == [pd.Timestamp("2005-03-01")]
    row = table.iloc[0]
    assert row["rv_ours"] == pytest.approx((0.01**2 + 0.02**2) * 1e4)  # 5.0
    assert row["cv_ours"] == pytest.approx(0.01**2 * 1e4)  # the jump is left out
    assert row["rv_ours_full_day"] == pytest.approx(80.0)
    assert row["rv_bpq"] == 5.5
    assert row["bpv_bpq"] == 1.2
    assert row["rj_bpq"] == 4.3
    assert np.isfinite(table.select_dtypes("number").to_numpy()).all()


def make_table() -> pd.DataFrame:
    """
    A comparison over two years with known statistics.

    2005: ours exactly 2 x BPQ (log correlation 1, ratio 2), CV half of RV, BPQ's
    RJ a quarter of RV. 2006: ours equal to BPQ's.

    Returns (pd.DataFrame): the comparison_table schema.
    """
    rv_bpq = np.array([1.0, 2.0, 4.0, 1.0, 3.0])
    ours = rv_bpq * np.array([2, 2, 2, 1, 1])
    return pd.DataFrame(
        {
            "date": pd.to_datetime(
                ["2005-01-03", "2005-01-04", "2005-01-05", "2006-01-03", "2006-01-04"]
            ),
            "rv_ours": ours,
            "cv_ours": ours / 2,
            "rv_ours_full_day": ours,
            "rv_bpq": rv_bpq,
            "bpv_bpq": rv_bpq * 0.75,
            "rj_bpq": rv_bpq * 0.25,
        }
    )


def test_yearly_comparison_summarizes_each_year_and_the_whole_window() -> None:
    """
    Per year and overall: days, log correlations, median RV ratio and jump shares.

    Returns (None): asserts; fails the test otherwise.
    """
    yearly = yearly_comparison(make_table()).set_index("period")
    assert yearly.index.tolist() == ["2005", "2006", "All"]
    y2005 = yearly.loc["2005"]
    assert y2005["days"] == 3
    assert y2005["rv_log_corr"] == pytest.approx(1.0)
    assert y2005["cv_bpv_log_corr"] == pytest.approx(1.0)
    assert y2005["rv_ratio"] == pytest.approx(2.0)
    assert y2005["jump_share_ours"] == pytest.approx(0.5)
    assert y2005["jump_share_bpq"] == pytest.approx(0.25)
    assert yearly.loc["All", "days"] == 5
    assert yearly.loc["All", "rv_ratio"] == pytest.approx(2.0)  # median of 2,2,2,1,1


def test_macros_quote_the_overall_comparison_for_the_report() -> None:
    """
    Macros for the whole window, the weakest year, the dropped days and the post-close share.

    Returns (None): asserts; fails the test otherwise.
    """
    table = make_table()
    table["rv_ours_full_day"] = table["rv_ours"] * 1.02  # post-close bars add 2%
    macros = latex_macros(yearly_comparison(table), table, our_days=7)
    assert r"\newcommand{\BPQDays}{5}" in macros
    assert r"\newcommand{\BPQDroppedDays}{2}" in macros
    assert r"\newcommand{\BPQRVRatio}{2.00}" in macros
    assert r"\newcommand{\BPQJumpShareOurs}{50}" in macros  # percent
    assert r"\newcommand{\BPQJumpShareBPQ}{25}" in macros
    assert r"\newcommand{\BPQPostCloseShare}{2.0}" in macros  # percent of RV
    assert r"\newcommand{\BPQCVCorrMinYear}{" in macros


def test_table_has_a_row_per_year_and_the_whole_window() -> None:
    """
    One LaTeX row per year plus the whole window, with jump shares in percent.

    Returns (None): asserts; fails the test otherwise.
    """
    tex = yearly_tex(yearly_comparison(make_table()))
    rows = [line for line in tex.splitlines() if line.endswith(r"\\")]
    assert [row.split(" & ")[0] for row in rows[1:]] == ["2005", "2006", "2005--2006"]
    assert "50.0 & 25.0" in rows[1]


def test_figure_plots_both_comparisons_on_log_scales_with_a_45_degree_line() -> None:
    """
    Two log-log panels (RV vs. RV, CV vs. BPV), each with the line y = x.

    Returns (None): asserts; fails the test otherwise.
    """
    table = make_table()
    fig = plot_comparison(table, yearly_comparison(table))
    rv_panel, cv_panel = fig.axes
    assert "RV" in rv_panel.get_xlabel() and "RV" in rv_panel.get_ylabel()
    assert "BPV" in cv_panel.get_xlabel() and "CV" in cv_panel.get_ylabel()
    for ax in (rv_panel, cv_panel):
        assert ax.get_xscale() == "log" and ax.get_yscale() == "log"
        diagonal = [
            line
            for line in ax.get_lines()
            if np.allclose(line.get_xdata(), line.get_ydata())
        ]
        assert diagonal
