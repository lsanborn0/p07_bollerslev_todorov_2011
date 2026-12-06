"""
Summary and data-validation exhibits for the P panel (SPY 5-minute realized measures).

What each exhibit shows:
- ``p_panel_summary``: by year and for the whole sample, the coverage of the
  panel (trading days, early closes, filled bars, trades per day) and its
  realized measures (volatility, jump share of RV, overnight share, jump counts).
- ``p_panel_coverage``: trades per day and increments per day over the sample,
  with early closes and filled bars marked.
- ``large_move_validation``: our count of 5-minute moves larger than the paper's
  0.6% cutoff against the instructor's independent count, and how many of those
  moves our jump threshold alpha_{t,i} flags as jumps. The paper (p. 2201) takes
  0.6% to exceed every alpha_{t,i}; in the crisis it does not, which matters for
  the P tail estimation (task #5).
- ``monthly_large_moves``: the same split month by month.

The pass/fail checks (with tolerances fixed in advance) are in
``test_validation_p_panel.py``; this module makes the tables and figures that show
what those checks found.

Outputs, in ``_output/``: p_panel_summary.{csv,tex}, p_panel_coverage.{png,pdf},
large_moves_06pct.{csv,tex}, large_moves_06pct_monthly.{csv,png,pdf} and
p_panel_validation_macros.tex (LaTeX macros for the report to quote).
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # no display needed; lets doit and CI run headless
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from settings import config

OUTPUT_DIR = Path(config("OUTPUT_DIR"))

TAIL_CUTOFF = 0.006  # the paper's 0.6% truncation level (Table A.I)
TRADING_DAYS_PER_YEAR = 252
# The instructor's independent counts of |r| > 0.6% (email, Dec 2 2026), by window.
LARGE_MOVE_PERIODS = pd.DataFrame(
    {
        "period": ["Sep 2003 – Jun 2007", "Jul 2007 – Dec 2008"],
        "start": pd.to_datetime(["2003-09-10", "2007-07-01"]),
        "end": pd.to_datetime(["2007-06-30", "2008-12-31"]),
        "instructor": [4, 548],
        "macro": ["PPre", "PCrisis"],
    }
)

OURS_COLOR = "#257de0"  # palette validated for Figure 6 (dataviz skill)
SECOND_COLOR = "#f47230"
TEXT_SECONDARY = "#666666"
GRID_COLOR = "#e5e5e5"


def p_panel_summary(daily: pd.DataFrame) -> pd.DataFrame:
    """
    Coverage and realized measures of the P panel, by year and for the whole sample.

    Inputs:
        daily (pd.DataFrame): the daily_realized table

    Returns (pd.DataFrame): one row per year plus "All": period, days,
    early_closes, filled_bars, trades_per_day (median), rv_vol_pct (annualized
    volatility from mean RV, in percent), jump_share ((RJV + LJV) / RV),
    overnight_share (E[r_on^2] / (E[r_on^2] + E[RV]) over days with an overnight
    return), jumps_pos, jumps_neg.
    """
    groups = [(str(y), g) for y, g in daily.groupby(daily["date"].dt.year)]
    rows = [summary_row(label, g) for label, g in groups + [("All", daily)]]
    return pd.DataFrame(rows)


def summary_row(label: str, days: pd.DataFrame) -> dict:
    """
    One row of the P-panel summary.

    Inputs:
        label (str): the period's label
        days (pd.DataFrame): its rows of the daily_realized table

    Returns (dict): the summary statistics of p_panel_summary.
    """
    on = days.dropna(subset=["r_on_sq"])
    return {
        "period": label,
        "days": len(days),
        "early_closes": int(days["early_close"].sum()),
        "filled_bars": int(days["n_filled_bars"].sum()),
        "trades_per_day": days["n_trades"].median(),
        "rv_vol_pct": 100 * np.sqrt(TRADING_DAYS_PER_YEAR * days["rv"].mean()),
        "jump_share": (days["rjv"] + days["ljv"]).sum() / days["rv"].sum(),
        "overnight_share": on["r_on_sq"].mean()
        / (on["r_on_sq"].mean() + on["rv"].mean()),
        "jumps_pos": int(days["n_jump_pos"].sum()),
        "jumps_neg": int(days["n_jump_neg"].sum()),
    }


def large_move_validation(increments: pd.DataFrame) -> pd.DataFrame:
    """
    Our 0.6% large-move counts against the instructor's, with the jump threshold.

    Inputs:
        increments (pd.DataFrame): the increments table

    Returns (pd.DataFrame): one row per window of LARGE_MOVE_PERIODS: period,
    ours, instructor, above_alpha (large moves with |r| > alpha_{t,i}),
    share_above_alpha, max_alpha_pct (largest threshold in the window, percent),
    share_alpha_above_cutoff (increments whose threshold exceeds 0.6%), macro.
    """
    rows = []
    for p in LARGE_MOVE_PERIODS.itertuples():
        window = increments[increments["date"].between(p.start, p.end)]
        large = window[window["r"].abs() > TAIL_CUTOFF]
        above = int((large["r"].abs() > large["alpha"]).sum())
        rows.append(
            {
                "period": p.period,
                "ours": len(large),
                "instructor": p.instructor,
                "above_alpha": above,
                "share_above_alpha": above / len(large) if len(large) else np.nan,
                "max_alpha_pct": 100 * window["alpha"].max(),
                "share_alpha_above_cutoff": (window["alpha"] > TAIL_CUTOFF).mean(),
                "macro": p.macro,
            }
        )
    return pd.DataFrame(rows)


def monthly_large_moves(increments: pd.DataFrame) -> pd.DataFrame:
    """
    Monthly counts of 0.6% moves, split by whether they exceed the jump threshold.

    Inputs:
        increments (pd.DataFrame): the increments table

    Returns (pd.DataFrame): month (first day), above_alpha, below_alpha; every
    month from the first to the last increment, zero where there was no large move.
    """
    large = increments[increments["r"].abs() > TAIL_CUTOFF]
    month = large["date"].dt.to_period("M").dt.to_timestamp()
    above = large["r"].abs() > large["alpha"]
    counts = (
        pd.DataFrame({"month": month, "above_alpha": above, "below_alpha": ~above})
        .groupby("month")
        .sum()
    )
    first, last = (increments["date"].min(), increments["date"].max())
    months = pd.period_range(first, last, freq="M").to_timestamp()
    counts = counts.reindex(months, fill_value=0).astype(int)
    return counts.rename_axis("month").reset_index()


def percent(share: float, decimals: int = 0) -> str:
    """
    A share as a percentage string, or "n/a" when it is undefined.

    Inputs:
        share (float): the share, NaN when undefined (no moves in the window)
        decimals (int): decimal places

    Returns (str): e.g. "21" or "n/a".
    """
    return "n/a" if pd.isna(share) else f"{100 * share:.{decimals}f}"


def latex_macros(validation: pd.DataFrame) -> str:
    """
    LaTeX macros holding the large-move findings, for the report to quote.

    Inputs:
        validation (pd.DataFrame): the output of large_move_validation

    Returns (str): one \\newcommand per statistic and window.
    """
    lines = ["% Generated by src/validate_p_panel.py; do not edit by hand."]
    for v in validation.itertuples():
        values = {
            "LargeMoves": f"{v.ours}",
            "LargeMovesInstructor": f"{v.instructor}",
            "AboveAlpha": f"{v.above_alpha}",
            "ShareAboveAlpha": percent(v.share_above_alpha),
            "MaxAlpha": f"{v.max_alpha_pct:.2f}",
            "AlphaAboveCutoff": percent(v.share_alpha_above_cutoff),
        }
        lines += [rf"\newcommand{{\{v.macro}{k}}}{{{x}}}" for k, x in values.items()]
    return "\n".join(lines) + "\n"


def summary_tex(summary: pd.DataFrame) -> str:
    """
    The P-panel summary as a LaTeX tabular (booktabs).

    Inputs:
        summary (pd.DataFrame): the output of p_panel_summary

    Returns (str): the tabular.
    """
    t = summary.copy()
    t["trades_per_day"] = t["trades_per_day"].map(lambda x: f"{x / 1000:,.0f}k")
    t["rv_vol_pct"] = t["rv_vol_pct"].map(lambda x: f"{x:.1f}")
    for c in ["jump_share", "overnight_share"]:
        t[c] = t[c].map(lambda x: f"{100 * x:.1f}")
    t = t.rename(
        columns={
            "period": "Year",
            "days": "Days",
            "early_closes": "Early closes",
            "filled_bars": "Filled bars",
            "trades_per_day": "Trades/day",
            "rv_vol_pct": "Vol. (\\%)",
            "jump_share": "Jump share (\\%)",
            "overnight_share": "Overnight (\\%)",
            "jumps_pos": "Jumps $+$",
            "jumps_neg": "Jumps $-$",
        }
    )
    return t.to_latex(index=False, column_format="l" + "r" * (t.shape[1] - 1))


def validation_tex(validation: pd.DataFrame) -> str:
    """
    The large-move validation as a LaTeX tabular (booktabs).

    Inputs:
        validation (pd.DataFrame): the output of large_move_validation

    Returns (str): the tabular.
    """
    t = pd.DataFrame(
        {
            "Window": validation["period"].str.replace("–", "--"),
            "Ours": validation["ours"],
            "Instructor": validation["instructor"],
            "Above $\\alpha_{t,i}$": validation["above_alpha"],
            "Share (\\%)": validation["share_above_alpha"].map(percent),
            "Max $\\alpha_{t,i}$ (\\%)": validation["max_alpha_pct"].map(
                "{:.2f}".format
            ),
            "$\\alpha_{t,i} > 0.6\\%$ (\\%)": validation[
                "share_alpha_above_cutoff"
            ].map(lambda x: percent(x, 1)),
        }
    )
    return t.to_latex(index=False, column_format="l" + "r" * (t.shape[1] - 1))


def style_axis(ax: plt.Axes) -> None:
    """
    Recessive axes: hairline y grid, no top or right spines.

    Inputs:
        ax (plt.Axes): the axis to style

    Returns (None): styles ax in place.
    """
    ax.grid(axis="y", color=GRID_COLOR, linewidth=0.6)
    ax.set_axisbelow(True)
    for side in ["top", "right"]:
        ax.spines[side].set_visible(False)
    ax.tick_params(colors=TEXT_SECONDARY)


def coverage_label(daily: pd.DataFrame) -> str:
    """
    Legend label for the increments-per-day line, with the early-close counts.

    Inputs:
        daily (pd.DataFrame): the daily_realized table

    Returns (str): e.g. "Increments per day (80; 44 on the 14 early closes)".
    """
    full = int(daily["n_increments"].max())
    early = daily[daily["early_close"]]
    if early.empty:
        return f"Increments per day ({full})"
    sizes = "/".join(str(n) for n in sorted(early["n_increments"].unique()))
    return f"Increments per day ({full}; {sizes} on the {len(early)} early closes)"


def plot_coverage(daily: pd.DataFrame) -> plt.Figure:
    """
    Coverage figure: trades per day, and increments per day with gaps marked.

    Inputs:
        daily (pd.DataFrame): the daily_realized table

    Returns (plt.Figure): two panels sharing the date axis.
    """
    trades = daily.set_index("date")["n_trades"]
    fig, (top, bottom) = plt.subplots(
        2, 1, figsize=(8, 5), sharex=True, height_ratios=[3, 2]
    )
    top.plot(trades.index, trades.to_numpy(), color=OURS_COLOR, linewidth=0.8)
    top.set_yscale("log")
    top.set_ylabel("SPY trades per day\n(log scale)")
    style_axis(top)

    bottom.plot(
        daily["date"], daily["n_increments"], color=OURS_COLOR, linewidth=0.8,
        label=coverage_label(daily),
    )  # fmt: skip
    filled = daily[daily["n_filled_bars"] > 0]
    bottom.scatter(
        filled["date"], filled["n_increments"], s=18, color=SECOND_COLOR, zorder=3,
        label=f"Days with a bar without trades ({len(filled)})",
    )  # fmt: skip
    bottom.set_ylabel("Increments per day")
    bottom.set_ylim(0, 90)
    bottom.legend(frameon=False, loc="lower left", fontsize=8)
    style_axis(bottom)
    fig.tight_layout()
    return fig


def plot_monthly_large_moves(monthly: pd.DataFrame) -> plt.Figure:
    """
    Monthly 0.6% moves, stacked by whether they exceed the jump threshold.

    Inputs:
        monthly (pd.DataFrame): the output of monthly_large_moves

    Returns (plt.Figure): a stacked monthly bar chart.
    """
    fig, ax = plt.subplots(figsize=(8, 3.6))
    width = 25  # days; leaves a gap between months
    ax.bar(
        monthly["month"], monthly["above_alpha"], width=width, align="edge",
        color=OURS_COLOR, edgecolor="white", linewidth=0.5,
        label=r"Above the jump threshold $\alpha_{t,i}$",
    )  # fmt: skip
    ax.bar(
        monthly["month"], monthly["below_alpha"], width=width, align="edge",
        bottom=monthly["above_alpha"], color=SECOND_COLOR, edgecolor="white",
        linewidth=0.5, label=r"Below $\alpha_{t,i}$ (treated as diffusive)",
    )  # fmt: skip
    split = LARGE_MOVE_PERIODS["start"].iloc[1]
    ax.axvline(split, color=TEXT_SECONDARY, linewidth=0.8, linestyle=":")
    ax.annotate(
        "Jul 2007", (split, 1), xycoords=("data", "axes fraction"),
        xytext=(-4, -4), textcoords="offset points", ha="right", va="top",
        fontsize=8, color=TEXT_SECONDARY,
    )  # fmt: skip
    before = monthly.loc[monthly["month"] < split, ["above_alpha", "below_alpha"]]
    ax.annotate(
        f"{int(before.to_numpy().sum())} moves before Jul 2007", (0.25, 0.04),
        xycoords="axes fraction", ha="center", fontsize=8, color=TEXT_SECONDARY,
    )  # fmt: skip
    ax.set_ylabel("5-minute moves larger than 0.6%")
    ax.legend(frameon=False, loc="upper left", fontsize=8)
    style_axis(ax)
    fig.tight_layout()
    return fig


def save_figure(fig: plt.Figure, stem: str) -> None:
    """
    Save a figure as png (for viewing) and pdf (for the report).

    Inputs:
        fig (plt.Figure): the figure
        stem (str): file name without extension, in OUTPUT_DIR

    Returns (None): writes the files and closes the figure.
    """
    fig.savefig(OUTPUT_DIR / f"{stem}.png", dpi=200)
    fig.savefig(OUTPUT_DIR / f"{stem}.pdf")
    plt.close(fig)


if __name__ == "__main__":
    from realized_measures import load_p_panel
    from samples import UPDATE, sample_from_argv

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    if sample_from_argv() == UPDATE:
        # Summary only: the 0.6% move counts are checked against the course staff's
        # 2003-2008 counts, and the coverage figure would mark nearly every day (the
        # 16:10-16:15 bars are empty after 2008; the full grid is in test_p_update.py).
        daily = load_p_panel(update=True).daily
        summary = p_panel_summary(daily)
        summary.to_csv(UPDATE.path(OUTPUT_DIR, "p_panel_summary", "csv"), index=False)
        UPDATE.path(OUTPUT_DIR, "p_panel_summary", "tex").write_text(
            summary_tex(summary)
        )
        print(summary.to_string(index=False))
        raise SystemExit

    panel = load_p_panel()

    summary = p_panel_summary(panel.daily)
    summary.to_csv(OUTPUT_DIR / "p_panel_summary.csv", index=False)
    (OUTPUT_DIR / "p_panel_summary.tex").write_text(summary_tex(summary))
    save_figure(plot_coverage(panel.daily), "p_panel_coverage")

    validation = large_move_validation(panel.increments)
    validation.drop(columns="macro").to_csv(
        OUTPUT_DIR / "large_moves_06pct.csv", index=False
    )
    (OUTPUT_DIR / "large_moves_06pct.tex").write_text(validation_tex(validation))
    (OUTPUT_DIR / "p_panel_validation_macros.tex").write_text(latex_macros(validation))

    monthly = monthly_large_moves(panel.increments)
    monthly.to_csv(OUTPUT_DIR / "large_moves_06pct_monthly.csv", index=False)
    save_figure(plot_monthly_large_moves(monthly), "large_moves_06pct_monthly")

    print(summary.to_string(index=False))
    print(validation.drop(columns="macro").to_string(index=False))
