"""
Unit tests for the Figure 2 summary statistics and the text generated from them.

The statistics shown under the charts on the ChartBook site and quoted in the
LaTeX report come from these functions, so every number is computed, not typed.
The replication itself (our numbers against the paper's) is tested in
test_figure2_replication.py.
"""

import numpy as np
import pandas as pd
import pytest

from plot_figure2 import (
    figure2_summary,
    p_to_q_share,
)


def make_premia() -> pd.DataFrame:
    """
    Daily premia with known extremes: options-only ERP(k) peaks at 0.30 on
    1998-10-02 and VRP(k) bottoms at -0.12 there; the full ERP(k) peaks at 0.10 on
    2008-11-14 and bottoms at -0.20 on 2008-10-28, and VRP(k) at -0.50 on 2008-10-31.
    The full premia (P minus Q) exist from 2004 on; P parts are 1% of the Q parts.

    Returns (pd.DataFrame): the columns of jump_risk_premia.parquet that are used.
    """
    dates = pd.bdate_range("1998-01-01", "2008-12-31")
    n = len(dates)
    df = pd.DataFrame({"date": dates})
    df["erp_options_only"] = 0.05
    df["erp_options_only_ma22"] = 0.05
    df["vrp_options_only_ma22"] = -0.02
    for col in ["erp_ma22", "vrp_ma22", "erp", "vrp"]:
        df[col] = np.nan
    full = df["date"] >= "2004-01-01"
    df.loc[full, ["erp_ma22", "erp"]] = 0.03
    df.loc[full, ["vrp_ma22", "vrp"]] = -0.01
    on = df["date"].eq
    df.loc[on("1998-10-02"), "erp_options_only_ma22"] = 0.30
    df.loc[on("1998-10-02"), "vrp_options_only_ma22"] = -0.12
    df.loc[on("2008-11-14"), "erp_ma22"] = 0.10
    df.loc[on("2008-10-28"), "erp_ma22"] = -0.20
    df.loc[on("2008-10-31"), "vrp_ma22"] = -0.50
    for premium, q_left, q_right in [("erp", -0.4, 0.2), ("vrp", 0.3, 0.1)]:
        df[f"{premium}_q_left"], df[f"{premium}_q_right"] = q_left, q_right
        df[f"{premium}_p_left"] = -0.01 * q_left * np.ones(n)
        df[f"{premium}_p_right"] = -0.01 * q_right * np.ones(n)
    return df


def test_p_to_q_share() -> None:
    """
    The P part's size relative to the Q part's, on the days with the full premium.

    Returns (None): asserts; fails the test otherwise.
    """
    assert p_to_q_share(make_premia(), "erp") == pytest.approx(0.01)
    assert p_to_q_share(make_premia(), "vrp") == pytest.approx(0.01)


def test_summary_finds_the_extremes_and_their_dates() -> None:
    """
    figure2_summary reports ERP(k) in percent, VRP(k) in decimals, with dates.

    Returns (None): asserts; fails the test otherwise.
    """
    s = figure2_summary(make_premia())
    assert s["first_date"] == pd.Timestamp("2004-01-01")
    assert s["erp_median_paper_sample"] == pytest.approx(5.0)
    assert s["erp_median_calm"] == pytest.approx(3.0)
    assert s["erp_peak_1998"] == pytest.approx(30.0)
    assert s["erp_peak_1998_date"] == pd.Timestamp("1998-10-02")
    assert s["vrp_trough_1998"] == pytest.approx(-0.12)
    assert s["erp_peak_2008"] == pytest.approx(10.0)
    assert s["erp_trough_2008"] == pytest.approx(-20.0)
    assert s["erp_trough_2008_date"] == pd.Timestamp("2008-10-28")
    assert s["vrp_trough_2008"] == pytest.approx(-0.50)
    assert s["vrp_trough_2008_date"] == pd.Timestamp("2008-10-31")


