"""Plot Figure 2 (ERP(k) and VRP(k)) and its comparison with the paper's window.

``figure2_jump_risk_premia``: the replication. Two stacked panels like the paper's,
22-day moving averages of the daily estimates: ERP(k) in annualized percent and
VRP(k) in annualized decimal units, on the paper's axis ranges (widened where our
estimates go beyond them, e.g. negative ERP(k) in fall 2008). It covers the TAQ window (the moving average
starts in November 2003). The paper shades July 2007 - December 2008 as out of
sample; here every parameter is estimated through December 2008 (see
estimate_p_tails.py), so that span is marked only for reference.

``figure2_paper_window``: the same axes over the paper's full 1996 - 2008 span. The
options-only premia (P part set to zero) cover every option day; our full premia
(P minus Q) are overlaid where TAQ data exists. It shows how close the options-only
series is to the full one, and lets the reader compare with the paper's figure.
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from jump_risk_premia import load_jump_risk_premia
from settings import config

OUTPUT_DIR = Path(config("OUTPUT_DIR"))
SERIES_1, SERIES_2 = "#257de0", "#f47230"  # validated categorical slots 1 and 2
PAPER_OOS = (pd.Timestamp("2007-07-01"), pd.Timestamp("2008-12-31"))


def _ylim(paper_ylim, *series):
    """The paper's axis range, widened if our data go beyond it (never hide data)."""
    lo, hi = paper_ylim
    data_lo = min(float(x.min()) for x in series)
    data_hi = max(float(x.max()) for x in series)
    span = hi - lo
    return (min(lo, data_lo - 0.03 * span), max(hi, data_hi + 0.03 * span))


def _panels():
    return [
        ("erp", "$ERP(k)$ (annualized %)", 100, (0, 45)),
        ("vrp", "$VRP(k)$", 1, (-0.45, 0.0)),
    ]


def plot_figure2(premia):
    """Figure 2 replication on the window with TAQ data."""
    p = premia.dropna(subset=["erp_ma22"])
    fig, axes = plt.subplots(2, 1, figsize=(8, 6), sharex=True)
    for ax, (col, title, scale, ylim) in zip(axes, _panels()):
        ax.axvspan(*PAPER_OOS, color="0.92", zorder=0)
        ax.plot(p["date"], scale * p[f"{col}_ma22"], color=SERIES_1, linewidth=1.0)
        ax.axhline(0, color="0.4", linewidth=0.6)
        ax.set_title(title, fontsize=11)
        ax.set_ylim(*_ylim(ylim, scale * p[f"{col}_ma22"]))
        ax.set_xlim(p["date"].min(), p["date"].max())
        ax.grid(alpha=0.3)
    axes[0].text(
        pd.Timestamp("2007-07-16"), 41,  # just inside the shaded span
        "paper's out-of-sample period\n(in sample here)", fontsize=8, color="0.35", va="top",
    )  # fmt: skip
    axes[-1].set_xlabel("Date")
    fig.tight_layout()
    return fig


def plot_paper_window(premia):
    """Options-only premia over 1996-2008 with the full premia overlaid where TAQ exists."""
    fig, axes = plt.subplots(2, 1, figsize=(8, 6), sharex=True)
    for ax, (col, title, scale, ylim) in zip(axes, _panels()):
        oo = premia.dropna(subset=[f"{col}_options_only_ma22"])
        full = premia.dropna(subset=[f"{col}_ma22"])
        ax.plot(oo["date"], scale * oo[f"{col}_options_only_ma22"], color=SERIES_1,
                linewidth=1.0, label="Options only (P part set to 0)")  # fmt: skip
        ax.plot(full["date"], scale * full[f"{col}_ma22"], color=SERIES_2,
                linewidth=1.0, label="Full: P minus Q (TAQ window)")  # fmt: skip
        ax.axhline(0, color="0.4", linewidth=0.6)
        ax.set_title(title, fontsize=11)
        ax.set_ylim(
            *_ylim(
                ylim,
                scale * oo[f"{col}_options_only_ma22"],
                scale * full[f"{col}_ma22"],
            )
        )
        ax.set_xlim(oo["date"].min(), oo["date"].max())
        ax.grid(alpha=0.3)
    axes[0].legend(frameon=False, loc="upper left", fontsize=9)
    axes[-1].set_xlabel("Date")
    fig.tight_layout()
    return fig


if __name__ == "__main__":
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    premia = load_jump_risk_premia()
    for name, fig in [
        ("figure2_jump_risk_premia", plot_figure2(premia)),
        ("figure2_paper_window", plot_paper_window(premia)),
    ]:
        fig.savefig(OUTPUT_DIR / f"{name}.png", dpi=200)
        fig.savefig(OUTPUT_DIR / f"{name}.pdf")
        plt.close(fig)
