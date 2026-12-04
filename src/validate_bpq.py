"""
Validate the P panel against Bollerslev, Patton and Quaedvlieg (2016) (BPQ).

BPQ publish daily realized measures for the S&P 500 index from 5-minute TAQ
returns (pull_bpq.py): realized variance RV, bipower variation BPV (a jump-robust
estimate of the continuous part) and the jump part RJ = max(RV - BPV, 0). We set
our SPY measures against them, day by day, over the P estimation window.

The two are built differently, so the comparison first aligns what it can:
- session: our day runs 09:35-16:15 ET (the paper's futures hours), 15 minutes
  past the cash close; BPQ's index day most likely ends at the 16:00 close. We
  drop each day's last three bars (16:05-16:15, or 13:05-13:15 after an early
  close), so ours cover 09:35-16:00;
- units: ours are decimal returns, BPQ's daily percent squared; ours are scaled by 1e4.

What remains different, and is the point of the check: SPY trades vs. the
index; our truncated CV (the paper's Section III.A) vs. their bipower BPV; and
their 09:30-09:35 return, which we do not have.

The pass/fail checks (tolerances fixed in advance) are in
``test_validation_bpq.py``; this module makes the comparison and its exhibit.

Outputs, in ``_output/``: validation_bpq.{csv,tex} (by year), validation_bpq.{png,pdf}
(day-by-day scatter) and validation_bpq_macros.tex.
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # no display needed; lets doit and CI run headless
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from estimate_p_tails import CV_UNITS
from realized_measures import P_ESTIMATION_END_DATE, P_ESTIMATION_START_DATE
from settings import config
from validate_p_panel import (
    GRID_COLOR,
    LARGE_MOVE_PERIODS,
    OURS_COLOR,
    SECOND_COLOR,
    TEXT_SECONDARY,
    save_figure,
)

OUTPUT_DIR = Path(config("OUTPUT_DIR"))
POST_CLOSE_BARS = 3  # 16:05, 16:10, 16:15 (or 13:05-13:15 after an early close)
WINDOW_START = pd.Timestamp(P_ESTIMATION_START_DATE)
WINDOW_END = pd.Timestamp(P_ESTIMATION_END_DATE)


def comparison_table(
    increments: pd.DataFrame,
    daily: pd.DataFrame,
    bpq: pd.DataFrame,
    start: pd.Timestamp = WINDOW_START,
    end: pd.Timestamp = WINDOW_END,
) -> pd.DataFrame:
    """
    Our daily RV and CV on 09:35-16:00 ET next to BPQ's RV, BPV and RJ, in daily %^2.

    Inputs:
        increments (pd.DataFrame): the P panel's increments (date, timestamp, r, alpha)
        daily (pd.DataFrame): the P panel's daily table (date, rv), for our full-day RV
        bpq (pd.DataFrame): BPQ's measures (date, rv, bpv, rj), as from pull_bpq
        start (pd.Timestamp): first day compared
        end (pd.Timestamp): last day compared

    Returns (pd.DataFrame): date, rv_ours, cv_ours, rv_ours_full_day, rv_bpq,
    bpv_bpq, rj_bpq; one row per day in both sources and in [start, end].
    """
    inc = increments.sort_values(["date", "timestamp"])
    bars_after = inc.groupby("date").cumcount(ascending=False)
    inc = inc[bars_after >= POST_CLOSE_BARS]
    squared = inc["r"] ** 2
    continuous = squared.where(squared <= inc["alpha"] ** 2, 0.0)  # as for CV
    ours = (
        pd.DataFrame({"date": inc["date"], "rv": squared, "cv": continuous})
        .groupby("date")
        .sum()
        .mul(CV_UNITS)
        .rename(columns={"rv": "rv_ours", "cv": "cv_ours"})
    )
    ours["rv_ours_full_day"] = daily.set_index("date")["rv"] * CV_UNITS
    theirs = bpq.set_index("date").rename(
        columns={"rv": "rv_bpq", "bpv": "bpv_bpq", "rj": "rj_bpq"}
    )
    table = ours.join(theirs, how="inner").reset_index()
    keep = (table["date"] >= start) & (table["date"] <= end)
    return table[keep].reset_index(drop=True)


def log_correlation(x: pd.Series, y: pd.Series) -> float:
    """
    Correlation of log(x) and log(y) over the days where both are positive.

    Inputs:
        x (pd.Series): first measure
        y (pd.Series): second measure

    Returns (float): the correlation.
    """
    keep = (x > 0) & (y > 0)
    return float(np.corrcoef(np.log(x[keep]), np.log(y[keep]))[0, 1])


def comparison_row(table: pd.DataFrame) -> dict:
    """
    Summary statistics of the comparison over a set of days.

    Inputs:
        table (pd.DataFrame): rows of the comparison table

    Returns (dict): days, rv_log_corr, rv_ratio (median ours / BPQ),
    cv_bpv_log_corr, jump_share_ours (1 - sum CV / sum RV) and jump_share_bpq
    (sum RJ / sum RV).
    """
    return {
        "days": len(table),
        "rv_log_corr": log_correlation(table["rv_ours"], table["rv_bpq"]),
        "rv_ratio": float((table["rv_ours"] / table["rv_bpq"]).median()),
        "cv_bpv_log_corr": log_correlation(table["cv_ours"], table["bpv_bpq"]),
        "jump_share_ours": 1 - table["cv_ours"].sum() / table["rv_ours"].sum(),
        "jump_share_bpq": table["rj_bpq"].sum() / table["rv_bpq"].sum(),
    }


def yearly_comparison(table: pd.DataFrame) -> pd.DataFrame:
    """
    The comparison's statistics for each calendar year and for the whole window.

    Inputs:
        table (pd.DataFrame): the output of comparison_table

    Returns (pd.DataFrame): period ("2003", ..., "All") and the columns of comparison_row.
    """
    rows = [
        {"period": str(year), **comparison_row(days)}
        for year, days in table.groupby(table["date"].dt.year)
    ]
    rows.append({"period": "All", **comparison_row(table)})
    return pd.DataFrame(rows)


def latex_macros(yearly: pd.DataFrame, table: pd.DataFrame, our_days: int) -> str:
    """
    LaTeX macros holding the comparison's findings, for the report to quote.

    Inputs:
        yearly (pd.DataFrame): the output of yearly_comparison
        table (pd.DataFrame): the output of comparison_table
        our_days (int): our trading days in the window (BPQ lacks some)

    Returns (str): one \\newcommand per line.
    """
    overall = yearly.set_index("period").loc["All"]
    by_year = yearly[yearly["period"] != "All"].set_index("period")
    weakest = by_year["cv_bpv_log_corr"].idxmin()
    post_close = (table["rv_ours_full_day"] / table["rv_ours"]).median() - 1
    values = {
        "Days": f"{overall['days']:.0f}",
        "DroppedDays": f"{our_days - overall['days']:.0f}",
        "RVCorr": f"{overall['rv_log_corr']:.3f}",
        "RVRatio": f"{overall['rv_ratio']:.2f}",
        "CVCorr": f"{overall['cv_bpv_log_corr']:.3f}",
        "CVCorrMin": f"{by_year.loc[weakest, 'cv_bpv_log_corr']:.2f}",
        "CVCorrMinYear": weakest,
        "JumpShareOurs": f"{100 * overall['jump_share_ours']:.0f}",
        "JumpShareBPQ": f"{100 * overall['jump_share_bpq']:.0f}",
        "PostCloseShare": f"{100 * post_close:.1f}",
    }
    lines = ["% Generated by src/validate_bpq.py; do not edit by hand."]
    lines += [rf"\newcommand{{\BPQ{k}}}{{{v}}}" for k, v in values.items()]
    return "\n".join(lines) + "\n"


def yearly_tex(yearly: pd.DataFrame) -> str:
    """
    The yearly comparison as a LaTeX tabular (booktabs).

    Inputs:
        yearly (pd.DataFrame): the output of yearly_comparison

    Returns (str): the tabular; the whole window's row is labelled by its years.
    """
    years = yearly.loc[yearly["period"] != "All", "period"]
    t = pd.DataFrame(
        {
            "Year": yearly["period"].replace(
                "All", f"{years.iloc[0]}--{years.iloc[-1]}"
            ),
            "Days": yearly["days"],
            r"$\rho(\log RV)$": yearly["rv_log_corr"].map("{:.3f}".format),
            "RV ratio": yearly["rv_ratio"].map("{:.2f}".format),
            r"$\rho(\log CV, \log BPV)$": yearly["cv_bpv_log_corr"].map(
                "{:.3f}".format
            ),
            r"Jumps, ours (\%)": yearly["jump_share_ours"].map(
                lambda x: f"{100 * x:.1f}"
            ),
            r"Jumps, BPQ (\%)": yearly["jump_share_bpq"].map(
                lambda x: f"{100 * x:.1f}"
            ),
        }
    )
    tex = t.to_latex(index=False, column_format="l" + "r" * (t.shape[1] - 1))
    last = tex.rfind(f"\n{t['Year'].iloc[-1]} &")
    return tex[:last] + "\n\\midrule" + tex[last:]  # rule above the whole window


def plot_comparison(table: pd.DataFrame, yearly: pd.DataFrame) -> plt.Figure:
    """
    Day-by-day scatter of our measures against BPQ's, on log scales.

    Left: our RV against BPQ's RV. Right: our truncated CV against BPQ's bipower
    BPV. Days from July 2007 on (the crisis) are colored apart; the dashed line is
    y = x, and each panel states the correlation of the logs.

    Inputs:
        table (pd.DataFrame): the output of comparison_table
        yearly (pd.DataFrame): the output of yearly_comparison

    Returns (plt.Figure): two panels.
    """
    overall = yearly.set_index("period").loc["All"]
    crisis = table["date"] >= LARGE_MOVE_PERIODS["start"].iloc[1]
    panels = [
        ("rv_bpq", "rv_ours", "BPQ RV", "Our RV", overall["rv_log_corr"]),
        ("bpv_bpq", "cv_ours", "BPQ BPV", "Our CV", overall["cv_bpv_log_corr"]),
    ]
    fig, axes = plt.subplots(1, 2, figsize=(8, 4))
    for ax, (x, y, x_label, y_label, rho) in zip(axes, panels):
        for days, color, label in [
            (~crisis, OURS_COLOR, "Sep 2003 – Jun 2007"),
            (crisis, SECOND_COLOR, "Jul 2007 – Dec 2008"),
        ]:
            ax.scatter(table.loc[days, x], table.loc[days, y], s=6, alpha=0.5,
                       color=color, linewidths=0, label=label)  # fmt: skip
        both = pd.concat([table[x], table[y]])
        limits = np.array([both[both > 0].min(), both.max()])
        ax.plot(limits, limits, color=TEXT_SECONDARY, linestyle="--", linewidth=1)
        ax.set_xscale("log")
        ax.set_yscale("log")
        ax.set_xlabel(f"{x_label} (daily %$^2$)")
        ax.set_ylabel(f"{y_label} (daily %$^2$, 09:35–16:00 ET)")
        ax.annotate(rf"$\rho$(logs) = {rho:.3f}", (0.04, 0.94),
                    xycoords="axes fraction", fontsize=9, color=TEXT_SECONDARY,
                    va="top")  # fmt: skip
        ax.grid(color=GRID_COLOR, linewidth=0.6)
        ax.set_axisbelow(True)
        for spine in ["top", "right"]:
            ax.spines[spine].set_visible(False)
        ax.tick_params(colors=TEXT_SECONDARY)
    axes[1].legend(frameon=False, loc="lower right", fontsize=8, markerscale=2)
    fig.tight_layout()
    return fig


if __name__ == "__main__":
    from pull_bpq import load_bpq
    from realized_measures import in_window, load_p_panel

    panel = load_p_panel()
    table = comparison_table(panel.increments, panel.daily, load_bpq())
    our_days = int(in_window(panel.daily["date"], WINDOW_START, WINDOW_END).sum())
    yearly = yearly_comparison(table)

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    yearly.to_csv(OUTPUT_DIR / "validation_bpq.csv", index=False)
    (OUTPUT_DIR / "validation_bpq.tex").write_text(yearly_tex(yearly))
    (OUTPUT_DIR / "validation_bpq_macros.tex").write_text(
        latex_macros(yearly, table, our_days)
    )
    save_figure(plot_comparison(table, yearly), "validation_bpq")
    print(yearly.round(3).to_string(index=False))
    print(f"Our days in the window: {our_days}; compared: {len(table)}")
