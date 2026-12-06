"""Unit tests for the Table 5 and Table 7 site pages (table_pages.py), on made-up tables."""

import numpy as np
import pandas as pd

from table_pages import (
    table5_bias,
    table5_notes,
    table5_page,
    table5_with_paper,
    table7_gaps,
    table7_notes,
    table7_page,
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


def test_table7_notes_name_the_largest_gap_and_the_window():
    notes = table7_notes(comparison(), means(), "1996-01-04", "2007-06-30")
    assert "within 2.00 paper standard errors" in notes[0]
    assert "left tail's jumps beyond 7.5% per year (+2.00)" in notes[0]
    assert "0.260 against 0.085" in notes[1]  # xi, ours: left against right
    assert "K/F = 0.9, 0.9125, 0.925 for puts, 1.075, 1.0875, 1.1 for calls" in notes[2]
    assert "January 1996 &ndash; June 2007" in notes[2]


def test_table7_page_has_every_estimate():
    page = table7_page(comparison(), means(), "1996-01-04", "2007-06-30")
    for value in comparison()["estimate"]:
        assert f"{value:.4f}" in page
    assert page.startswith("<!DOCTYPE html>")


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


def test_table5_notes_report_both_biases_and_the_largest_gap():
    notes = table5_notes(table5(), table5(scale=0.5), 5000, 15, "Model A note.")
    assert "by 10% for LT<sup>Q</sup> and 30% for RT<sup>Q</sup>" in notes[0]
    assert "(paper: 5% and 15%)" in notes[0]
    assert "within 0.0030 of the paper's" in notes[1]  # RT median of A: 0.026 vs 0.023
    assert "5,000 days" in notes[2] and "15 trading days" in notes[2]


def test_table5_negative_bias_is_written_as_a_range():
    paper = table5()
    paper.loc["C", "lt_median"] = paper.loc["C", "lt_true"] * 0.97
    notes = table5_notes(table5(), paper, 5000, 15, "")
    assert "paper: -3% to 10%" in notes[0]


def test_table5_page_marks_the_missing_mad_of_model_a():
    page = table5_page(table5(), table5(), 5000, 15, "")
    assert page.count("&ndash;</td>") == 4  # LT and RT MAD of Model A, paper and ours


def test_table5_dataframe_has_ours_and_the_papers_columns():
    df = table5_with_paper(table5(), table5(scale=0.5))
    assert list(df["model"]) == list("ABCD")
    assert np.isclose(df.loc[0, "rt_median"], 0.026)
    assert np.isclose(df.loc[0, "paper_rt_median"], 0.023)


def test_table_page_with_a_figure_opens_on_the_table(tmp_path):
    from chart_text import table_page

    png = tmp_path / "fit.png"
    png.write_bytes(b"\x89PNG\r\n\x1a\n")
    page = table_page("T", "<table></table>", ["a note"], image=png, image_label="Fit")
    assert '<div class="view" id="view-table">' in page
    assert '<div class="view" id="view-figure" hidden>' in page
    assert ">Fit</button>" in page and "showView" in page
    assert "showView" not in table_page("T", "<table></table>", ["a note"])


def test_table7_page_with_the_update_shows_its_estimates_and_gaps():
    """
    With the update's Table 7, the page adds its estimates and a computed note.

    Inputs:
        None

    Returns (None): asserts on the page's text.
    """
    update = comparison()
    update["estimate"] = update["paper_estimate"] + 3 * update["paper_std_error"]
    page = table7_page(
        comparison(), means(), "1996-01-04", "2007-06-30",
        update=update, update_end="2025-08-29",
    )  # fmt: skip
    for value in update["estimate"]:
        assert f"{value:.4f}" in page
    assert "Update" in page
    assert "January 1996 &ndash; August 2025" in page
    assert "0.310 on the left and 0.110 on the right" in page  # xi, update
    assert "+3.0 and +3.0 paper standard errors" in page
    assert "Update" not in table7_page(comparison(), means(), "1996-01-04", "2007-06-30")
