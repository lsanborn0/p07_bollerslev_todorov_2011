"""
How the P tail estimates move with the estimation window and the truncation level.

The course staff asked for this figure (email of December 2, 2026): since the
window drives our P-side results, show how the tail estimates change with the
window and with the paper's 0.6% truncation level.

For each window and each truncation level (log moves of 0.4% to 1.4%), the P
tails are re-estimated with the paper's GMM (estimate_p_tails.py, Appendix A.1):

- by the paper's method: every 5-minute move beyond the level enters the fit;
- by our jump-conditioned variant (a robustness check, not the paper's method):
  only moves that are also beyond their jump threshold alpha_{t,i}.

Reported per cell: the number of moves fitted in each tail, the tail index xi
(with its GMM standard error), and the implied yearly intensity of moves beyond
-10% and +10%, as in Table 1: the yearly rate of moves beyond the level,
252 (a + b mean CV / (1 - pi)) floored at zero as for Figure 2 (jump_risk_premia.py),
times the fitted GPD's share of them beyond 10%. Cells where either tail has
fewer than MIN_FIT moves are left empty; those with fewer than MIN_RELIABLE are
fitted but flagged.

Figures:

- ``p_tail_sensitivity``: xi, the rate beyond 10% and the move counts against the
  truncation level, for our estimation window (Sep 2003 - Dec 2008);
- ``p_tail_sensitivity_full``: the same for the whole sample, Sep 2003 - UPDATE_END_DATE;
- ``p_tail_by_window``: xi and the rate beyond 10% at the paper's 0.6% level, by
  window, before and after the paper's sample.

Windows after 2008 use the update panel (realized_measures.py), whose jump
thresholds alpha_{t,i} come from its own time-of-day factor and alpha-bar; this
matters only for the jump-conditioned variant. Every cell is in the CSV.
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # no display needed; lets doit and CI run headless
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import plotly.graph_objects as go
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
from plotly.subplots import make_subplots

from estimate_p_tails import (
    estimate_p_tail_parameters,
    estimation_panel,
    params_dict,
    truncation_level,
)
from jump_risk_premia import TRADING_DAYS, p_intensity
from settings import config
from simulate_p_tails import PAPER_TAILS
from tail_integrals import psi
from validate_p_panel import GRID_COLOR, TEXT_SECONDARY, save_figure

DATA_DIR = Path(config("DATA_DIR"))
OUTPUT_DIR = Path(config("OUTPUT_DIR"))
SENSITIVITY_PATH = DATA_DIR / "p_tail_sensitivity.parquet"
FIGURE_STEM = "p_tail_sensitivity"

# The windows, in plotting order; the first is our estimation window, drawn in
# p_tail_sensitivity. TAQ starts on 2003-09-10; the paper's P sample ends in June
# 2007. July 2007 - December 2008 alone is left out: above a 0.7% level it gives
# the same fit as Sep 2003 - Dec 2008, whose large moves are nearly all in the
# crisis. After 2008: the decade to 2019 (incl. Feb 2018), the years from 2020
# (incl. Mar 2020 and Aug 2024), both together, and the whole sample.
# The windows after 2019 end on UPDATE_END_DATE (settings.py).
UPDATE_END = pd.Timestamp(config("UPDATE_END_DATE"))
FULL_WINDOW = f"Sep 2003–{UPDATE_END:%b %Y}"
WINDOWS = pd.DataFrame(
    {
        "window": ["Sep 2003–Dec 2008", "Sep 2003–Jun 2007", "Jan 2009–Dec 2019",
                   f"Jan 2020–{UPDATE_END:%b %Y}", f"Jan 2009–{UPDATE_END:%b %Y}",
                   FULL_WINDOW],
        "start": pd.to_datetime(["2003-09-10", "2003-09-10", "2009-01-01",
                                 "2020-01-01", "2009-01-01", "2003-09-10"]),
        "end": pd.to_datetime(["2008-12-31", "2007-06-30", "2019-12-31",
                               UPDATE_END, UPDATE_END, UPDATE_END]),
    }
)  # fmt: skip

SIDES = ("left", "right")
METHODS = ("paper", "jump_conditioned")
# Up to 1.4%: the last level with enough moves to fit both tails on 2003-2008
# (10 falls); above it there are too few.
TRUNCATION_MOVES = tuple(np.round(np.arange(0.004, 0.0141, 0.001), 3))
LARGE_MOVE = 0.10  # Table 1's 10% moves
MIN_FIT = 10  # fewer moves in a tail: no fit (estimate_p_tails.fit_gpd refuses)
MIN_RELIABLE = 30  # fewer moves in a tail: fitted, but flagged as unreliable
PAPER_MOVE = 0.006  # the paper's truncation level (Appendix A.1)
# Table 1 of the working paper (JF Table I), under P: yearly intensity of moves
# beyond 10%.
PAPER_INTENSITY_10 = {"left": 0.0017, "right": 0.0050}
RATE_FLOOR = 1e-8  # smaller rates (0 for a bounded tail) are drawn at this level
FLOOR_LABEL = "Rate below 10⁻⁸ per year, drawn at 10⁻⁸ (0 = bounded tail, ξ < 0)"
# Categorical slots 1-2 of the dataviz palette (validated), one per method.
METHOD_COLORS = {"paper": "#257de0", "jump_conditioned": "#f47230"}
METHOD_LABELS = {
    "paper": "Paper's method: every move beyond the cutoff",
    "jump_conditioned": "Our check: only moves flagged as jumps (jump-conditioned)",
}
PAPER_VALUE_STYLE = "-."  # the paper's estimate
PAPER_VALUE_LABEL = "Paper's estimate (Table 6 ξ; Table 1 rate)"
PAPER_CUTOFF_LABEL = "Paper's cutoff, 0.6%"
LABEL_BOX = {"facecolor": "white", "edgecolor": "none", "pad": 1, "alpha": 0.85}
TAILS = (("left", "Down moves"), ("right", "Up moves"))
CUTOFF_AXIS = "Cutoff: smallest 5-minute move counted (%)"


def gpd_share(excess: float, xi: float, sigma: float) -> float:
    """
    Share of GPD exceedances larger than ``excess``, for any shape xi.

    tail_integrals.gpd_survival requires 0 < xi < 1 (the Q tails); the P fits
    here can be thin. For xi < 0 the GPD ends at sigma / |xi| and the share
    beyond that is 0; xi = 0 is the exponential limit.

    Inputs:
        excess (float): the excess over the truncation level, psi scale (>= 0)
        xi (float): GPD shape
        sigma (float): GPD scale, psi scale

    Returns (float): the share, in [0, 1].
    """
    if abs(xi) < 1e-12:
        return float(np.exp(-excess / sigma))
    base = 1 + xi * excess / sigma
    return float(base ** (-1 / xi)) if base > 0 else 0.0


def fit_cell(
    daily: pd.DataFrame,
    increments: pd.DataFrame,
    start: pd.Timestamp,
    end: pd.Timestamp,
    move: float,
    jump_conditioned: bool,
    standard_errors: bool,
) -> dict:
    """
    The P tail fit for one window, truncation level and method.

    Inputs:
        daily (pd.DataFrame): the P panel's daily table
        increments (pd.DataFrame): the P panel's increments (date, r, alpha)
        start (pd.Timestamp): first day of the window
        end (pd.Timestamp): last day of the window
        move (float): the truncation level, as a log move (0.006 = 0.6%)
        jump_conditioned (bool): True for our variant, False for the paper's method
        standard_errors (bool): whether to compute GMM standard errors of xi

    Returns (dict): n_<side>, xi_<side>, se_xi_<side>, sigma_<side>, a_<side>,
    b_<side>, rate_<side> (yearly) and intensity_<side>_10 (yearly, beyond 10%)
    for both sides, and mean_cv (daily %^2); NaN where the cell cannot be fitted.
    """
    _, exceed = estimation_panel(
        daily, increments, start, end, move, jump_conditioned=jump_conditioned
    )
    out = {f"n_{side}": len(exceed[side]) for side in SIDES}
    if min(out.values()) < MIN_FIT:
        return out
    estimates = estimate_p_tail_parameters(
        daily, increments, start, end, move,
        standard_errors=standard_errors, jump_conditioned=jump_conditioned,
    )  # fmt: skip
    p = params_dict(estimates)
    se = dict(
        zip(zip(estimates["side"], estimates["parameter"]), estimates["std_error"])
    )
    mean_cv = estimates.attrs["mean_cv"]
    out["mean_cv"] = mean_cv
    for side in SIDES:
        rate = TRADING_DAYS * float(p_intensity(p, side, mean_cv))
        out.update(
            {
                f"xi_{side}": p[(side, "xi")],
                f"se_xi_{side}": se[(side, "xi")],
                f"sigma_{side}": p[(side, "sigma")],
                f"a_{side}": p[(side, "a")],
                f"b_{side}": p[(side, "b")],
                f"rate_{side}": rate,
                f"intensity_{side}_10": rate
                * gpd_share(
                    psi(LARGE_MOVE, side) - truncation_level(side, move),
                    p[(side, "xi")],
                    p[(side, "sigma")],
                ),
            }
        )
    return out


def sensitivity_grid(
    daily: pd.DataFrame,
    increments: pd.DataFrame,
    windows: pd.DataFrame,
    moves: tuple[float, ...] = TRUNCATION_MOVES,
    standard_errors: bool = True,
) -> pd.DataFrame:
    """
    The P tail fit for every window, truncation level and method.

    Inputs:
        daily (pd.DataFrame): the P panel's daily table
        increments (pd.DataFrame): the P panel's increments (date, r, alpha)
        windows (pd.DataFrame): window (label), start, end
        moves (tuple[float, ...]): truncation levels, as log moves
        standard_errors (bool): whether to compute GMM standard errors of xi

    Returns (pd.DataFrame): window, start, end, move, method and the columns of
    fit_cell; one row per window, level and method.
    """
    rows = []
    for w in windows.itertuples():
        for move in moves:
            for method in METHODS:
                cell = fit_cell(
                    daily, increments, w.start, w.end, move,
                    jump_conditioned=method == "jump_conditioned",
                    standard_errors=standard_errors,
                )  # fmt: skip
                rows.append(
                    {"window": w.window, "start": w.start, "end": w.end,
                     "move": move, "method": method, **cell}
                )  # fmt: skip
    return pd.DataFrame(rows)


def baseline_cells(grid: pd.DataFrame, method: str) -> pd.DataFrame:
    """
    The first window's cells for one method, ordered by truncation level.

    Inputs:
        grid (pd.DataFrame): the output of sensitivity_grid
        method (str): "paper" or "jump_conditioned"

    Returns (pd.DataFrame): the grid rows, with level_pct (the level in percent).
    """
    first = grid["window"].iloc[0]
    cells = grid[(grid["window"] == first) & (grid["method"] == method)]
    cells = cells.sort_values("move").copy()
    cells["level_pct"] = 100 * cells["move"]
    return cells


def style_axis(ax: plt.Axes) -> None:
    """
    Recessive grid and axes, as in the project's other figures.

    Inputs:
        ax (plt.Axes): the panel

    Returns (None): styles the panel in place.
    """
    ax.grid(color=GRID_COLOR, linewidth=0.6)
    ax.set_axisbelow(True)
    for spine in ["top", "right"]:
        ax.spines[spine].set_visible(False)
    ax.tick_params(colors=TEXT_SECONDARY)


def label_reference(ax: plt.Axes, value: float, text: str) -> None:
    """
    Draw the paper's value as a gray dash-dot line and the paper's 0.6% cutoff as
    a dotted line, each labelled just right of the cutoff.

    Inputs:
        ax (plt.Axes): the panel
        value (float): the paper's value in this panel
        text (str): the label of the paper's value

    Returns (None): draws on the panel in place.
    """
    ax.axvline(100 * PAPER_MOVE, color=TEXT_SECONDARY, linestyle=":", linewidth=1)
    ax.axhline(value, color=TEXT_SECONDARY, linestyle=PAPER_VALUE_STYLE, linewidth=1)
    ax.annotate(PAPER_CUTOFF_LABEL, (100 * PAPER_MOVE, 1),
                xycoords=("data", "axes fraction"), xytext=(3, -3),
                textcoords="offset points", ha="left", va="top", fontsize=8,
                bbox=LABEL_BOX, color=TEXT_SECONDARY)  # fmt: skip
    ax.annotate(text, (100 * PAPER_MOVE, value), xytext=(3, 2),
                textcoords="offset points", ha="left", va="bottom", fontsize=8,
                bbox=LABEL_BOX, color=TEXT_SECONDARY)  # fmt: skip


def plot_xi_panel(ax: plt.Axes, grid: pd.DataFrame, side: str, title: str) -> None:
    """
    Tail index xi of one tail against the truncation level, by both methods, each
    with +-2 standard errors (a band for the paper's method, bars for the
    variant), against the paper's xi and 0.6% cutoff. The y range follows the
    estimates, so the widest bands and bars (few moves) run off the panel.

    Inputs:
        ax (plt.Axes): the panel
        grid (pd.DataFrame): the output of sensitivity_grid
        side (str): "left" (down moves) or "right" (up moves)
        title (str): the panel title

    Returns (None): draws on the panel in place.
    """
    column = f"xi_{side}"
    reference = PAPER_TAILS[side]["xi"]
    cells = {m: baseline_cells(grid, m).dropna(subset=[column]) for m in METHODS}
    values = pd.concat([c[column] for c in cells.values()])
    bottom, top = min(values.min(), reference), max(values.max(), reference)
    span = top - bottom
    for method, c in cells.items():
        color, se = METHOD_COLORS[method], 2 * c[f"se_{column}"]
        if method == "paper":  # error bars for the other: two bands would blur
            band = ax.fill_between(c["level_pct"], c[column] - se, c[column] + se,
                                   color=color, alpha=0.13, linewidth=0)  # fmt: skip
            band.set_gid(f"{method}_se")
        else:
            bars = ax.errorbar(c["level_pct"], c[column], yerr=se, fmt="none",
                               ecolor=color, elinewidth=1.1, capsize=2.5, alpha=0.8)  # fmt: skip
            bars.lines[2][0].set_gid(f"{method}_se")
        ax.plot(c["level_pct"], c[column], "-o", color=color, linewidth=1.8,
                markersize=4.5, gid=method)  # fmt: skip
    ax.set_ylim(bottom - 0.15 * span, top + 0.25 * span)  # room for the labels
    label_reference(ax, reference, f"Paper: ξ = {reference:.2f}")
    ax.set_title(title, fontsize=10.5)
    ax.set_ylabel("Tail index ξ\n(higher = fatter tail)")
    style_axis(ax)


def plot_rate_panel(ax: plt.Axes, grid: pd.DataFrame, side: str) -> None:
    """
    Expected moves beyond 10% per year (Table 1's quantity) against the truncation
    level, per method, on a log scale. Rates below RATE_FLOOR, including 0 for a
    bounded tail (xi < 0), are drawn as triangles at the floor (see the legend).

    Inputs:
        ax (plt.Axes): the panel
        grid (pd.DataFrame): the output of sensitivity_grid
        side (str): "left" (down moves) or "right" (up moves)

    Returns (None): draws on the panel in place.
    """
    column = f"intensity_{side}_10"
    reference = PAPER_INTENSITY_10[side]
    top = reference
    for method in METHODS:
        cells = baseline_cells(grid, method).dropna(subset=[column])
        color = METHOD_COLORS[method]
        above = (cells[column] >= RATE_FLOOR).tolist()
        ax.plot(cells["level_pct"], cells[column].clip(lower=RATE_FLOOR), "-o",
                color=color, linewidth=1.5, markersize=4, markevery=above,
                gid=method)  # fmt: skip
        below = cells[[not a for a in above]]
        ax.scatter(below["level_pct"], [RATE_FLOOR] * len(below), marker="v", s=36,
                   color=color, zorder=3, clip_on=False)  # fmt: skip
        top = max(top, cells[column].max())
    ax.set_yscale("log")
    ax.set_ylim(RATE_FLOOR / 4, top * 300)
    label_reference(ax, reference, f"Paper: {reference:g} per year")
    noun = "falls" if side == "left" else "rises"
    ax.set_title(f"Expected {noun} of more than 10% per year", fontsize=9.5)
    ax.set_ylabel("Per year (log)")
    style_axis(ax)


def plot_count_panel(ax: plt.Axes, grid: pd.DataFrame, side: str) -> None:
    """
    The number of moves in one tail at each truncation level, per method, on a
    log scale; below MIN_FIT no fit is made, below MIN_RELIABLE the fit is noisy.

    Inputs:
        ax (plt.Axes): the panel
        grid (pd.DataFrame): the output of sensitivity_grid
        side (str): "left" (down moves) or "right" (up moves)

    Returns (None): draws on the panel in place.
    """
    for method in METHODS:
        cells = baseline_cells(grid, method)
        ax.plot(cells["level_pct"], cells[f"n_{side}"], "-o",
                color=METHOD_COLORS[method], linewidth=1.5, markersize=3.5,
                gid=method)  # fmt: skip
    ax.set_yscale("log")
    bottom = min(ax.get_ylim()[0], MIN_FIT / 2)
    ax.axhspan(bottom, MIN_FIT, color=GRID_COLOR, alpha=0.6, linewidth=0)
    ax.set_ylim(bottom=bottom)
    ax.axhline(MIN_RELIABLE, color=TEXT_SECONDARY, linestyle="--", linewidth=0.8)
    ax.annotate(f"{MIN_RELIABLE} moves", (0, MIN_RELIABLE),
                xycoords=("axes fraction", "data"), xytext=(2, 1),
                textcoords="offset points", ha="left", va="bottom", fontsize=7.5,
                color=TEXT_SECONDARY)  # fmt: skip
    ax.annotate(f"under {MIN_FIT}: not fitted", (0, MIN_FIT),
                xycoords=("axes fraction", "data"), xytext=(2, -2),
                textcoords="offset points", ha="left", va="top", fontsize=7.5,
                color=TEXT_SECONDARY)  # fmt: skip
    ax.axvline(100 * PAPER_MOVE, color=TEXT_SECONDARY, linestyle=":", linewidth=1)
    ax.set_ylabel("Moves fitted (log)")
    ax.set_xlabel(CUTOFF_AXIS)
    style_axis(ax)


def plot_sensitivity(grid: pd.DataFrame) -> plt.Figure:
    """
    The P tail estimates against the truncation level, for the first window.

    Per tail (columns): xi by the paper's method (+-2 standard error band) and
    by our jump-conditioned variant (+-2 standard error bars); the yearly rate of
    moves beyond 10%
    they imply (Table 1's quantity); and the number of moves each fit uses, which
    falls as the cutoff rises and explains why the estimates get noisy.

    Inputs:
        grid (pd.DataFrame): the output of sensitivity_grid

    Returns (plt.Figure): 3 x 2 panels (xi; rate beyond 10%; move counts) x
    (down; up moves).
    """
    fig, axes = plt.subplots(3, 2, figsize=(10, 9.4), sharex=True,
                             gridspec_kw={"height_ratios": [2.2, 1.7, 1]})  # fmt: skip
    for col, (side, name) in enumerate(TAILS):
        plot_xi_panel(axes[0, col], grid, side, name)
        plot_rate_panel(axes[1, col], grid, side)
        plot_count_panel(axes[2, col], grid, side)
    fig.suptitle(f"P tail estimates by cutoff, {grid['window'].iloc[0]}", fontsize=12)
    handles = [
        Line2D([], [], color=METHOD_COLORS[m], marker="o", markersize=4.5,
               linewidth=1.8, label=METHOD_LABELS[m])
        for m in METHODS
    ] + [
        Patch(color=METHOD_COLORS["paper"], alpha=0.25,
              label="Paper's method: ±2 standard errors of ξ"),
        Line2D([], [], color=METHOD_COLORS["jump_conditioned"], marker="|",
               markersize=11, linestyle="",
               label="Jump-conditioned: ±2 standard errors of ξ"),
        Line2D([], [], color=TEXT_SECONDARY, marker="v", linestyle="",
               label=FLOOR_LABEL),
        Line2D([], [], color=TEXT_SECONDARY, linestyle=PAPER_VALUE_STYLE,
               label=PAPER_VALUE_LABEL),
        Line2D([], [], color=TEXT_SECONDARY, linestyle=":", label=PAPER_CUTOFF_LABEL),
    ]  # fmt: skip
    fig.legend(handles=handles, loc="lower center", ncol=2, frameon=False, fontsize=8.5)
    fig.tight_layout(rect=(0, 0.08, 1, 1))
    return fig


def at_paper_cutoff(grid: pd.DataFrame, method: str) -> pd.DataFrame:
    """
    Every window's cell at the paper's 0.6% cutoff for one method, in window order.

    Inputs:
        grid (pd.DataFrame): the output of sensitivity_grid
        method (str): "paper" or "jump_conditioned"

    Returns (pd.DataFrame): one grid row per window, with row (its position, 0 = first).
    """
    windows = list(dict.fromkeys(grid["window"]))
    cells = grid[np.isclose(grid["move"], PAPER_MOVE) & (grid["method"] == method)]
    cells = cells.set_index("window").loc[windows].reset_index()
    cells["row"] = np.arange(len(cells))
    return cells


# Vertical offset of each method's point within a window's row.
METHOD_OFFSETS = {"paper": -0.14, "jump_conditioned": 0.14}


def plot_window_panel(ax: plt.Axes, grid: pd.DataFrame, column: str,
                      reference: float, reference_text: str) -> None:  # fmt: skip
    """
    One estimate at the paper's 0.6% cutoff, one row per window, per method. xi
    gets +-2 standard error bars; a rate is drawn on a log scale, with rates below
    RATE_FLOOR (0 for a bounded tail) as triangles at the floor. A window with
    too few moves to fit says so.

    Inputs:
        ax (plt.Axes): the panel
        grid (pd.DataFrame): the output of sensitivity_grid
        column (str): xi_left, xi_right, intensity_left_10 or intensity_right_10
        reference (float): the paper's value
        reference_text (str): its label

    Returns (None): draws on the panel in place.
    """
    is_rate = column.startswith("intensity")
    for method in METHODS:
        cells = at_paper_cutoff(grid, method)
        fitted = cells.dropna(subset=[column])
        y, color = fitted["row"] + METHOD_OFFSETS[method], METHOD_COLORS[method]
        x = fitted[column].clip(lower=RATE_FLOOR) if is_rate else fitted[column]
        if is_rate:
            above = (fitted[column] >= RATE_FLOOR).tolist()
            ax.plot(x, y, "o", color=color, markersize=5.5, markevery=above, gid=method)
            below = [not a for a in above]
            ax.scatter(x[below], y[below], marker="<", s=40, color=color, zorder=3)
        else:
            bars = ax.errorbar(x, y, xerr=2 * fitted[f"se_{column}"], fmt="none",
                               ecolor=color, elinewidth=1.3, capsize=3)  # fmt: skip
            bars.lines[2][0].set_gid(f"{method}_se")
            ax.plot(x, y, "o", color=color, markersize=5.5, gid=method)
    cells = at_paper_cutoff(grid, "paper")
    if not is_rate:
        for row in cells.loc[cells[column].isna(), "row"]:
            ax.annotate("too few moves to fit", (0.02, row), xycoords=("axes fraction", "data"),
                        va="center", fontsize=8, color=TEXT_SECONDARY)  # fmt: skip
    ax.axvline(
        reference, color=TEXT_SECONDARY, linestyle=PAPER_VALUE_STYLE, linewidth=1
    )
    ax.annotate(reference_text, (reference, 1), xycoords=("data", "axes fraction"),
                xytext=(3, -3), textcoords="offset points", ha="left", va="top",
                fontsize=8, bbox=LABEL_BOX, color=TEXT_SECONDARY)  # fmt: skip
    if is_rate:
        ax.set_xscale("log")
    ax.set_yticks(cells["row"], cells["window"])
    ax.set_ylim(len(cells) - 0.5, -0.8)  # first window on top; room for the label
    style_axis(ax)


def plot_by_window(grid: pd.DataFrame) -> plt.Figure:
    """
    The P tail estimates by window at the paper's 0.6% cutoff: xi (+-2 standard
    errors) and the yearly rate of moves beyond 10%, per tail and method.

    Inputs:
        grid (pd.DataFrame): the output of sensitivity_grid

    Returns (plt.Figure): 2 x 2 panels (xi; rate beyond 10%) x (down; up moves).
    """
    fig, axes = plt.subplots(2, 2, figsize=(10, 7.2), sharey=True)
    noun = {"left": "falls", "right": "rises"}
    for col, (side, name) in enumerate(TAILS):
        xi = PAPER_TAILS[side]["xi"]
        rate = PAPER_INTENSITY_10[side]
        plot_window_panel(axes[0, col], grid, f"xi_{side}", xi, f"Paper: ξ = {xi:.2f}")
        plot_window_panel(axes[1, col], grid, f"intensity_{side}_10", rate,
                          f"Paper: {rate:g}")  # fmt: skip
        axes[0, col].set_title(
            f"{name}: tail index ξ (higher = fatter tail)", fontsize=10
        )
        axes[1, col].set_title(f"Expected {noun[side]} of more than 10% per year (log)",
                               fontsize=10)  # fmt: skip
    fig.suptitle("P tail estimates by window, at the paper's 0.6% cutoff", fontsize=12)
    handles = [
        Line2D([], [], color=METHOD_COLORS[m], marker="o", markersize=5.5,
               linestyle="", label=METHOD_LABELS[m])
        for m in METHODS
    ] + [
        Line2D([], [], color=TEXT_SECONDARY, marker="|", markersize=11, linestyle="",
               label="±2 standard errors of ξ"),
        Line2D([], [], color=TEXT_SECONDARY, marker="<", linestyle="",
               label=FLOOR_LABEL),
        Line2D([], [], color=TEXT_SECONDARY, linestyle=PAPER_VALUE_STYLE,
               label=PAPER_VALUE_LABEL),
    ]  # fmt: skip
    fig.legend(handles=handles, loc="lower center", ncol=2, frameon=False, fontsize=8.5)
    fig.tight_layout(rect=(0, 0.1, 1, 1))
    return fig


def axis_suffix(row: int, col: int) -> str:
    """
    The suffix plotly gives a 2-column subplot's axes: "" for the first panel, then
    "2", "3", ... row by row.

    Inputs:
        row (int): the panel's row, from 1
        col (int): the panel's column, from 1

    Returns (str): e.g. "" for (1, 1) and "4" for (2, 2).
    """
    index = 2 * (row - 1) + col
    return "" if index == 1 else str(index)


def add_reference_html(fig: go.Figure, row: int, col: int, value: float, text: str,
                       log: bool) -> None:  # fmt: skip
    """
    The paper's value (dash-dot) and 0.6% cutoff (dotted) in one plotly panel,
    each labelled just right of the cutoff. On a log axis plotly.js takes shapes
    in data units but annotations in log10 units.

    Inputs:
        fig (go.Figure): the figure
        row (int): the panel's row, from 1
        col (int): the panel's column, from 1
        value (float): the paper's value in this panel
        text (str): the label of the paper's value
        log (bool): whether the panel's y axis is on a log scale

    Returns (None): adds the lines and labels in place.
    """
    axis = axis_suffix(row, col)
    font = {"color": TEXT_SECONDARY, "size": 11}
    fig.add_hline(y=value, row=row, col=col,
                  line={"color": TEXT_SECONDARY, "dash": "dashdot", "width": 1})  # fmt: skip
    fig.add_annotation(x=100 * PAPER_MOVE, xref=f"x{axis}", xanchor="left",
                       y=np.log10(value) if log else value, yref=f"y{axis}",
                       yanchor="bottom", text=text, showarrow=False, font=font,
                       bgcolor="rgba(255,255,255,0.85)")  # fmt: skip
    fig.add_annotation(x=100 * PAPER_MOVE, xref=f"x{axis}", xanchor="left",
                       y=1, yref=f"y{axis} domain", yanchor="top",
                       text=PAPER_CUTOFF_LABEL, showarrow=False, font=font)  # fmt: skip


def plot_sensitivity_html(grid: pd.DataFrame) -> go.Figure:
    """
    Interactive version for the ChartBook site; hover gives each point's value,
    standard error and move count.

    Inputs:
        grid (pd.DataFrame): the output of sensitivity_grid

    Returns (go.Figure): 3 x 2 panels, as in plot_sensitivity.
    """
    noun = {"left": "falls", "right": "rises"}
    titles = [name for _, name in TAILS] + [
        f"Expected {noun[side]} of more than 10% per year" for side, _ in TAILS
    ] + ["", ""]  # fmt: skip
    fig = make_subplots(rows=3, cols=2, shared_xaxes=True, vertical_spacing=0.07,
                        row_heights=[0.44, 0.34, 0.22], subplot_titles=titles)  # fmt: skip
    for col, (side, _) in enumerate(TAILS, start=1):
        column, rate = f"xi_{side}", f"intensity_{side}_10"
        paper = baseline_cells(grid, "paper").dropna(subset=[column])
        low_band = paper[column] - 2 * paper[f"se_{column}"]
        high_band = paper[column] + 2 * paper[f"se_{column}"]
        fig.add_trace(
            go.Scatter(x=pd.concat([paper["level_pct"], paper["level_pct"][::-1]]),
                       y=pd.concat([high_band, low_band[::-1]]), fill="toself",
                       fillcolor="rgba(37,125,224,0.13)", line={"width": 0},
                       hoverinfo="skip", meta="band",
                       name="Paper's method: ±2 standard errors of ξ",
                       legendgroup="band", showlegend=col == 1),
            row=1, col=col,
        )  # fmt: skip
        rate_top, counts = PAPER_INTENSITY_10[side], []
        for method in METHODS:
            color = METHOD_COLORS[method]
            cells = baseline_cells(grid, method)
            fitted = cells.dropna(subset=[column])
            se = 2 * fitted[f"se_{column}"]
            bars = None
            if method != "paper":  # error bars for the variant: two bands would blur
                bars = {"type": "data", "array": se, "color": color, "thickness": 1.2,
                        "width": 3}  # fmt: skip
            fig.add_trace(
                go.Scatter(
                    x=fitted["level_pct"], y=fitted[column], mode="lines+markers",
                    name=METHOD_LABELS[method], legendgroup=method,
                    showlegend=col == 1, line={"color": color}, error_y=bars,
                    customdata=fitted[[f"n_{side}", f"se_{column}"]].to_numpy(),
                    hovertemplate="Cutoff %{x:.1f}%: ξ = %{y:.2f} (s.e. "
                    "%{customdata[1]:.2f}), %{customdata[0]} moves<extra></extra>",
                    meta="data",
                ),
                row=1, col=col,
            )  # fmt: skip
            rated = cells.dropna(subset=[rate])
            below = rated[rate] < RATE_FLOOR
            fig.add_trace(
                go.Scatter(
                    x=rated["level_pct"], y=rated[rate].clip(lower=RATE_FLOOR),
                    mode="lines+markers", name=METHOD_LABELS[method],
                    legendgroup=method, showlegend=False, line={"color": color},
                    marker={"symbol": np.where(below, "triangle-down", "circle"),
                            "size": np.where(below, 10, 6)},
                    customdata=rated[rate],
                    hovertemplate="Cutoff %{x:.1f}%: %{customdata:.3g} per year"
                    "<extra></extra>",
                    meta="data",
                ),
                row=2, col=col,
            )  # fmt: skip
            fig.add_trace(
                go.Scatter(
                    x=cells["level_pct"], y=cells[f"n_{side}"], mode="lines+markers",
                    name=METHOD_LABELS[method], legendgroup=method, showlegend=False,
                    line={"color": color},
                    hovertemplate="Cutoff %{x:.1f}%: %{y} moves<extra></extra>",
                    meta="data",
                ),
                row=3, col=col,
            )  # fmt: skip
            rate_top = max(rate_top, rated[rate].max())
            counts.append(cells[f"n_{side}"])
        # xi: the range follows the estimates (room above for the labels); the
        # widest bands and bars (few moves) run off the panel
        reference = PAPER_TAILS[side]["xi"]
        values = pd.concat([baseline_cells(grid, m)[column] for m in METHODS])
        values = values.dropna()
        bottom = min(values.min(), reference)
        top = max(values.max(), reference)
        span = top - bottom
        fig.update_yaxes(range=[bottom - 0.15 * span, top + 0.25 * span],
                         title_text="Tail index ξ", row=1, col=col)  # fmt: skip
        add_reference_html(fig, 1, col, reference, f"Paper: ξ = {reference:.2f}",
                           log=False)  # fmt: skip
        fig.update_yaxes(type="log", title_text="Per year (log)", row=2, col=col,
                         exponentformat="power", dtick=2,
                         range=[np.log10(RATE_FLOOR / 4), np.log10(rate_top * 300)])  # fmt: skip
        add_reference_html(fig, 2, col, PAPER_INTENSITY_10[side],
                           f"Paper: {PAPER_INTENSITY_10[side]:g} per year", log=True)  # fmt: skip
        # counts: shapes in data units, annotations in log10 units (log axis)
        count_max = pd.concat(counts).max()
        fig.update_yaxes(type="log", title_text="Moves fitted (log)", row=3, col=col,
                         exponentformat="power", dtick=1,
                         range=[np.log10(MIN_FIT / 2), np.log10(1.5 * count_max)])  # fmt: skip
        fig.add_hrect(y0=MIN_FIT / 2, y1=MIN_FIT, row=3, col=col,
                      fillcolor="#bbbbbb", opacity=0.3, line_width=0)  # fmt: skip
        fig.add_hline(y=MIN_RELIABLE, row=3, col=col,
                      line={"color": TEXT_SECONDARY, "dash": "dash", "width": 1.2})  # fmt: skip
        axis = axis_suffix(3, col)
        for text, y, anchor in [(f"{MIN_RELIABLE} moves", MIN_RELIABLE, "bottom"),
                                (f"under {MIN_FIT}: not fitted", MIN_FIT, "top")]:  # fmt: skip
            fig.add_annotation(x=0, xref=f"x{axis} domain", y=np.log10(y),
                               yref=f"y{axis}", text=text, showarrow=False,
                               xanchor="left", yanchor=anchor,
                               font={"color": TEXT_SECONDARY, "size": 10})  # fmt: skip
        for row in (1, 2, 3):
            fig.add_vline(x=100 * PAPER_MOVE, row=row, col=col,
                          line={"color": TEXT_SECONDARY, "dash": "dot", "width": 1})  # fmt: skip
        fig.update_xaxes(title_text=CUTOFF_AXIS, row=3, col=col)
    floor_label = FLOOR_LABEL.replace("10⁻⁸", "10<sup>−8</sup>")  # HTML fonts
    legend_only = [
        (
            "Jump-conditioned: ±2 standard errors of ξ",
            "markers",
            None,
            {
                "symbol": "line-ns-open",
                "size": 12,
                "color": METHOD_COLORS["jump_conditioned"],
            },
        ),
        (PAPER_VALUE_LABEL, "lines", {"dash": "dashdot"}, None),
        (PAPER_CUTOFF_LABEL, "lines", {"dash": "dot"}, None),
        (floor_label, "markers", None, {"symbol": "triangle-down", "size": 10}),
    ]
    for name, mode, line, marker in legend_only:
        fig.add_trace(
            go.Scatter(x=[None], y=[None], mode=mode, name=name, meta="reference",
                       line={"color": TEXT_SECONDARY, "width": 1, **(line or {})},
                       marker={"color": TEXT_SECONDARY, **(marker or {})}),
            row=1, col=1,
        )  # fmt: skip
    fig.update_layout(
        template="plotly_white",
        title=f"P tail estimates by cutoff, {grid['window'].iloc[0]}",
        legend={"orientation": "h", "yanchor": "top", "y": -0.08, "x": 0},
        margin={"t": 80, "b": 140},
        height=950,
    )
    return fig


def plot_by_window_html(grid: pd.DataFrame) -> go.Figure:
    """
    Interactive version of plot_by_window for the ChartBook site; hover gives each
    point's value, standard error and move count. As in the static figure, each
    window is a row (first on top) with the two methods side by side in it, and
    the paper's values are in the panel titles.

    Inputs:
        grid (pd.DataFrame): the output of sensitivity_grid

    Returns (go.Figure): 2 x 2 panels, as in plot_by_window.
    """
    noun = {"left": "falls", "right": "rises"}
    paper_xi = {side: PAPER_TAILS[side]["xi"] for side, _ in TAILS}
    titles = [
        f"{name}: tail index ξ (paper {paper_xi[side]:.2f})" for side, name in TAILS
    ] + [
        f"{noun[side].capitalize()} beyond 10% per year (paper {PAPER_INTENSITY_10[side]:g})"
        for side, _ in TAILS
    ]
    fig = make_subplots(rows=2, cols=2, shared_yaxes=True, vertical_spacing=0.14,
                        horizontal_spacing=0.06, subplot_titles=titles)  # fmt: skip
    windows = at_paper_cutoff(grid, "paper")["window"].tolist()
    font = {"color": TEXT_SECONDARY, "size": 11}
    for col, (side, _) in enumerate(TAILS, start=1):
        for row, column in enumerate([f"xi_{side}", f"intensity_{side}_10"], start=1):
            is_rate, axis = row == 2, axis_suffix(row, col)
            reference = PAPER_INTENSITY_10[side] if is_rate else paper_xi[side]
            shown = [reference]
            for method in METHODS:
                cells = at_paper_cutoff(grid, method)
                raw = cells[column]
                values = raw.clip(lower=RATE_FLOOR) if is_rate else raw
                shown += values.dropna().tolist()
                below = (raw < RATE_FLOOR) & is_rate  # triangles only for rates
                se = None if is_rate else {"type": "data", "array": 2 * cells[f"se_{column}"],
                                          "color": METHOD_COLORS[method], "thickness": 1.3}  # fmt: skip
                hover = (
                    "%{text}: %{customdata[2]:.3g}"
                    + ("" if is_rate else " (s.e. %{customdata[1]:.3f})")
                    + ", %{customdata[0]} moves<extra></extra>"
                )
                fig.add_trace(
                    go.Scatter(
                        x=[None if pd.isna(v) else v for v in values],
                        y=cells["row"] + METHOD_OFFSETS[method], text=cells["window"],
                        mode="markers", error_x=se, name=METHOD_LABELS[method],
                        legendgroup=method, showlegend=row == 1 and col == 1,
                        meta="data", cliponaxis=False,
                        marker={"color": METHOD_COLORS[method], "size": 9,
                                "symbol": ["triangle-left" if b else "circle" for b in below]},
                        customdata=np.column_stack([
                            cells[f"n_{side}"],
                            cells[f"se_{column}"] if not is_rate else raw * np.nan,
                            raw,
                        ]),
                        hovertemplate=hover,
                    ),
                    row=row, col=col,
                )  # fmt: skip
            fig.add_vline(x=reference, row=row, col=col,
                          line={"color": TEXT_SECONDARY, "dash": "dashdot", "width": 1})  # fmt: skip
            if is_rate:
                fig.update_xaxes(type="log", exponentformat="power", dtick=2, row=row, col=col,
                                 range=[np.log10(min(shown)) - 0.5, np.log10(max(shown)) + 0.5])  # fmt: skip
            else:
                empty = at_paper_cutoff(grid, "paper")
                for r in empty.loc[empty[column].isna(), "row"]:
                    fig.add_annotation(x=0.02, xref=f"x{axis} domain", xanchor="left",
                                       y=r, yref=f"y{axis}", text="too few moves to fit",
                                       showarrow=False, font=font)  # fmt: skip
    fig.update_yaxes(autorange="reversed", tickvals=list(range(len(windows))),
                     ticktext=windows, showgrid=False, zeroline=False)  # fmt: skip
    legend_only = [
        ("±2 standard errors of ξ", "markers", None, {"symbol": "line-ns-open", "size": 12}),
        (PAPER_VALUE_LABEL, "lines", {"dash": "dashdot"}, None),
        (FLOOR_LABEL.replace("10⁻⁸", "10<sup>−8</sup>"), "markers", None,
         {"symbol": "triangle-left", "size": 10}),
    ]  # fmt: skip
    for name, mode, line, marker in legend_only:
        fig.add_trace(
            go.Scatter(x=[None], y=[None], mode=mode, name=name, meta="reference",
                       line={"color": TEXT_SECONDARY, "width": 1, **(line or {})},
                       marker={"color": TEXT_SECONDARY, **(marker or {})}),
            row=1, col=1,
        )  # fmt: skip
    fig.update_layout(
        template="plotly_white",
        title="P tail estimates by window, at the paper's 0.6% cutoff",
        legend={"orientation": "h", "yanchor": "top", "y": -0.1, "x": 0},
        margin={"t": 90, "b": 140},
        height=720,
    )
    return fig


if __name__ == "__main__":
    from realized_measures import load_full_p_panel

    panel = load_full_p_panel()
    grid = sensitivity_grid(panel.daily, panel.increments, WINDOWS)
    grid.to_parquet(SENSITIVITY_PATH, index=False)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    grid.to_csv(OUTPUT_DIR / f"{FIGURE_STEM}.csv", index=False)
    full = grid[grid["window"] == FULL_WINDOW]
    figures = {
        FIGURE_STEM: (plot_sensitivity(grid), plot_sensitivity_html(grid)),
        f"{FIGURE_STEM}_full": (plot_sensitivity(full), plot_sensitivity_html(full)),
        "p_tail_by_window": (plot_by_window(grid), plot_by_window_html(grid)),
    }
    for stem, (static, interactive) in figures.items():
        save_figure(static, stem)
        interactive.write_html(OUTPUT_DIR / f"{stem}.html", include_plotlyjs=True)
    columns = ["window", "move", "method", "n_left", "n_right", "xi_left", "xi_right"]
    print(grid[columns].round(3).to_string(index=False))
