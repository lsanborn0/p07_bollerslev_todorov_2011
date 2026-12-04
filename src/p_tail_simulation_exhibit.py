"""
Exhibit for the Monte Carlo of the P tail estimator (simulate_p_tails.py).

The simulation gives the jumps the paper's own tails (Table 6, JF Table A.I:
xi- = 0.3865, xi+ = 0.4361) and fits them the paper's way. This module shows
what the fit recovers, next to what the same method gives on our SPY data:

- ``summary_table``: per simulation and tail, the median estimated xi across
  replications, its 10th-90th percentile range, the median number of moves
  fitted, and the median's bias relative to the true xi.
- ``summary_tex``: that table in LaTeX, between the true xi and our data's estimate.
- ``latex_macros``: the same numbers as macros for the report's text.
- ``plot_simulation``: every replication's xi-hat from the paper's method, per
  setting and tail, against the true xi and our data's estimate (the
  jump-conditioned fits are in the table only).

Outputs, in ``_output/``: p_tail_simulation.{csv,tex,png,pdf} and
p_tail_simulation_macros.tex.

The pass/fail checks (tolerances fixed in advance) are in
``test_p_tail_simulation_results.py``.
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # no display needed; lets doit and CI run headless
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.lines import Line2D

from settings import config
from simulate_p_tails import PAPER_TAILS, SIDES
from validate_p_panel import (
    GRID_COLOR,
    OURS_COLOR,
    TEXT_SECONDARY,
    save_figure,
)

OUTPUT_DIR = Path(config("OUTPUT_DIR"))

# The rows of the exhibit: macro key, label, simulation run, fitting method.
SIMULATIONS = pd.DataFrame(
    [
        ("CalmJumpsOnly", "No market noise (benchmark)", "calm_no_diffusion", "paper"),
        ("Calm", "Calm volatility (our pre-2007 path)", "calm", "paper"),
        (
            "CalmJumpCond",
            "Calm volatility (our pre-2007 path)",
            "calm",
            "jump_conditioned",
        ),
        ("OurPath", "Our Sep 2003–Dec 2008 volatility", "our_path", "paper"),
        (
            "OurPathJumpCond",
            "Our Sep 2003–Dec 2008 volatility",
            "our_path",
            "jump_conditioned",
        ),
    ],
    columns=["key", "label", "run", "method"],
)


def summary_table(results: pd.DataFrame) -> pd.DataFrame:
    """
    Median, 10th and 90th percentiles of the estimated xi per simulation and tail.

    Inputs:
        results (pd.DataFrame): the simulation results (run, method, side,
            replication, xi, n_fitted), as written by simulate_p_tails.py

    Returns (pd.DataFrame): key, label, run, method, side, median, p10, p90,
    n_fitted (median moves fitted), bias (median minus the paper's xi), in the
    order of SIMULATIONS and SIDES.
    """
    stats = (
        results.groupby(["run", "method", "side"])
        .agg(
            median=("xi", "median"),
            p10=("xi", lambda x: x.quantile(0.1)),
            p90=("xi", lambda x: x.quantile(0.9)),
            n_fitted=("n_fitted", "median"),
        )
        .reset_index()
    )
    sides = pd.DataFrame({"side": list(SIDES)})
    out = SIMULATIONS.merge(sides, how="cross").merge(
        stats, on=["run", "method", "side"], how="left"
    )
    true_xi = out["side"].map({side: PAPER_TAILS[side]["xi"] for side in SIDES})
    out["bias"] = out["median"] - true_xi
    return out


def number(x: float, decimals: int = 2) -> str:
    """
    A number for LaTeX text, with a typeset minus sign.

    Inputs:
        x (float): the number
        decimals (int): decimal places

    Returns (str): e.g. "0.22" or "$-$0.02".
    """
    text = f"{x:.{decimals}f}"
    if float(text) == 0:
        text = text.lstrip("-")  # no minus zero
    return "$-$" + text[1:] if text.startswith("-") else text


def our_xi(estimates: pd.DataFrame) -> pd.DataFrame:
    """
    Our estimated tail indices and standard errors, by side.

    Inputs:
        estimates (pd.DataFrame): our P tail estimates in tidy format (side,
            parameter, estimate, std_error), as in _data/p_tail_parameters.csv

    Returns (pd.DataFrame): indexed by side, with estimate and std_error.
    """
    xi = estimates[estimates["parameter"] == "xi"].set_index("side")
    return xi.loc[list(SIDES), ["estimate", "std_error"]]


def latex_macros(
    summary: pd.DataFrame, estimates: pd.DataFrame, results: pd.DataFrame
) -> str:
    """
    LaTeX macros holding the simulation's findings, for the report to quote.

    Names are \\PSim<key><statistic><Side>, e.g. \\PSimCalmXiLeft (median xi),
    \\PSimCalmXiLoLeft and \\PSimCalmXiHiLeft (10th and 90th percentiles),
    \\PSimCalmMovesLeft (median moves fitted) and \\PSimCalmBiasLeft (median
    minus the true xi); plus the true xi, our data's estimate and standard
    error, and the number of replications.

    Inputs:
        summary (pd.DataFrame): the output of summary_table
        estimates (pd.DataFrame): our P tail estimates in tidy format
        results (pd.DataFrame): the simulation results (for the replication count)

    Returns (str): one \\newcommand per line.
    """
    lines = ["% Generated by src/p_tail_simulation_exhibit.py; do not edit by hand."]

    def add(name: str, value: str) -> None:
        lines.append(rf"\newcommand{{\PSim{name}}}{{{value}}}")

    for row in summary.itertuples():
        side = row.side.capitalize()
        add(f"{row.key}Xi{side}", number(row.median))
        add(f"{row.key}XiLo{side}", number(row.p10))
        add(f"{row.key}XiHi{side}", number(row.p90))
        add(f"{row.key}Moves{side}", f"{row.n_fitted:.0f}")
        add(f"{row.key}Bias{side}", number(row.bias))
    ours = our_xi(estimates)
    for side in SIDES:
        add(f"TrueXi{side.capitalize()}", number(PAPER_TAILS[side]["xi"]))
        add(f"OurXi{side.capitalize()}", number(ours.loc[side, "estimate"]))
        add(f"OurXiSe{side.capitalize()}", number(ours.loc[side, "std_error"]))
    add("Replications", f"{results['replication'].nunique()}")
    return "\n".join(lines) + "\n"


METHOD_LABELS = {"paper": "Paper's", "jump_conditioned": "Jump-cond."}


def summary_tex(
    summary: pd.DataFrame, estimates: pd.DataFrame, our_moves: dict[str, int]
) -> str:
    """
    The simulation summary as a LaTeX tabular (booktabs).

    Rows: the true xi (the paper's estimates, given to the simulated jumps), each
    simulation (median [10th, 90th percentile] of xi-hat and median moves fitted),
    and our SPY data (estimate (standard error) and moves fitted).

    Inputs:
        summary (pd.DataFrame): the output of summary_table
        estimates (pd.DataFrame): our P tail estimates in tidy format
        our_moves (dict[str, int]): moves beyond 0.6% in our data, by side

    Returns (str): the tabular.
    """

    def cells(xi: str, moves: str) -> str:
        return f"{xi} & {moves}"

    lines = [
        r"\begin{tabular}{llrrrr}",
        r"\toprule",
        r" & & \multicolumn{2}{c}{Left tail} & \multicolumn{2}{c}{Right tail} \\",
        r"\cmidrule(lr){3-4} \cmidrule(lr){5-6}",
        r"Volatility & Method & $\hat\xi^-$ & Moves & $\hat\xi^+$ & Moves \\",
        r"\midrule",
        "True (paper's Table 6) & & "
        + " & ".join(cells(number(PAPER_TAILS[side]["xi"]), "") for side in SIDES)
        + r" \\",
    ]
    for (key, label, method), rows in summary.groupby(
        ["key", "label", "method"], sort=False
    ):
        by_side = rows.set_index("side")
        side_cells = []
        for side in SIDES:
            r = by_side.loc[side]
            xi = f"{number(r['median'])} [{number(r['p10'])}, {number(r['p90'])}]"
            side_cells.append(cells(xi, f"{r['n_fitted']:.0f}"))
        text = label.replace("–", "--")
        lines.append(
            f"{text} & {METHOD_LABELS[method]} & " + " & ".join(side_cells) + r" \\"
        )
    ours = our_xi(estimates)
    our_cells = [
        cells(
            f"{number(ours.loc[side, 'estimate'])} ({number(ours.loc[side, 'std_error'])})",
            f"{our_moves[side]}",
        )
        for side in SIDES
    ]
    lines += [
        r"\midrule",
        "Our SPY data & Paper's & " + " & ".join(our_cells) + r" \\",
        r"\bottomrule",
        r"\end{tabular}",
    ]
    return "\n".join(lines) + "\n"


INK = "#222222"  # medians and our data


def plot_simulation(
    summary: pd.DataFrame, results: pd.DataFrame, estimates: pd.DataFrame
) -> plt.Figure:
    """
    Dot plot of the paper's method's xi-hat across replications, one panel per tail.

    Rows, top down: the paper's tails with no market noise (a benchmark), with
    calm volatility (our pre-2007 path, tiled), and with our Sep 2003 - Dec 2008
    volatility; each has one dot per replication and a dark tick at the median.
    The bottom row is our SPY data (estimate +- 2 standard errors). The dashed
    line is the true xi. The jump-conditioned fits are in the table only: in calm
    volatility they equal the paper's method (no alpha_{t,i} reaches 0.6%).

    Inputs:
        summary (pd.DataFrame): the output of summary_table
        results (pd.DataFrame): the simulation results
        estimates (pd.DataFrame): our P tail estimates in tidy format

    Returns (plt.Figure): two panels sharing the rows.
    """
    sims = summary[summary["method"] == "paper"].drop_duplicates("key")
    n_rows = len(sims) + 1
    y_of = {key: n_rows - 1 - i for i, key in enumerate(sims["key"])}  # top down
    labels = [*sims["label"], "Our SPY data (estimate ± 2 s.e.)"]
    jitter = np.random.default_rng(0)
    ours = our_xi(estimates)

    fig, axes = plt.subplots(1, 2, figsize=(9, 3.4), sharex=True, sharey=True)
    for ax, side in zip(axes, SIDES):
        for sim in sims.itertuples():
            keep = (
                (results["run"] == sim.run)
                & (results["method"] == sim.method)
                & (results["side"] == side)
            )
            xi = results.loc[keep, "xi"].to_numpy()
            y = y_of[sim.key] + jitter.uniform(-0.15, 0.15, size=len(xi))
            ax.scatter(xi, y, s=10, color=OURS_COLOR, alpha=0.45, linewidths=0)
            median = summary.loc[
                (summary["key"] == sim.key) & (summary["side"] == side), "median"
            ].iloc[0]
            ax.plot([median], [y_of[sim.key]], marker="|", markersize=16,
                    markeredgewidth=2.5, color=INK)  # fmt: skip
        estimate, se = ours.loc[side, "estimate"], ours.loc[side, "std_error"]
        ax.errorbar([estimate], [0], xerr=[2 * se], fmt="D", color=INK,
                    markersize=5, capsize=3, linewidth=1.2)  # fmt: skip
        true_xi = PAPER_TAILS[side]["xi"]
        ax.axvline(true_xi, color=TEXT_SECONDARY, linestyle="--", linewidth=1)
        ax.axvline(0, color=GRID_COLOR, linewidth=1, zorder=0)
        ax.set_title(f"{side.capitalize()} tail (true $\\xi$ = {true_xi:.2f})",
                     fontsize=10)  # fmt: skip
        ax.set_xlabel(r"Estimated tail index $\hat\xi$ (paper's method)")
        ax.grid(axis="x", color=GRID_COLOR, linewidth=0.6)
        ax.set_axisbelow(True)
        for spine in ["top", "right", "left"]:
            ax.spines[spine].set_visible(False)
        ax.tick_params(colors=TEXT_SECONDARY, left=False)
        ax.axhline(0.5, color=GRID_COLOR, linewidth=0.8)  # our data below the line
    axes[0].set_yticks(range(n_rows - 1, -1, -1), labels, fontsize=8)
    handles = [
        Line2D([], [], marker="o", linestyle="", color=OURS_COLOR, alpha=0.6,
               label="One simulated sample"),
        Line2D([], [], marker="|", linestyle="", color=INK, markersize=12,
               markeredgewidth=2.5, label="Median across samples"),
        Line2D([], [], color=TEXT_SECONDARY, linestyle="--",
               label="True $\\xi$ (paper's Table 6)"),
    ]  # fmt: skip
    fig.legend(handles=handles, loc="lower center", ncol=3, frameon=False,
               fontsize=8)  # fmt: skip
    fig.tight_layout(rect=(0, 0.08, 1, 1))
    return fig


if __name__ == "__main__":
    from estimate_p_tails import P_TAIL_PATH, estimation_panel
    from realized_measures import load_p_panel
    from simulate_p_tails import SIMULATION_PATH

    results = pd.read_parquet(SIMULATION_PATH)
    estimates = pd.read_csv(P_TAIL_PATH)
    panel = load_p_panel()
    _, exceed = estimation_panel(panel.daily, panel.increments)
    our_moves = {side: len(exceed[side]) for side in SIDES}

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    summary = summary_table(results)
    summary.to_csv(OUTPUT_DIR / "p_tail_simulation.csv", index=False)
    (OUTPUT_DIR / "p_tail_simulation.tex").write_text(
        summary_tex(summary, estimates, our_moves)
    )
    (OUTPUT_DIR / "p_tail_simulation_macros.tex").write_text(
        latex_macros(summary, estimates, results)
    )
    save_figure(plot_simulation(summary, results, estimates), "p_tail_simulation")
    print(summary.drop(columns=["label", "run", "method"]).round(3).to_string())
    print(f"Our data: moves beyond 0.6% {our_moves}")
