"""
Plot Figure 6 of Bollerslev and Todorov (2011) (JF Figure A.1): the time-of-day factor.

TOD_i is the average (truncated) squared 5-minute return in increment i relative
to the average increment (realized_measures.time_of_day_factor), so the 80 values
average 1. We plot ours, from SPY on P_ESTIMATION_START_DATE to
P_ESTIMATION_END_DATE, against the paper's curve, digitized from its figure
(data_manual/figure_a1_tod_digitized.csv). The paper's axis is in CST; ours is in
ET, one hour later on the clock, so the same increments line up.

Outputs, in ``_output/``:
- ``figure6_time_of_day.png`` and ``.pdf``: for the LaTeX report;
- ``figure6_time_of_day.html``: an interactive version for the ChartBook site;
- ``figure6_summary.csv`` and ``figure6_summary.tex`` (LaTeX macros): the
  comparison statistics, for the report to quote.

Every number quoted about Figure 6 (in the HTML chart's caption and in the
report) comes from ``figure6_summary``, so it stays right when the data or the
window change.
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # no display needed; lets doit and CI run headless
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import plotly.graph_objects as go

from realized_measures import (
    P_ESTIMATION_END_DATE,
    P_ESTIMATION_START_DATE,
    load_p_panel,
)
from settings import config

OUTPUT_DIR = Path(config("OUTPUT_DIR"))
MANUAL_DATA_DIR = Path(config("MANUAL_DATA_DIR"))
FIGURE_STEM = OUTPUT_DIR / "figure6_time_of_day"
PAPER_CURVE_PATH = MANUAL_DATA_DIR / "figure_a1_tod_digitized.csv"

# Colors: the first two categorical slots of the dataviz reference palette
# (validated for color-vision deficiency on a white surface). The paper's line is
# also dashed, so the two never rely on color alone.
OURS_COLOR = "#257de0"
PAPER_COLOR = "#f47230"
TEXT_SECONDARY = "#666666"
GRID_COLOR = "#e5e5e5"
PAPER_LABEL = "Paper: S&P 500 futures, Jan 1990 – Jun 2007 (digitized)"
NYSE_CLOSE_ET = "16:00"  # SPY keeps trading to 16:15, like the paper's futures
# Windows for the summary statistics (increment end times, ET). The session
# window leaves out the three after-close increments, where SPY trades thinly.
MIDDAY_WINDOW_ET = ("11:00", "13:00")
SESSION_WINDOW_ET = ("09:40", "16:00")


def ours_label(start: pd.Timestamp, end: pd.Timestamp) -> str:
    """
    Legend label for our curve, naming the instrument and the estimation window.

    Inputs:
        start (pd.Timestamp): first day of the estimation window
        end (pd.Timestamp): last day of the estimation window

    Returns (str): e.g. "Ours: SPY (TAQ), Sep 2003 – Dec 2008".
    """
    return f"Ours: SPY (TAQ), {start:%b %Y} – {end:%b %Y}"


def figure6_data(tod: pd.DataFrame, paper: pd.DataFrame) -> pd.DataFrame:
    """
    Our time-of-day factor next to the paper's digitized curve, one row per increment.

    Inputs:
        tod (pd.DataFrame): our TOD table (bar, time_et, time_cst, tod)
        paper (pd.DataFrame): the digitized paper curve (bar, tod_paper)

    Returns (pd.DataFrame): bar, time_et, time_cst, tod, tod_paper.
    """
    return tod.merge(paper[["bar", "tod_paper"]], on="bar", how="left")


def figure6_summary(data: pd.DataFrame) -> pd.Series:
    """
    Statistics comparing our time-of-day factor with the paper's.

    Inputs:
        data (pd.DataFrame): the output of figure6_data

    Returns (pd.Series): n_bars, mean_tod; open_time_et, open_tod, open_tod_paper (the
    first increment); midday_min, midday_min_time_et, midday_min_paper,
    midday_min_paper_time_et (lowest value in MIDDAY_WINDOW_ET); correlation
    (of the two curves over SESSION_WINDOW_ET).
    """
    first = data.iloc[0]
    midday = data[data["time_et"].between(*MIDDAY_WINDOW_ET)]
    ours_low = midday.loc[midday["tod"].idxmin()]
    paper_low = midday.loc[midday["tod_paper"].idxmin()]
    session = data[data["time_et"].between(*SESSION_WINDOW_ET)]
    return pd.Series(
        {
            "n_bars": len(data),
            "mean_tod": data["tod"].mean(),
            "open_time_et": first["time_et"],
            "open_tod": first["tod"],
            "open_tod_paper": first["tod_paper"],
            "midday_min": ours_low["tod"],
            "midday_min_time_et": ours_low["time_et"],
            "midday_min_paper": paper_low["tod_paper"],
            "midday_min_paper_time_et": paper_low["time_et"],
            "correlation": np.corrcoef(session["tod"], session["tod_paper"])[0, 1],
        }
    )


def chart_caption(summary: pd.Series) -> str:
    """
    The caption shown under the interactive chart, quoting the computed statistics.

    Inputs:
        summary (pd.Series): the output of figure6_summary

    Returns (str): four lines separated by <br> (plotly's line break).
    """
    s = summary
    midday = f"{MIDDAY_WINDOW_ET[0]}-{MIDDAY_WINDOW_ET[1]} ET"
    session = f"{SESSION_WINDOW_ET[0]}-{SESSION_WINDOW_ET[1]} ET"
    first = f"ours {s['open_tod']:.2f}, paper {s['open_tod_paper']:.2f}"
    ours_low = f"ours {s['midday_min']:.2f} at {s['midday_min_time_et']}"
    paper_low = f"paper {s['midday_min_paper']:.2f} at {s['midday_min_paper_time_et']}"
    mean_note = "(1 by construction, up to the truncation of jumps)"
    lines = [
        f"First increment (ending {s['open_time_et']} ET): {first}.",
        f"Midday low ({midday}): {ours_low}, {paper_low}.",
        f"Correlation of the two curves, increments ending {session}: {s['correlation']:.2f}.",
        f"Average of our {s['n_bars']} values: {s['mean_tod']:.3f} {mean_note}.",
    ]
    return "<br>".join(lines)


def latex_macros(summary: pd.Series) -> str:
    """
    LaTeX macros holding the Figure 6 statistics, for the report to quote.

    Inputs:
        summary (pd.Series): the output of figure6_summary

    Returns (str): one \\newcommand per statistic.
    """
    s = summary
    values = {
        "FigSixOpen": f"{s['open_tod']:.2f}",
        "FigSixOpenPaper": f"{s['open_tod_paper']:.2f}",
        "FigSixMiddayMin": f"{s['midday_min']:.2f}",
        "FigSixMiddayMinTime": s["midday_min_time_et"],
        "FigSixMiddayMinPaper": f"{s['midday_min_paper']:.2f}",
        "FigSixMiddayMinPaperTime": s["midday_min_paper_time_et"],
        "FigSixCorrelation": f"{s['correlation']:.2f}",
        "FigSixMeanTOD": f"{s['mean_tod']:.3f}",
    }
    lines = ["% Generated by src/plot_figure6.py; do not edit by hand."]
    lines += [rf"\newcommand{{\{name}}}{{{value}}}" for name, value in values.items()]
    return "\n".join(lines) + "\n"


def half_hour_ticks(data: pd.DataFrame) -> pd.DataFrame:
    """
    The increments that end on the hour or half hour, for x-axis ticks.

    Inputs:
        data (pd.DataFrame): the output of figure6_data

    Returns (pd.DataFrame): bar and time_et of those increments.
    """
    on_half_hour = data["time_et"].str[-2:].isin(["00", "30"])
    return data.loc[on_half_hour, ["bar", "time_et"]]


def plot_figure6(data: pd.DataFrame, label: str) -> plt.Figure:
    """
    Static Figure 6 for the report: our TOD against the paper's.

    Inputs:
        data (pd.DataFrame): the output of figure6_data
        label (str): legend label for our curve

    Returns (plt.Figure): the figure.
    """
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.plot(
        data["bar"],
        data["tod_paper"],
        color=PAPER_COLOR,
        linewidth=1.5,
        linestyle=(0, (4, 2)),
        label=PAPER_LABEL,
    )
    ax.plot(data["bar"], data["tod"], color=OURS_COLOR, linewidth=1.5, label=label)
    close_bar = data.loc[data["time_et"] == NYSE_CLOSE_ET, "bar"].item()
    ax.axvline(close_bar, color=TEXT_SECONDARY, linewidth=0.8)
    ax.annotate(
        "NYSE close",
        xy=(close_bar, 1.0),
        xycoords=("data", "axes fraction"),
        xytext=(-4, -4),
        textcoords="offset points",
        ha="right",
        va="top",
        fontsize=8,
        color=TEXT_SECONDARY,
    )
    ticks = half_hour_ticks(data)
    ax.set_xticks(ticks["bar"], ticks["time_et"], rotation=45, ha="right")
    ax.set_xlim(data["bar"].min(), data["bar"].max())
    ax.set_xlabel("End of 5-minute increment (ET)")
    ax.set_ylabel("Time-of-day factor (average = 1)")
    ax.grid(axis="y", color=GRID_COLOR, linewidth=0.8)
    ax.set_axisbelow(True)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    ax.legend(frameon=False, loc="upper center", fontsize=9)
    fig.tight_layout()
    return fig


def plot_figure6_html(data: pd.DataFrame, label: str, caption: str) -> go.Figure:
    """
    Interactive Figure 6 for the ChartBook site, with both values on hover.

    Inputs:
        data (pd.DataFrame): the output of figure6_data
        label (str): legend label for our curve
        caption (str): text shown under the chart (chart_caption)

    Returns (go.Figure): the plotly figure.
    """
    hover = "%{customdata[0]} ET (%{customdata[1]} CST): %{y:.3f}<extra>%{fullData.name}</extra>"
    custom = data[["time_et", "time_cst"]].to_numpy()
    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=data["bar"],
            y=data["tod_paper"],
            name=PAPER_LABEL,
            line={"color": PAPER_COLOR, "width": 2, "dash": "dash"},
            customdata=custom,
            hovertemplate=hover,
        )
    )
    fig.add_trace(
        go.Scatter(
            x=data["bar"],
            y=data["tod"],
            name=label,
            line={"color": OURS_COLOR, "width": 2},
            customdata=custom,
            hovertemplate=hover,
        )
    )
    close_bar = data.loc[data["time_et"] == NYSE_CLOSE_ET, "bar"].item()
    fig.add_vline(
        x=close_bar,
        line={"color": TEXT_SECONDARY, "width": 1},
        annotation_text="NYSE close",
        annotation_position="top left",
        annotation_font={"color": TEXT_SECONDARY, "size": 11},
    )
    ticks = half_hour_ticks(data)
    fig.update_layout(
        template="plotly_white",
        title="Figure 6: Time-of-day factor, ours vs. the paper",
        xaxis={
            "title": "End of 5-minute increment (ET)",
            "tickmode": "array",
            "tickvals": ticks["bar"].tolist(),
            "ticktext": ticks["time_et"].tolist(),
            "showgrid": False,
        },
        yaxis={"title": "Time-of-day factor (average = 1)", "gridcolor": GRID_COLOR},
        hovermode="x unified",
        legend={"orientation": "h", "yanchor": "bottom", "y": 1.0, "x": 0},
        margin={"t": 90, "b": 150},
    )
    fig.add_annotation(
        text=caption,
        xref="paper",
        yref="paper",
        x=0,
        y=0,
        yshift=-80,  # pixels below the plot area, under the axis title
        xanchor="left",
        yanchor="top",
        align="left",
        showarrow=False,
        font={"color": TEXT_SECONDARY, "size": 12},
    )
    return fig


if __name__ == "__main__":
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    data = figure6_data(load_p_panel().tod, pd.read_csv(PAPER_CURVE_PATH))
    label = ours_label(P_ESTIMATION_START_DATE, P_ESTIMATION_END_DATE)
    fig = plot_figure6(data, label)
    fig.savefig(FIGURE_STEM.with_suffix(".png"), dpi=200)
    fig.savefig(FIGURE_STEM.with_suffix(".pdf"))
    plt.close(fig)
    summary = figure6_summary(data)
    plot_figure6_html(data, label, chart_caption(summary)).write_html(
        FIGURE_STEM.with_suffix(".html"), include_plotlyjs=True
    )
    summary.rename("value").to_csv(
        OUTPUT_DIR / "figure6_summary.csv", index_label="statistic"
    )
    (OUTPUT_DIR / "figure6_summary.tex").write_text(latex_macros(summary))
    print(f"Figure 6 -> {FIGURE_STEM}.{{png,pdf,html}}, figure6_summary.{{csv,tex}}")
