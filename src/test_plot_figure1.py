"""
Unit tests for the Figure 1 summary statistics and the text generated from them.

The statistics shown under the chart on the ChartBook site and quoted in the
LaTeX report come from these functions, so every number is computed, not typed.
"""

import numpy as np
import pandas as pd
import pytest

from plot_figure1 import (
    chart_caption,
    figure1_data,
    figure1_summary,
    latex_macros,
    plot_figure1_html,
)


def make_measures() -> pd.DataFrame:
    """
    Daily RT, LT, QV (annualized decimals) with known values in each summary window:
    calm 2005 (RT 0.001, LT 0.01), fall 1998 (RT 0.02, LT 0.10), late 2008 (RT 0.30,
    LT 0.40, with one day at RT 0.80 and LT 0.90).

    Returns (pd.DataFrame): date, RT, LT, QV.
    """
    blocks = [
        ("1998-09-01", 20, 0.02, 0.10),
        ("2005-03-01", 20, 0.001, 0.01),
        ("2008-10-01", 20, 0.30, 0.40),
    ]
    frames = [
        pd.DataFrame({"date": pd.bdate_range(start, periods=n), "RT": rt, "LT": lt})
        for start, n, rt, lt in blocks
    ]
    m = pd.concat(frames, ignore_index=True)
    spike = m.index[-1]
    m.loc[spike, ["RT", "LT"]] = [0.80, 0.90]
    m["QV"] = 0.04  # sqrt(QV) = 20%
    return m


def test_summary_window_means_ratios_and_peaks() -> None:
    """
    figure1_summary averages each window in percent and finds the peaks.

    Returns (None): asserts; fails the test otherwise.
    """
    m = make_measures()
    s = figure1_summary(figure1_data(m))
    assert s["lt_mean_calm"] == pytest.approx(1.0)
    assert s["rt_mean_fall_1998"] == pytest.approx(2.0)
    assert s["ratio_fall_1998"] == pytest.approx(0.2)
    late_rt = (19 * 30 + 80) / 20
    late_lt = (19 * 40 + 90) / 20
    assert s["rt_mean_late_2008"] == pytest.approx(late_rt)
    assert s["ratio_late_2008"] == pytest.approx(late_rt / late_lt)
    assert s["lt_peak"] == pytest.approx(90)
    assert s["lt_peak_date"] == m["date"].iloc[-1]
    assert s["sqrt_qv_peak"] == pytest.approx(20)
    # Only the spike is above the paper's axis limit of 60 in the tail panels.
    assert s["days_above_paper_axis_rt"] == 1
    assert s["days_above_paper_axis_lt"] == 1
    assert s["days_above_paper_axis_sqrt_qv"] == 0


def test_generated_text_quotes_the_computed_statistics() -> None:
    """
    The chart caption and the LaTeX macros quote the computed statistics.

    Returns (None): asserts; fails the test otherwise.
    """
    s = figure1_summary(figure1_data(make_measures()))
    caption = chart_caption(s)
    for number in ["1.0", "10.0", f"{s['ratio_late_2008']:.2f}", "90", "2 days"]:
        assert number in caption
    macros = latex_macros(s)
    assert r"\newcommand{\FigOneRatioFallNinetyEight}{0.20}" in macros
    peak = s["lt_peak_date"]
    assert (
        rf"\newcommand{{\FigOneLTPeakDate}}{{{peak:%B} {peak.day}, {peak:%Y}}}"
        in macros
    )


def test_html_chart_has_one_line_per_panel_on_the_full_range() -> None:
    """
    The interactive chart plots the three series, unclipped, on a shared date axis.

    Returns (None): asserts; fails the test otherwise.
    """
    data = figure1_data(make_measures())
    fig = plot_figure1_html(data)
    assert len(fig.data) == 3
    assert np.nanmax(fig.data[1].y) == pytest.approx(90)  # LT^Q, above the paper's 60
    assert fig.layout.hovermode == "x unified"
