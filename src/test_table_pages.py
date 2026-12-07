"""Unit tests for the Table 5 and Table 7 site pages (table_pages.py), on made-up tables."""

import numpy as np
import pandas as pd

from table_pages import (
    table5_bias,
    table7_gaps,
)


def comparison():
    """A Table 7 comparison: ours = paper + 0.5 s.e., except the left rate (+2 s.e.)."""
    rows = []
    paper = {
        ("left", "xi"): (0.25, 0.02),
        ("left", "sigma"): (0.05, 0.002),
        ("left", "rate"): (1.0, 0.05),
        ("right", "xi"): (0.08, 0.01),
        ("right", "sigma"): (0.024, 0.001),
        ("right", "rate"): (0.5, 0.04),
    }
    for (side, name), (value, se) in paper.items():
        shift = 2.0 if (side, name) == ("left", "rate") else 0.5
        rows.append(
            {
                "side": side,
                "parameter": name,
                "estimate": value + shift * se,
                "std_error": se,
                "paper_estimate": value,
                "paper_std_error": se,
            }
        )
    return pd.DataFrame(rows)


def means():
    return pd.DataFrame(
        {
            "side": ["left"] * 3 + ["right"] * 3,
            "moneyness": [0.925, 0.9125, 0.9, 1.075, 1.0875, 1.1],
        }
    )


def test_table7_gap_is_in_paper_standard_errors():
    gaps = table7_gaps(comparison())
    assert np.isclose(gaps[("left", "rate")], 2.0)
    assert np.isclose(gaps[("right", "xi")], 0.5)


def table5(scale=1.0):
    """A Table 5: medians 10% (LT) and 30% (RT) above the truth, times ``scale``."""
    true_lt = np.array([0.048, 0.042, 0.041, 0.038])
    true_rt = np.array([0.020, 0.017, 0.011, 0.010])
    return pd.DataFrame(
        {
            "lt_true": true_lt,
            "lt_median": true_lt * (1 + 0.10 * scale),
            "lt_mad": [np.nan, 0.007, 0.006, 0.007],
            "rt_true": true_rt,
            "rt_median": true_rt * (1 + 0.30 * scale),
            "rt_mad": [np.nan, 0.004, 0.002, 0.003],
        },
        index=pd.Index(list("ABCD"), name="model"),
    )


def test_table5_bias_is_median_over_truth():
    bias = table5_bias(table5())
    assert np.allclose(bias["lt"], 0.10) and np.allclose(bias["rt"], 0.30)


