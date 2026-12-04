"""
Unit tests for the Figure 6 summary statistics and the text generated from them.

The statistics shown under the chart on the ChartBook site and quoted in the
LaTeX report come from these functions, so every number is computed, not typed.
"""

import numpy as np
import pandas as pd
import pytest

from plot_figure6 import chart_caption, figure6_summary, latex_macros


def make_data() -> pd.DataFrame:
    """
    A small Figure 6 table with known values: our curve is the paper's plus 0.1.

    Returns (pd.DataFrame): bar, time_et, time_cst, tod, tod_paper.
    """
    times = ["09:40", "11:00", "12:00", "12:30", "13:00", "16:00", "16:15"]
    paper = np.array([1.40, 0.90, 0.70, 0.60, 0.80, 1.10, 0.70])
    return pd.DataFrame(
        {
            "bar": np.arange(1, len(times) + 1),
            "time_et": times,
            "time_cst": [f"{int(t[:2]) - 1:02d}{t[2:]}" for t in times],
            "tod": paper + 0.1,
            "tod_paper": paper,
        }
    )


def test_summary_compares_our_curve_with_the_papers() -> None:
    """
    figure6_summary finds the open, the midday low, the correlation and the mean.

    Returns (None): asserts; fails the test otherwise.
    """
    s = figure6_summary(make_data())
    assert s["open_tod"] == pytest.approx(1.50)
    assert s["open_tod_paper"] == pytest.approx(1.40)
    # Midday window is 11:00-13:00 ET: the low is at 12:30 for both curves.
    assert s["midday_min"] == pytest.approx(0.70)
    assert s["midday_min_paper"] == pytest.approx(0.60)
    assert s["midday_min_time_et"] == "12:30"
    # A constant shift leaves the shape identical over the 09:40-16:00 session.
    assert s["correlation"] == pytest.approx(1.0)
    assert s["mean_tod"] == pytest.approx(make_data()["tod"].mean())


def test_generated_text_quotes_the_computed_statistics() -> None:
    """
    The chart caption and the LaTeX macros quote the computed statistics.

    Returns (None): asserts; fails the test otherwise.
    """
    s = figure6_summary(make_data())
    caption = chart_caption(s)
    for number in ["1.50", "1.40", "0.70", "0.60", "12:30", "1.00"]:
        assert number in caption
    assert f"{make_data()['tod'].mean():.3f}" in caption  # mean of our values
    macros = latex_macros(s)
    assert r"\newcommand{\FigSixOpen}{1.50}" in macros
    assert r"\newcommand{\FigSixCorrelation}{1.00}" in macros
