"""Plot Figure 1 of Bollerslev and Todorov (2011): the risk-neutral implied measures.

Three stacked panels, matching the paper's layout and axes: RT^Q(k) and
LT^Q(k) in annualized percent (100 x the measure), and sqrt(QV^Q) as an
annualized volatility in percent. The paper's figure covers January 1996 -
December 2008; we plot whatever range the pipeline was run for (START_DATE
to END_DATE in settings.py), so the same script produces the update.

Outputs, in ``_output/``:
- ``figure1_implied_measures.{png,pdf}``: the replication, on the paper's axes
  (RT^Q and LT^Q stop at 60 and sqrt(QV^Q) at 100, as in the paper);
- ``figure1_implied_measures.html``: the ChartBook chart page. It opens on the
  replication figure (the PNG) and switches to an interactive version on the
  full range of the data; the statistics below are its caption;
- ``figure1_summary.{csv,tex}``: those statistics, and LaTeX macros for the report.

Every number quoted about Figure 1 (in the HTML chart's caption and in the
report) is computed here by ``figure1_summary``.
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # no display needed; lets doit and CI run headless
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

from chart_text import long_date, write_chart
from risk_neutral_measures import load_risk_neutral_measures
from settings import config

OUTPUT_DIR = Path(config("OUTPUT_DIR"))
FIGURE_STEM = OUTPUT_DIR / "figure1_implied_measures"

# Colors: the first categorical slot of the dataviz reference palette (as Figure 6).
SERIES_COLOR = "#257de0"
GRID_COLOR = "#e5e5e5"

# (column, panel title, paper's y-axis upper limit)
PANELS = [
    ("rt", "RT<sup>Q</sup>(k), k = 1.1: calls 10% above the forward", 60),
    ("lt", "LT<sup>Q</sup>(k), k = 0.9: puts 10% below the forward", 60),
    ("sqrt_qv", "√QV<sup>Q</sup>: implied volatility", 100),
]

# Windows for the summary statistics (inclusive).
CALM = ("2004-01-01", "2006-12-31")
FALL_1998 = ("1998-08-01", "1998-11-30")
LATE_2008 = ("2008-10-01", "2008-12-31")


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


def figure1_data(measures: pd.DataFrame) -> pd.DataFrame:
    """
    The three plotted series, in the units of the figure.

    Inputs:
        measures (pd.DataFrame): daily date, RT, LT, QV (annualized decimals)

    Returns (pd.DataFrame): date, rt, lt (annualized percent) and sqrt_qv (percent).
    """
    return pd.DataFrame(
        {
            "date": measures["date"],
            "rt": 100 * measures["RT"],
            "lt": 100 * measures["LT"],
            "sqrt_qv": 100 * np.sqrt(measures["QV"]),
        }
    ).reset_index(drop=True)


def _window(data: pd.DataFrame, window: tuple[str, str]) -> pd.DataFrame:
    """Rows of ``data`` with date in the inclusive window."""
    return data[data["date"].between(pd.Timestamp(window[0]), pd.Timestamp(window[1]))]


def figure1_summary(data: pd.DataFrame) -> pd.Series:
    """
    Statistics describing Figure 1: window averages and the peaks.

    Inputs:
        data (pd.DataFrame): the output of figure1_data

    Returns (pd.Series): first_date, last_date, n_days; for each window (calm,
    fall_1998, late_2008) the mean RT^Q and LT^Q and the ratio of the means
    (``ratio_*``); for each series its peak, the peak's date, and the number of
    days above the paper's axis limit (``days_above_paper_axis_*``).
    """
    s = {
        "first_date": data["date"].min(),
        "last_date": data["date"].max(),
        "n_days": len(data),
    }
    for name, window in [
        ("calm", CALM),
        ("fall_1998", FALL_1998),
        ("late_2008", LATE_2008),
    ]:
        w = _window(data, window)
        s[f"rt_mean_{name}"] = w["rt"].mean()
        s[f"lt_mean_{name}"] = w["lt"].mean()
        s[f"ratio_{name}"] = w["rt"].mean() / w["lt"].mean()
    for col, _, limit in PANELS:
        peak = data.loc[data[col].idxmax()]
        s[f"{col}_peak"] = peak[col]
        s[f"{col}_peak_date"] = peak["date"]
        s[f"days_above_paper_axis_{col}"] = int((data[col] > limit).sum())
    return pd.Series(s)


def chart_caption(summary: pd.Series) -> str:
    """
    The caption shown under the interactive chart, quoting the computed statistics.

    Inputs:
        summary (pd.Series): the output of figure1_summary

    Returns (str): lines separated by <br> (plotly's line break).
    """
    s = summary
    above = s["days_above_paper_axis_rt"] + s["days_above_paper_axis_lt"]
    lines = [
        (
            "Each panel is the price of an option far out of the money, per unit of time to expiry, "
            "in annualized percent of the S&P 500 forward."
        ),
        (
            f"Puts (LT<sup>Q</sup>) average {s['lt_mean_calm']:.1f} in 2004-2006, "
            f"{s['lt_mean_fall_1998']:.1f} in Aug-Nov 1998 and {s['lt_mean_late_2008']:.1f} "
            "in Oct-Dec 2008."
        ),
        (
            f"Calls (RT<sup>Q</sup>) are usually far cheaper (ratio of means "
            f"{s['ratio_calm']:.2f} in 2004-2006, {s['ratio_fall_1998']:.2f} in fall 1998), "
            f"but in Oct-Dec 2008 the ratio is {s['ratio_late_2008']:.2f}: the call side that "
            "offsets the put side in Figure 2."
        ),
        (
            f"Peaks: LT<sup>Q</sup> {s['lt_peak']:.0f} ({s['lt_peak_date']:%b %d, %Y}), "
            f"RT<sup>Q</sup> {s['rt_peak']:.0f} ({s['rt_peak_date']:%b %d, %Y}). The paper's "
            f"axes stop at 60 and 100; this chart shows the full range ({above} days "
            "above 60 in the two tail panels)."
        ),
    ]
    return "<br>".join(lines)


def latex_macros(summary: pd.Series) -> str:
    """
    LaTeX macros holding the Figure 1 statistics, for the report to quote.

    Inputs:
        summary (pd.Series): the output of figure1_summary

    Returns (str): one \\newcommand per statistic.
    """
    s = summary
    values = {
        "FigOneLTCalm": f"{s['lt_mean_calm']:.1f}",
        "FigOneLTFallNinetyEight": f"{s['lt_mean_fall_1998']:.1f}",
        "FigOneLTLateTwoThousandEight": f"{s['lt_mean_late_2008']:.1f}",
        "FigOneRTLateTwoThousandEight": f"{s['rt_mean_late_2008']:.1f}",
        "FigOneRatioCalm": f"{s['ratio_calm']:.2f}",
        "FigOneRatioFallNinetyEight": f"{s['ratio_fall_1998']:.2f}",
        "FigOneRatioLateTwoThousandEight": f"{s['ratio_late_2008']:.2f}",
        "FigOneLTPeak": f"{s['lt_peak']:.0f}",
        "FigOneLTPeakDate": long_date(s["lt_peak_date"]),
        "FigOneRTPeak": f"{s['rt_peak']:.0f}",
        "FigOneRTPeakDate": long_date(s["rt_peak_date"]),
    }
    lines = ["% Generated by src/plot_figure1.py; do not edit by hand."]
    lines += [rf"\newcommand{{\{name}}}{{{value}}}" for name, value in values.items()]
    return "\n".join(lines) + "\n"


def plot_figure1_html(data: pd.DataFrame) -> go.Figure:
    """
    Interactive Figure 1 for the ChartBook site: three panels on one date axis.

    Hovering shows the three values for that day. The y-axes start at zero and run
    to the data's maximum (the paper's stop at 60 and 100). The caption is added
    below the plot when the page is written (chart_text.write_chart).

    Inputs:
        data (pd.DataFrame): the output of figure1_data

    Returns (go.Figure): the plotly figure.
    """
    fig = make_subplots(
        rows=len(PANELS),
        cols=1,
        shared_xaxes=True,
        vertical_spacing=0.09,
        subplot_titles=[title for _, title, _ in PANELS],
    )
    names = ["RT<sup>Q</sup>", "LT<sup>Q</sup>", "√QV<sup>Q</sup>"]
    for row, ((col, _, _), name) in enumerate(zip(PANELS, names), start=1):
        fig.add_trace(
            go.Scatter(
                x=data["date"],
                y=data[col],
                name=name,
                line={"color": SERIES_COLOR, "width": 1.5},
                hovertemplate="%{y:.1f}",
                showlegend=False,
            ),
            row=row,
            col=1,
        )
        fig.update_yaxes(rangemode="tozero", gridcolor=GRID_COLOR, row=row, col=1)
    fig.update_xaxes(showgrid=False)
    fig.update_layout(
        template="plotly_white",
        title="Figure 1: Implied measures from S&P 500 options",
        hovermode="x unified",
        hoversubplots="axis",
        margin={"t": 70, "b": 40, "l": 50, "r": 20},
    )
    for annotation in fig.layout.annotations:  # the subplot titles
        annotation.update(font={"size": 13}, x=0, xanchor="left")
    return fig


if __name__ == "__main__":
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    measures = load_risk_neutral_measures()
    fig = plot_figure1(measures)
    fig.savefig(FIGURE_STEM.with_suffix(".png"), dpi=200)
    fig.savefig(FIGURE_STEM.with_suffix(".pdf"))
    plt.close(fig)
    data = figure1_data(measures)
    summary = figure1_summary(data)
    write_chart(
        plot_figure1_html(data),
        FIGURE_STEM.with_suffix(".html"),
        chart_caption(summary),
        image=FIGURE_STEM.with_suffix(".png"),  # the replication figure, shown first
    )
    summary.rename("value").to_csv(
        OUTPUT_DIR / "figure1_summary.csv", index_label="statistic"
    )
    (OUTPUT_DIR / "figure1_summary.tex").write_text(latex_macros(summary))
    print(f"Figure 1 -> {FIGURE_STEM}.{{png,pdf,html}}, figure1_summary.{{csv,tex}}")
