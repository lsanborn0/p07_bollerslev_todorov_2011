"""Plot Figure 2 (ERP(k) and VRP(k)) and its comparison with the paper's window.

``figure2_jump_risk_premia``: the replication. Two stacked panels like the paper's,
22-day moving averages of the daily estimates: ERP(k) in annualized percent and
VRP(k) in annualized decimal units, on the paper's axis ranges (widened where our
estimates go beyond them, e.g. negative ERP(k) in fall 2008). It covers the TAQ window (the moving average
starts in November 2003). The paper shades July 2007 - December 2008 as out of
sample, and we shade the same span. Here it is out of sample for the Q side
(Table 7 is estimated through ESTIMATION_END_DATE, June 2007, as in the paper)
but in sample for the P side (the P tails and the VAR are estimated through
P_ESTIMATION_END_DATE, December 2008; see estimate_p_tails.py). The P part is
tiny next to the Q part, so the plotted premia there are effectively out of
sample.

``figure2_paper_window``: the same axes over the paper's full 1996 - 2008 span. The
options-only premia (P part set to zero) cover every option day; our full premia
(P minus Q) are overlaid where TAQ data exists. It shows how close the options-only
series is to the full one, and lets the reader compare with the paper's figure.

Each figure is written as PNG and PDF, and as a ChartBook chart page that opens
on the PNG and switches to an interactive version, with the statistics of
``figure2_summary`` as its caption. Those
statistics also go to ``figure2_summary.csv`` and, as LaTeX macros, to
``figure2_summary.tex`` for the report, so every number quoted about Figure 2 is
computed here.
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

from chart_text import write_chart
from jump_risk_premia import load_jump_risk_premia
from settings import config

OUTPUT_DIR = Path(config("OUTPUT_DIR"))
SERIES_1, SERIES_2 = "#257de0", "#f47230"  # validated categorical slots 1 and 2
TEXT_SECONDARY = "#666666"
GRID_COLOR = "#e5e5e5"
ZERO_LINE_COLOR = "#999999"
SHADE_COLOR = "#ebebeb"
PAPER_OOS = (pd.Timestamp("2007-07-01"), pd.Timestamp("2008-12-31"))
Q_ESTIMATION_END = pd.Timestamp(config("ESTIMATION_END_DATE"))  # Table 7
P_ESTIMATION_END = pd.Timestamp(config("P_ESTIMATION_END_DATE"))  # P tails, VAR
SHADE_LABEL = "out of sample for Q,\nin sample for P"  # see the module docstring

# Windows for the summary statistics (inclusive), as in test_figure2_replication.py.
PAPER_SAMPLE = ("1996-01-01", "2007-06-30")
CALM = ("2004-01-01", "2006-12-31")
FALL_1998 = ("1998-08-01", "1998-11-30")
FALL_2008 = ("2008-09-01", "2008-12-31")

# The paper's values quoted next to ours in the captions: Section 5.1 (median
# ERP(k)) and its Figure 2, read off the plot (ERP(k) peaks of about 43% in both
# fall 1998 and fall 2008; VRP(k) about -0.10 in 1998 and -0.41 in fall 2008).
PAPER_MEDIAN_ERP = 5.2
PAPER_ERP_PEAK = 43
PAPER_VRP_1998 = -0.10
PAPER_VRP_2008 = -0.41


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
        f"paper's out-of-sample period\n({SHADE_LABEL})", fontsize=8, color="0.35", va="top",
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


def _window(df: pd.DataFrame, window: tuple[str, str]) -> pd.DataFrame:
    """Rows of ``df`` with date in the inclusive window."""
    return df[df["date"].between(pd.Timestamp(window[0]), pd.Timestamp(window[1]))]


def _extreme(df: pd.DataFrame, col: str, how: str) -> tuple[float, pd.Timestamp]:
    """The largest (how="max") or smallest value of ``col`` and its date."""
    s = df.dropna(subset=[col])
    row = s.loc[s[col].idxmax() if how == "max" else s[col].idxmin()]
    return float(row[col]), row["date"]


def p_to_q_share(premia: pd.DataFrame, premium: str) -> float:
    """
    Size of the P part relative to the Q part: mean |P left| + |P right| over the
    mean |Q left| + |Q right|, on the days with the full premium (as the
    replication test).

    Inputs:
        premia (pd.DataFrame): the daily premia (jump_risk_premia.parquet)
        premium (str): "erp" or "vrp"

    Returns (float): the ratio, e.g. 0.0005 for 0.05%.
    """
    p = premia.dropna(subset=[premium])
    p_size = (p[f"{premium}_p_left"].abs() + p[f"{premium}_p_right"].abs()).mean()
    q_size = (p[f"{premium}_q_left"].abs() + p[f"{premium}_q_right"].abs()).mean()
    return float(p_size / q_size)


def figure2_summary(premia: pd.DataFrame) -> pd.Series:
    """
    Statistics describing both Figure 2 charts, in the units plotted (ERP(k) in
    annualized percent, VRP(k) in annualized decimal units).

    Inputs:
        premia (pd.DataFrame): the daily premia (jump_risk_premia.parquet)

    Returns (pd.Series): first_date and last_date of the full (P minus Q) 22-day
    averages; q_estimation_start, q_estimation_end and p_estimation_end, the
    windows of Table 7 and of the P side; erp_median_paper_sample (median daily options-only ERP(k), Jan 1996 -
    Jun 2007, as the paper's Section 5.1); erp_median_calm (22-day ERP(k),
    2004-2006); erp_peak_1998 and vrp_trough_1998 (options-only 22-day averages,
    Aug-Nov 1998); erp_peak_2008, erp_trough_2008, vrp_trough_2008 (full 22-day
    averages, Sep-Dec 2008); a ``*_date`` for each extreme; p_share_erp and
    p_share_vrp (p_to_q_share).
    """
    full = premia.dropna(subset=["erp_ma22"])
    s = {"first_date": full["date"].min(), "last_date": full["date"].max()}
    # Estimation windows: Table 7 from the first option day (estimate_q_tails.py)
    s["q_estimation_start"] = premia["date"].min()
    s["q_estimation_end"] = Q_ESTIMATION_END
    s["p_estimation_end"] = P_ESTIMATION_END
    paper = _window(premia, PAPER_SAMPLE)["erp_options_only"].dropna()
    s["erp_median_paper_sample"] = 100 * paper.median()
    s["erp_median_calm"] = 100 * _window(premia, CALM)["erp_ma22"].median()
    extremes = [
        ("erp_peak_1998", FALL_1998, "erp_options_only_ma22", "max", 100),
        ("vrp_trough_1998", FALL_1998, "vrp_options_only_ma22", "min", 1),
        ("erp_peak_2008", FALL_2008, "erp_ma22", "max", 100),
        ("erp_trough_2008", FALL_2008, "erp_ma22", "min", 100),
        ("vrp_trough_2008", FALL_2008, "vrp_ma22", "min", 1),
    ]
    for name, window, col, how, scale in extremes:
        value, day = _extreme(_window(premia, window), col, how)
        s[name], s[f"{name}_date"] = scale * value, day
    s["p_share_erp"] = p_to_q_share(premia, "erp")
    s["p_share_vrp"] = p_to_q_share(premia, "vrp")
    return pd.Series(s)


def chart_caption(summary: pd.Series) -> str:
    """
    Caption under the interactive replication chart (our window, P minus Q).

    Inputs:
        summary (pd.Series): the output of figure2_summary

    Returns (str): lines separated by <br> (plotly's line break).
    """
    s = summary
    lines = [
        (
            "22-day averages of the daily premia due to jumps beyond ±10%, P part minus Q part, "
            f"{s['first_date']:%b %Y} – {s['last_date']:%b %Y} (the TAQ window). Shaded: the "
            "paper's out-of-sample period, out of sample for the Q side (Table 7, "
            f"{s['q_estimation_start']:%b %Y} – {s['q_estimation_end']:%b %Y}) and in sample "
            f"for the P side (estimated through {s['p_estimation_end']:%b %Y})."
        ),
        (
            f"Calm years: median ERP(k) {s['erp_median_calm']:.1f}% in 2004-2006. The P part is "
            f"{s['p_share_erp']:.2%} of the Q part, so the premia are set by option prices."
        ),
        (
            f"Fall 2008: ERP(k) peaks at {s['erp_peak_2008']:.1f}% ({s['erp_peak_2008_date']:%b %d}) "
            f"and falls to {s['erp_trough_2008']:.1f}% ({s['erp_trough_2008_date']:%b %d}); the paper "
            f"shows about {PAPER_ERP_PEAK}%. Calls became nearly as expensive as puts (Figure 1), "
            "and the melt-up part offsets the crash part (see the README)."
        ),
        (
            f"VRP(k) reaches {s['vrp_trough_2008']:.2f} ({s['vrp_trough_2008_date']:%b %d, %Y}), "
            f"close to the paper's about {PAPER_VRP_2008:.2f}: the squared jump adds the two tails "
            "instead of offsetting them."
        ),
    ]
    return "<br>".join(lines)


def paper_window_caption(summary: pd.Series) -> str:
    """
    Caption under the interactive chart over the paper's 1996-2008 window.

    Inputs:
        summary (pd.Series): the output of figure2_summary

    Returns (str): lines separated by <br> (plotly's line break).
    """
    s = summary
    lines = [
        (
            "22-day averages over the paper's window. Options only: the P part set to 0, which "
            "needs no TAQ data and so covers 1996-2008. Full: P minus Q, where TAQ data exist."
        ),
        (
            f"The two nearly coincide (the P part is {s['p_share_erp']:.2%} of the Q part for "
            f"ERP(k)). Median daily ERP(k), Jan 1996 – Jun 2007: {s['erp_median_paper_sample']:.1f}% "
            f"(paper {PAPER_MEDIAN_ERP}%)."
        ),
        (
            f"Fall 1998: ERP(k) peaks at {s['erp_peak_1998']:.1f}% ({s['erp_peak_1998_date']:%b %d}; "
            f"paper about {PAPER_ERP_PEAK}%), VRP(k) {s['vrp_trough_1998']:.2f} (paper about "
            f"{PAPER_VRP_1998:.2f})."
        ),
        (
            f"Fall 2008: ERP(k) peaks at {s['erp_peak_2008']:.1f}%, against about {PAPER_ERP_PEAK}% "
            "in the paper (see the replication chart and the README)."
        ),
    ]
    return "<br>".join(lines)


def latex_macros(summary: pd.Series) -> str:
    """
    LaTeX macros holding the Figure 2 statistics, for the report to quote.

    Inputs:
        summary (pd.Series): the output of figure2_summary

    Returns (str): one \\newcommand per statistic.
    """
    s = summary
    values = {
        "FigTwoMedianERPPaperSample": f"{s['erp_median_paper_sample']:.1f}",
        "FigTwoMedianERPCalm": f"{s['erp_median_calm']:.1f}",
        "FigTwoERPPeakNinetyEight": f"{s['erp_peak_1998']:.1f}",
        "FigTwoVRPNinetyEight": f"{s['vrp_trough_1998']:.2f}",
        "FigTwoERPPeakTwoThousandEight": f"{s['erp_peak_2008']:.1f}",
        "FigTwoERPTroughTwoThousandEight": f"{s['erp_trough_2008']:.1f}",
        "FigTwoVRPTroughTwoThousandEight": f"{s['vrp_trough_2008']:.2f}",
        "FigTwoPShareERP": f"{100 * s['p_share_erp']:.2f}",
        "FigTwoPShareVRP": f"{100 * s['p_share_vrp']:.2f}",
    }
    lines = ["% Generated by src/plot_figure2.py; do not edit by hand."]
    lines += [rf"\newcommand{{\{name}}}{{{value}}}" for name, value in values.items()]
    return "\n".join(lines) + "\n"


def _premia_html(series, title, shade):
    """
    Two stacked panels, ERP(k) above VRP(k), on one date axis.

    Inputs:
        series (list): (label, color, dash, frame, column suffix) per line; the
            frame's ``erp<suffix>`` and ``vrp<suffix>`` columns are plotted
        title (str): chart title
        shade (bool): shade the paper's out-of-sample period

    Returns (go.Figure): the plotly figure.
    """
    panels = [(c, s) for c, _, s, _ in _panels()]
    titles = ["ERP(k), annualized %", "VRP(k)"]
    fig = make_subplots(rows=2, cols=1, shared_xaxes=True, vertical_spacing=0.09,
                        subplot_titles=titles)  # fmt: skip
    for row, (col, scale) in enumerate(panels, start=1):
        for label, color, dash, frame, suffix in series:
            f = frame.dropna(subset=[f"{col}{suffix}"])
            fig.add_trace(
                go.Scatter(
                    x=f["date"],
                    y=scale * f[f"{col}{suffix}"],
                    name=label,
                    legendgroup=label,
                    showlegend=len(series) > 1 and row == 1,
                    line={"color": color, "width": 1.5, "dash": dash},
                    hovertemplate="%{y:.2f}" if col == "vrp" else "%{y:.1f}%",
                ),
                row=row,
                col=1,
            )
        # Shapes after the traces: plotly skips shapes on a subplot with no data yet.
        if shade:
            fig.add_vrect(x0=PAPER_OOS[0], x1=PAPER_OOS[1], fillcolor=SHADE_COLOR,
                          line_width=0, layer="below", row=row, col=1)  # fmt: skip
        fig.add_hline(y=0, line={"color": ZERO_LINE_COLOR, "width": 1}, row=row, col=1)
        fig.update_yaxes(gridcolor=GRID_COLOR, zeroline=False, row=row, col=1)
    fig.update_xaxes(showgrid=False)
    fig.update_layout(
        template="plotly_white",
        title=title,
        hovermode="x unified",
        hoversubplots="axis",
        title_y=0.98,
        legend={"orientation": "h", "yanchor": "bottom", "y": 1.08, "x": 0},
        margin={"t": 105 if len(series) > 1 else 70, "b": 40, "l": 50, "r": 20},
    )
    for annotation in fig.layout.annotations:  # the subplot titles
        annotation.update(font={"size": 13}, x=0, xanchor="left")
    if shade:  # above the ERP(k) panel, right-aligned with the shaded span
        fig.add_annotation(
            text="Shaded: the paper's out-of-sample period<br>("
            + SHADE_LABEL.replace("\n", " ")
            + ")",
            x=PAPER_OOS[1], xanchor="right", y=1, yref="y domain", yanchor="bottom",
            showarrow=False, align="right", font={"color": TEXT_SECONDARY, "size": 11},
        )  # fmt: skip
    return fig


def plot_figure2_html(premia: pd.DataFrame) -> go.Figure:
    """
    Interactive Figure 2 replication for the ChartBook site (our window, P minus Q).

    Inputs:
        premia (pd.DataFrame): the daily premia (jump_risk_premia.parquet)

    Returns (go.Figure): the plotly figure.
    """
    return _premia_html(
        [("P minus Q", SERIES_1, "solid", premia, "_ma22")],
        "Figure 2: Equity and variance risk premia due to large jumps",
        shade=True,
    )


def plot_paper_window_html(premia: pd.DataFrame) -> go.Figure:
    """
    Interactive Figure 2 over the paper's 1996-2008 window for the ChartBook site.

    Inputs:
        premia (pd.DataFrame): the daily premia (jump_risk_premia.parquet)

    Returns (go.Figure): the plotly figure.
    """
    return _premia_html(
        [
            # Dashed so the options-only line shows through where the two coincide.
            (
                "Options only (P part set to 0)",
                SERIES_1,
                "solid",
                premia,
                "_options_only_ma22",
            ),
            ("Full: P minus Q (TAQ window)", SERIES_2, "dash", premia, "_ma22"),
        ],
        "Figure 2 over the paper's window, 1996-2008",
        shade=False,
    )


if __name__ == "__main__":
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    premia = load_jump_risk_premia()
    summary = figure2_summary(premia)
    charts = [
        ("figure2_jump_risk_premia", plot_figure2(premia),
         plot_figure2_html(premia), chart_caption(summary)),
        ("figure2_paper_window", plot_paper_window(premia),
         plot_paper_window_html(premia), paper_window_caption(summary)),
    ]  # fmt: skip
    for name, fig, html, caption in charts:
        fig.savefig(OUTPUT_DIR / f"{name}.png", dpi=200)
        fig.savefig(OUTPUT_DIR / f"{name}.pdf")
        plt.close(fig)
        write_chart(  # opens on the replication figure (the PNG just written)
            html, OUTPUT_DIR / f"{name}.html", caption, image=OUTPUT_DIR / f"{name}.png"
        )
    summary.rename("value").to_csv(
        OUTPUT_DIR / "figure2_summary.csv", index_label="statistic"
    )
    (OUTPUT_DIR / "figure2_summary.tex").write_text(latex_macros(summary))
    print("Figure 2 -> figure2_{jump_risk_premia,paper_window}.{png,pdf,html}, "
          "figure2_summary.{csv,tex}")  # fmt: skip
