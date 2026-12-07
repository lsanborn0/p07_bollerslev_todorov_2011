"""
Unit tests for the Monte Carlo exhibit (p_tail_simulation_exhibit.py).

They run on small made-up simulation results, so they run in CI.
"""

import pandas as pd
import pytest

from p_tail_simulation_exhibit import (
    summary_table,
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


