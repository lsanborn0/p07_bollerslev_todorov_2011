"""Tests for the report's macros (report_macros.py) and for the report's use of them."""

import re
from pathlib import Path

import pandas as pd
import pytest

from report_macros import (
    option_filter_macros,
    p_largest_move_macros,
    q_check_macros,
    table1_macros,
    table1_plain_macros,
)
from settings import config

OUTPUT_DIR = Path(config("OUTPUT_DIR"))
REPORT = Path(__file__).resolve().parents[1] / "reports" / "report.tex"
# Prefixes of the generated macros; any other capitalized command in the report is
# LaTeX's own or defined in the report's preamble.
GENERATED_PREFIXES = (
    "FigOne", "FigTwo", "FigSix", "TabOne", "TabFive", "TabSeven", "Opt", "Vix",
    "QCheck", "Extrap", "PPanel", "PPre", "PCrisis", "BPQ", "PSim", "TailShare", "Update", "Monitor",
)  # fmt: skip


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
