"""Tests for the report's macros (report_macros.py) and for the report's use of them."""

import re
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from report_macros import (
    count,
    macro_lines,
    number,
    option_filter_macros,
    p_largest_move_macros,
    q_check_macros,
    table1_macros,
    table1_plain_macros,
    table5_comparison_latex,
)
from settings import config

OUTPUT_DIR = Path(config("OUTPUT_DIR"))
REPORT = Path(__file__).resolve().parents[1] / "reports" / "report.tex"
# Prefixes of the generated macros; any other capitalized command in the report is
# LaTeX's own or defined in the report's preamble.
GENERATED_PREFIXES = (
    "FigOne", "FigTwo", "FigSix", "TabOne", "TabFive", "TabSeven", "Opt", "Vix",
    "QCheck", "Extrap", "PPanel", "PPre", "PCrisis", "BPQ", "PSim", "TailShare", "Monitor",
)  # fmt: skip


def test_number_uses_a_minus_sign_and_drops_negative_zero():
    assert number(-0.304) == "$-$0.30"
    assert number(-0.001) == "0.00"
    assert number(1.234, 1) == "1.2"


def test_count_groups_thousands_for_latex():
    assert count(730191) == "730{,}191"
    assert count(14.0) == "14"


def test_macro_names_must_be_letters():
    assert "\\newcommand{\\TabOneQMin}{105}" in macro_lines({"TabOneQMin": "105"}, "x")
    with pytest.raises(ValueError):
        macro_lines({"TabOne2": "1"}, "x")


def test_table1_shares_of_the_papers_intensities():
    table = pd.DataFrame(
        {
            "measure": ["Q", "Q", "P", "P", "P", "P"],
            "side": ["left", "right", "left", "left", "right", "right"],
            "intensity": [1.05, 0.56, 0.001, 0.0005, 0.004, 0.0003],
            "paper": [1.0, 0.5, 0.1, 0.1, 0.01, 0.01],
        }
    )
    m = table1_macros(table)
    assert (m["TabOneQMin"], m["TabOneQMax"]) == ("105", "112")
    assert (m["TabOnePRightMin"], m["TabOnePRightMax"]) == ("3", "40")
    assert m["TabOnePLeftMax"] == "1.0"


def test_table1_in_years_between_jumps_and_crashes_per_rally():
    table = pd.DataFrame(
        {
            "measure": ["Q", "Q", "Q", "Q", "P"],
            "side": ["left", "right", "left", "right", "left"],
            "move": [0.1, 0.1, 0.2, 0.2, 0.1],
            "intensity": [0.5, 0.25, 0.12, 0.01, 0.001],
            "paper": [0.5, 0.2, 0.1, 0.01, 0.002],
        }
    )
    assert table1_plain_macros(table) == {
        "TabOneQFallTenYears": "2.0",  # 1 / 0.5
        "TabOneQRiseTenYears": "4.0",  # 1 / 0.25
        "TabOneCrashRally": "12.0",  # 0.12 / 0.01
        "TabOneCrashRallyPaper": "10.0",  # 0.1 / 0.01
    }


def test_largest_moves_are_percents_with_a_fall_as_a_positive_number():
    returns = pd.Series([-0.0276, 0.001, -0.004, 0.0376])
    assert p_largest_move_macros(returns) == {
        "TabOnePLargestFall": "2.8",
        "TabOnePLargestRise": "3.8",
    }


def test_option_filters_count_rows_days_and_steps():
    counts = pd.DataFrame({"rows": [1000, 800, 500], "days": [10, 10, 9]})
    m = option_filter_macros(counts)
    assert m == {
        "OptRawRows": "1{,}000",
        "OptCleanRows": "500",
        "OptDays": "9",
        "OptFilters": "2",
    }


def test_q_checks_need_each_row_exactly_once():
    rows = [
        "Monotone in strike (no spread arbitrage)",
        "Convex in strike (no butterfly arbitrage)",
        "Leave-one-out error, median (half-spreads)",
        "Quotes bracket the deepest target (K/F = 0.9 / 1.1)",
    ]
    checks = pd.DataFrame(
        {
            "Check": rows,
            "Left tail (puts)": [0.955, 0.844, 0.253, 0.99],
            "Right tail (calls)": [0.961, 0.903, 0.307, 0.47],
        }
    )
    m = q_check_macros(checks)
    assert m["QCheckMonotoneLeft"] == "95.5" and m["QCheckLooRight"] == "0.31"
    assert m["QCheckBracketRight"] == "47"
    with pytest.raises(KeyError):
        q_check_macros(checks.iloc[1:])


def test_table5_comparison_has_a_paper_and_an_ours_row_per_model():
    columns = ["lt_true", "lt_median", "lt_mad", "rt_true", "rt_median", "rt_mad"]
    t = pd.DataFrame(
        [[0.05, 0.051, np.nan, 0.02, 0.024, np.nan], [0.04, 0.045, 0.007] * 2],
        index=pd.Index(["A", "B"], name="model"),
        columns=columns,
    )
    tex = table5_comparison_latex(t, t)
    assert tex.count(" & Paper & ") == 2 and tex.count(" & Ours & ") == 2
    assert tex.count("--") == 4  # Model A's two MADs, paper and ours


def test_report_uses_only_macros_the_pipeline_defines():
    sources = [
        *OUTPUT_DIR.glob("*_macros.tex"),
        *OUTPUT_DIR.glob("*_summary.tex"),
    ]
    if not (OUTPUT_DIR / "report_macros.tex").exists():
        pytest.skip("run `doit report_macros` (and the exhibits) first")
    defined = set()
    for path in sources:
        defined |= set(re.findall(r"\\newcommand\{\\(\w+)\}", path.read_text()))
    used = set(re.findall(r"\\([A-Z][A-Za-z]+)", REPORT.read_text()))
    generated = {name for name in used if name.startswith(GENERATED_PREFIXES)}
    assert generated - defined == set()
