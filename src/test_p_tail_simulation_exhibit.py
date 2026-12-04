"""
Unit tests for the Monte Carlo exhibit (p_tail_simulation_exhibit.py).

They run on small made-up simulation results, so they run in CI.
"""

import pandas as pd
import pytest
from matplotlib.collections import PathCollection

from p_tail_simulation_exhibit import (
    latex_macros,
    number,
    plot_simulation,
    summary_table,
    summary_tex,
)


def fake_results() -> pd.DataFrame:
    """
    Simulation results with known medians: xi = 0.1, 0.2, ..., 0.5 per (run, method).

    Every run and method of the real simulation appears, with five replications per
    side; the left tail's xi values are 0.1-0.5 and the right tail's are 0.2 higher.

    Returns (pd.DataFrame): run, method, side, replication, xi, n_fitted.
    """
    cells = [
        ("calm_no_diffusion", "paper"),
        ("calm", "paper"),
        ("calm", "jump_conditioned"),
        ("our_path", "paper"),
        ("our_path", "jump_conditioned"),
    ]
    rows = []
    for run, method in cells:
        for side, shift in [("left", 0.0), ("right", 0.2)]:
            for rep in range(5):
                xi = 0.1 * (rep + 1) + shift
                rows.append((run, method, side, rep, xi, 100 + 10 * rep))
    columns = ["run", "method", "side", "replication", "xi", "n_fitted"]
    return pd.DataFrame(rows, columns=columns)


def test_summary_gives_each_simulation_its_median_spread_and_sample_size() -> None:
    """
    One row per simulation and tail: median xi, 10th-90th percentiles, median moves.

    Returns (None): asserts; fails the test otherwise.
    """
    summary = summary_table(fake_results())
    calm_left = summary[(summary["key"] == "Calm") & (summary["side"] == "left")]
    assert len(calm_left) == 1
    row = calm_left.iloc[0]
    assert row["median"] == pytest.approx(0.3)
    assert row["p10"] == pytest.approx(0.14)  # linear interpolation in 0.1..0.5
    assert row["p90"] == pytest.approx(0.46)
    assert row["n_fitted"] == pytest.approx(120)
    assert row["bias"] == pytest.approx(0.3 - 0.3865)  # median minus the paper's xi-
    assert summary["key"].unique().tolist() == [
        "CalmJumpsOnly",
        "Calm",
        "CalmJumpCond",
        "OurPath",
        "OurPathJumpCond",
    ]


def our_estimates() -> pd.DataFrame:
    """
    P tail estimates in the tidy format of estimate_p_tails.py (only the rows used).

    Returns (pd.DataFrame): side, parameter, estimate, std_error.
    """
    return pd.DataFrame(
        {
            "side": ["left", "right", "both"],
            "parameter": ["xi", "xi", "pi"],
            "estimate": [0.1176, 0.1966, 0.2884],
            "std_error": [0.0324, 0.0553, 0.0197],
        }
    )


def test_macros_quote_each_simulation_and_our_estimate_for_the_report() -> None:
    """
    One macro per statistic, simulation and tail, with a typeset minus sign.

    Returns (None): asserts; fails the test otherwise.
    """
    results = fake_results()
    macros = latex_macros(summary_table(results), our_estimates(), results)
    assert r"\newcommand{\PSimCalmXiLeft}{0.30}" in macros
    assert r"\newcommand{\PSimCalmXiLoLeft}{0.14}" in macros
    assert r"\newcommand{\PSimCalmXiHiLeft}{0.46}" in macros
    assert r"\newcommand{\PSimCalmMovesLeft}{120}" in macros
    assert r"\newcommand{\PSimCalmBiasLeft}{$-$0.09}" in macros  # 0.30 - 0.3865
    assert r"\newcommand{\PSimTrueXiRight}{0.44}" in macros
    assert r"\newcommand{\PSimOurXiLeft}{0.12}" in macros
    assert r"\newcommand{\PSimOurXiSeRight}{0.06}" in macros
    assert r"\newcommand{\PSimReplications}{5}" in macros


def test_numbers_that_round_to_zero_carry_no_minus_sign() -> None:
    """
    -0.001 prints as 0.00, not as minus zero; real negatives keep the minus.

    Returns (None): asserts; fails the test otherwise.
    """
    assert number(-0.001) == "0.00"
    assert number(-0.023) == "$-$0.02"


def test_table_sets_each_simulation_against_the_truth_and_our_data() -> None:
    """
    The table shows the true xi, each simulation's median [10th, 90th] and moves,
    and our data's estimate (standard error) and moves.

    Returns (None): asserts; fails the test otherwise.
    """
    results = fake_results()
    tex = summary_tex(
        summary_table(results), our_estimates(), {"left": 312, "right": 298}
    )
    calm = next(
        line
        for line in tex.splitlines()
        if line.startswith("Calm volatility (our pre-2007 path) &")
    )
    assert "0.30 [0.14, 0.46]" in calm  # left tail
    assert "0.50 [0.34, 0.66]" in calm  # right tail
    assert "120" in calm
    true = next(line for line in tex.splitlines() if line.startswith("True"))
    assert "0.39" in true and "0.44" in true
    ours = next(line for line in tex.splitlines() if line.startswith("Our SPY data"))
    assert "0.12 (0.03)" in ours and "312" in ours
    assert "0.20 (0.06)" in ours and "298" in ours
    assert "Sep 2003--Dec 2008" in tex  # LaTeX en dash


def test_figure_shows_the_papers_method_in_three_settings_and_our_data() -> None:
    """
    Two panels (left, right tail). Rows, top down: no market noise, calm volatility,
    our volatility (paper's method only: 5 replications each) and our SPY data. The
    true xi is marked with a vertical line.

    Returns (None): asserts; fails the test otherwise.
    """
    results = fake_results()
    fig = plot_simulation(summary_table(results), results, our_estimates())
    left, right = fig.axes
    labels = [t.get_text() for t in left.get_yticklabels()]
    assert labels == [
        "No market noise (benchmark)",
        "Calm volatility (our pre-2007 path)",
        "Our Sep 2003–Dec 2008 volatility",
        "Our SPY data (estimate ± 2 s.e.)",
    ]
    for ax, side, true_xi in [(left, "Left", 0.3865), (right, "Right", 0.4361)]:
        assert side in ax.get_title()
        scatters = [c for c in ax.collections if isinstance(c, PathCollection)]
        dots = sum(len(c.get_offsets()) for c in scatters)
        assert dots == 15  # 3 simulations x 5 replications, no jump-conditioned rows
        vertical_at = [line.get_xdata()[0] for line in ax.get_lines()]
        assert true_xi in vertical_at
