"""Plot Figure 1 of Bollerslev and Todorov (2011): the risk-neutral implied measures.

Three stacked panels, matching the paper's layout and axes: RT^Q(k) and
LT^Q(k) in annualized percent (100 x the measure), and sqrt(QV^Q) as an
annualized volatility in percent. The paper's figure covers January 1996 -
December 2008; we plot whatever range the pipeline was run for (START_DATE
to END_DATE in settings.py), so the same script produces the update.
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # no display needed; lets doit and CI run headless
import matplotlib.pyplot as plt
import numpy as np

from risk_neutral_measures import load_risk_neutral_measures
from settings import config

OUTPUT_DIR = Path(config("OUTPUT_DIR"))
FIGURE_STEM = OUTPUT_DIR / "figure1_implied_measures"


def plot_figure1(measures):
    """Return a matplotlib Figure with the three Figure 1 panels."""
    series = [
        ("$RT^Q(k)$, $k = 1.1$", 100 * measures["RT"], (0, 60)),
        ("$LT^Q(k)$, $k = 0.9$", 100 * measures["LT"], (0, 60)),
        (r"$\sqrt{QV^Q}$", 100 * np.sqrt(measures["QV"]), (0, 100)),
    ]
    fig, axes = plt.subplots(3, 1, figsize=(8, 7), sharex=True)
    for ax, (title, values, ylim) in zip(axes, series):
        ax.plot(measures["date"], values, color="tab:blue", linewidth=0.6)
        ax.set_title(title, fontsize=11)
        ax.set_ylim(*ylim)
        ax.set_xlim(measures["date"].min(), measures["date"].max())
        ax.grid(alpha=0.3)
    axes[-1].set_xlabel("Date")
    fig.tight_layout()
    return fig


if __name__ == "__main__":
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    fig = plot_figure1(load_risk_neutral_measures())
    fig.savefig(FIGURE_STEM.with_suffix(".png"), dpi=200)
    fig.savefig(FIGURE_STEM.with_suffix(".pdf"))
