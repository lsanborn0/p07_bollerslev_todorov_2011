"""
The update's exhibits: each replicated exhibit recomputed through UPDATE_END_DATE,
next to the paper and the replication.

- Tables 7 and 1: paper | replication | update (re-estimated through
  UPDATE_END_DATE), with standard errors.
- Figure 1: the implied measures from January 1996 through UPDATE_END_DATE, the
  update shaded and the market events after the paper marked.
- Figure 2: ERP(k) and VRP(k) over both samples, with the replication's
  parameters held fixed (out of sample after 2008, the paper's convention) and
  with every parameter re-estimated through UPDATE_END_DATE (robustness).
- Figure 6: the time-of-day factor, the paper's, ours on the replication and
  ours re-estimated on the update.
- update_summary.csv and update_macros.tex: the numbers the README and the
  report quote for "did the paper's results hold up?", and the values the update
  bars' data tests (test_p_update.py) check.

Run ``python update_exhibits.py`` (``doit update``) after the update is built.
"""

import re
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

from chart_text import long_date
from estimate_q_tails import LATEX_LABELS
from jump_intensities import JUMP_SIZES, jump_size_label
from plot_figure2 import PAPER_MEDIAN_ERP
from plot_figure6 import (
    GRID_COLOR,
    OURS_COLOR,
    PAPER_COLOR,
    PAPER_CURVE_PATH,
    TEXT_SECONDARY,
    figure6_data,
    figure6_summary,
    plot_figure6,
    plot_figure6_html,
)
from samples import REPLICATION, UPDATE, join_samples
from settings import config

DATA_DIR = Path(config("DATA_DIR"))
OUTPUT_DIR = Path(config("OUTPUT_DIR"))

# Colors: the dataviz reference palette's categorical slots 1-3 (Figure 6's two
# plus green), validated together for color-vision deficiency on white.
SERIES_1, SERIES_2, SERIES_3 = OURS_COLOR, PAPER_COLOR, "#00b894"
UPDATE_SHADE = "0.93"
# The market events after the paper: the windows the held-up tests check
# (test_update_held_up.py; a test keeps the two equal), and a day to mark in each.
SPIKE_QUANTILE = 0.90
EVENT_WINDOWS = {
    "Feb 2018 (volatility spike)": ("2018-02-01", "2018-02-28"),
    "Mar 2020 (COVID crash)": ("2020-02-20", "2020-04-30"),
    "Aug 2024 (carry-trade unwind)": ("2024-08-01", "2024-08-31"),
}
EVENTS = {
    "Feb 2018": pd.Timestamp("2018-02-05"),
    "Mar 2020": pd.Timestamp("2020-03-16"),
    "Aug 2024": pd.Timestamp("2024-08-05"),
}
# The day the update bars' realized-variance check reads (test_p_update.py's
# ANCHOR_DAY; a test keeps the two equal).
RV_ANCHOR_DAY = "2020-03-16"


def compare_samples(
    replication: pd.DataFrame,
    update: pd.DataFrame,
    keys: list[str],
    value: str,
    paper: tuple[str, str],
    std_error: str = "std_error",
) -> pd.DataFrame:
    """
    One table with the paper's, the replication's and the update's estimates.

    Inputs:
        replication (pd.DataFrame): the replication's table (with the paper's columns)
        update (pd.DataFrame): the update's table, with the same keys
        keys (list[str]): the columns that identify a row
        value (str): the estimate's column
        paper (tuple[str, str]): the paper's estimate and standard-error columns
        std_error (str): the standard-error column of both samples

    Returns (pd.DataFrame): keys, then paper, replication, update and their standard errors; ValueError if rows differ.
    """
    rep_keys = set(map(tuple, replication[keys].to_numpy()))
    upd_keys = set(map(tuple, update[keys].to_numpy()))
    if rep_keys != upd_keys:
        raise ValueError(f"rows differ between samples: {sorted(rep_keys ^ upd_keys)}")
    rep = replication[[*keys, *paper, value, std_error]].rename(
        columns={
            paper[0]: "paper",
            paper[1]: "paper_std_error",
            value: "replication",
            std_error: "replication_std_error",
        }
    )
    upd = update[[*keys, value, std_error]].rename(
        columns={value: "update", std_error: "update_std_error"}
    )
    return rep.merge(upd, on=keys, how="left", validate="one_to_one")


def number(x: float) -> str:
    """
    A table entry: four decimals like the paper, scientific notation below 1e-4.

    Inputs:
        x (float): the value

    Returns (str): the formatted value ("--" for NaN).
    """
    if np.isnan(x):
        return "--"
    if x == 0 or abs(x) >= 1e-4:
        return f"{x:.4f}"
    mantissa, exponent = f"{x:.1e}".split("e")
    return rf"${mantissa} \times 10^{{{int(exponent)}}}$"


def table7_update_latex(comparison: pd.DataFrame, replication: str, update: str) -> str:
    """
    LaTeX tabular of Table 7: the paper's, the replication's and the update's estimates.

    Inputs:
        comparison (pd.DataFrame): compare_samples output of the two Table 7 files
        replication (str): the replication's estimation window, for the header
        update (str): the update's estimation window, for the header

    Returns (str): the tabular.
    """
    lines = [
        r"\begin{tabular}{lcccccc}",
        r"\toprule",
        (
            r" & \multicolumn{2}{c}{Paper (Table 7)} & \multicolumn{2}{c}{Replication}"
            r" & \multicolumn{2}{c}{Update} \\"
        ),
        (
            r" & \multicolumn{2}{c}{Jan 1996 -- Jun 2007}"
            rf" & \multicolumn{{2}}{{c}}{{{replication}}}"
            rf" & \multicolumn{{2}}{{c}}{{{update}}} \\"
        ),
        r"\cmidrule(lr){2-3} \cmidrule(lr){4-5} \cmidrule(lr){6-7}",
        r"Parameter & Est. & S.e. & Est. & S.e. & Est. & S.e. \\",
        r"\midrule",
    ]
    for side, title in [("left", "Left tail"), ("right", "Right tail")]:
        lines.append(rf"\multicolumn{{7}}{{l}}{{\textit{{{title}}}}} \\")
        for _, r in comparison[comparison["side"] == side].iterrows():
            cells = [
                number(r[c])
                for c in (
                    "paper", "paper_std_error", "replication",
                    "replication_std_error", "update", "update_std_error",
                )
            ]  # fmt: skip
            lines.append(
                f"{LATEX_LABELS[(side, r['parameter'])]} & {' & '.join(cells)} \\\\"
            )
    lines += [r"\bottomrule", r"\end{tabular}", ""]
    return "\n".join(lines)


def table1_update_latex(comparison: pd.DataFrame, panel_titles: dict[str, str]) -> str:
    """
    LaTeX tabular of Table 1: per measure (Q, P), the paper's, replication's and update's intensities.

    Inputs:
        comparison (pd.DataFrame): compare_samples output of the two Table 1 files
        panel_titles (dict[str, str]): the title of each measure's panel ("Q", "P")

    Returns (str): the tabular.
    """

    def cell(r: pd.Series, column: str) -> str:
        if np.isnan(r[column]):
            return "--"
        return f"{number(r[column])} ({number(r[f'{column}_std_error'])})"

    rows = comparison.set_index(["measure", "side", "move"])
    lines = [
        r"\begin{tabular}{lccc}",
        r"\toprule",
        r"Jump size & Paper & Replication & Update \\",
    ]
    for panel, measure in (("A", "Q"), ("B", "P")):
        lines += [
            r"\midrule",
            rf"\multicolumn{{4}}{{l}}{{\textit{{Panel {panel}: {panel_titles[measure]}}}}} \\",
        ]
        for side in ("right", "left"):
            for move in JUMP_SIZES:
                r = rows.loc[(measure, side, move)]
                label = jump_size_label(side, move).replace(" ", "").replace("%", r"\%")
                lines.append(
                    f"${label}$ & {cell(r, 'paper')} & {cell(r, 'replication')}"
                    f" & {cell(r, 'update')} \\\\"
                )
    lines += [r"\bottomrule", r"\end{tabular}", ""]
    return "\n".join(lines)


def axis_limits(
    paper_limits: tuple[float, float], values: pd.Series
) -> tuple[float, float]:
    """
    The paper's axis range, widened if the data go beyond it (never hide data).

    Inputs:
        paper_limits (tuple[float, float]): the paper's axis range
        values (pd.Series): the plotted values

    Returns (tuple[float, float]): the axis range.
    """
    lo, hi = paper_limits
    span = hi - lo
    return (
        min(lo, float(values.min()) - 0.03 * span),
        max(hi, float(values.max()) + 0.03 * span),
    )


def label_events(axes: list[plt.Axes]) -> None:
    """
    Mark the events after the paper: a dotted line on every panel, names above the first.

    Inputs:
        axes (list[plt.Axes]): the panels, top first

    Returns (None): draws on the axes.
    """
    for ax in axes:
        for day in EVENTS.values():
            ax.axvline(
                day, color=TEXT_SECONDARY, linewidth=0.6, linestyle=":", zorder=1
            )
    above = axes[0].get_xaxis_transform()  # x in dates, y in axes fraction
    for name, day in EVENTS.items():
        axes[0].text(
            day, 1.02, name, transform=above, fontsize=7, color=TEXT_SECONDARY,
            ha="center", va="bottom",
        )  # fmt: skip


def plot_figure1_update(
    measures: pd.DataFrame, update_start: pd.Timestamp
) -> plt.Figure:
    """
    Figure 1 over both samples: RT^Q, LT^Q and sqrt(QV^Q), the update shaded.

    Inputs:
        measures (pd.DataFrame): daily date, RT, LT, QV over both samples
        update_start (pd.Timestamp): the update's first day

    Returns (plt.Figure): three stacked panels in annualized percent, the paper's axes widened to fit.
    """
    series = [
        ("$RT^Q(k)$, $k = 1.1$", 100 * measures["RT"], (0, 60)),
        ("$LT^Q(k)$, $k = 0.9$", 100 * measures["LT"], (0, 60)),
        (r"$\sqrt{QV^Q}$", 100 * np.sqrt(measures["QV"]), (0, 100)),
    ]
    start, end = measures["date"].min(), measures["date"].max()
    fig, axes = plt.subplots(3, 1, figsize=(9, 7.5), sharex=True)
    for ax, (title, values, paper_limits) in zip(axes, series):
        ax.axvspan(update_start, end, color=UPDATE_SHADE, zorder=0, linewidth=0)
        ax.plot(measures["date"], values, color=SERIES_1, linewidth=0.6)
        ax.set_title(title, fontsize=11, loc="left")
        ax.set_ylim(*axis_limits(paper_limits, values))
        ax.set_xlim(start, end)
        ax.grid(color=GRID_COLOR, linewidth=0.6)
        ax.set_axisbelow(True)
        ax.set_ylabel("Annualized %", fontsize=9, color=TEXT_SECONDARY)
    label_events(list(axes))
    axes[0].text(
        update_start, axes[0].get_ylim()[1] * 0.80, " Update: after the paper",
        fontsize=8, color=TEXT_SECONDARY, va="top",
    )  # fmt: skip
    axes[-1].set_xlabel("Date")
    fig.tight_layout()
    return fig


def plot_figure2_update(
    fixed: pd.DataFrame, reestimated: pd.DataFrame, update_start: pd.Timestamp
) -> plt.Figure:
    """
    Figure 2 over both samples: the 22-day averages of ERP(k) and VRP(k).

    Inputs:
        fixed (pd.DataFrame): premia with the replication's parameters (date, erp_ma22, vrp_ma22)
        reestimated (pd.DataFrame): premia with the parameters re-estimated through the update
        update_start (pd.Timestamp): the update's first day

    Returns (plt.Figure): ERP(k) (annualized percent) over VRP(k), the paper's axes widened to fit.
    """
    end = reestimated["date"].max()
    panels = [
        ("erp", "$ERP(k)$, 22-day average", "Annualized %", 100, (0, 45)),
        ("vrp", "$VRP(k)$, 22-day average", "Variance units", 1, (-0.45, 0.0)),
    ]
    fig, axes = plt.subplots(2, 1, figsize=(9, 6), sharex=True)
    for ax, (col, title, units, scale, paper_limits) in zip(axes, panels):
        ax.axvspan(update_start, end, color=UPDATE_SHADE, zorder=0, linewidth=0)
        f = fixed.dropna(subset=[f"{col}_ma22"])
        r = reestimated.dropna(subset=[f"{col}_ma22"])
        ax.plot(
            f["date"], scale * f[f"{col}_ma22"], color=SERIES_1, linewidth=0.9,
            linestyle="-", label="Parameters fixed at the replication's (out of sample after 2008)",
        )  # fmt: skip
        ax.plot(
            r["date"], scale * r[f"{col}_ma22"], color=SERIES_2, linewidth=0.9,
            linestyle="--", label=f"Re-estimated on data through {end:%b %Y}",
        )  # fmt: skip
        ax.axhline(0, color=TEXT_SECONDARY, linewidth=0.6)
        values = pd.concat([scale * f[f"{col}_ma22"], scale * r[f"{col}_ma22"]])
        ax.set_ylim(*axis_limits(paper_limits, values))
        ax.set_xlim(min(f["date"].min(), r["date"].min()), end)
        ax.set_title(title, fontsize=11, loc="left")
        ax.set_ylabel(units, fontsize=9, color=TEXT_SECONDARY)
        ax.grid(color=GRID_COLOR, linewidth=0.6)
        ax.set_axisbelow(True)
    label_events(list(axes))
    axes[0].legend(loc="upper left", fontsize=8, frameon=False)
    axes[-1].set_xlabel("Date")
    fig.tight_layout()
    return fig


def figure6_update_data(
    replication: pd.DataFrame, update: pd.DataFrame, paper: pd.DataFrame
) -> pd.DataFrame:
    """
    The three time-of-day curves, one row per 5-minute increment.

    Inputs:
        replication (pd.DataFrame): our TOD on the replication (bar, time_et, time_cst, tod)
        update (pd.DataFrame): our TOD on the update, same format
        paper (pd.DataFrame): the digitized paper curve (bar, tod_paper)

    Returns (pd.DataFrame): bar, time_et, time_cst, tod, tod_update (NaN where missing), tod_paper.
    """
    out = replication.merge(
        update[["bar", "time_et", "tod"]].rename(columns={"tod": "tod_update"}),
        on=["bar", "time_et"],
        how="left",
        validate="one_to_one",
    )
    return out.merge(paper[["bar", "tod_paper"]], on="bar", how="left")


def plot_figure6_update(
    data: pd.DataFrame, replication_label: str, update_label: str
) -> plt.Figure:
    """
    Figure 6 with the update: the replication's figure plus our update curve.

    Inputs:
        data (pd.DataFrame): the output of figure6_update_data
        replication_label (str): legend label of our replication curve
        update_label (str): legend label of our update curve

    Returns (plt.Figure): the figure.
    """
    fig = plot_figure6(data, replication_label)
    ax = fig.axes[0]
    ax.plot(
        data["bar"], data["tod_update"], color=SERIES_3, linewidth=1.5,
        linestyle=(0, (1, 1)), label=update_label,
    )  # fmt: skip
    ax.legend(frameon=False, loc="upper center", fontsize=9)
    return fig


def shade_update_html(
    fig: go.Figure, update_start: pd.Timestamp, end: pd.Timestamp
) -> None:
    """
    Shade the update and mark the events on every panel of an interactive time chart.

    Inputs:
        fig (go.Figure): the chart
        update_start (pd.Timestamp): the update's first day
        end (pd.Timestamp): the last plotted day

    Returns (None): adds the shapes to fig.
    """
    for title in fig.layout.annotations:  # the panel titles, to the left
        title.update(x=0, xanchor="left")
    fig.add_vrect(
        x0=update_start, x1=end, fillcolor="#ededed", line_width=0, layer="below",
        row="all", col=1,
    )  # fmt: skip
    fig.add_annotation(  # inside the top panel, at the shaded area's top-left corner
        x=update_start, y=0.98, xref="x", yref="y domain",
        text=" Update: after the paper",
        showarrow=False, xanchor="left", yanchor="top",
        font={"size": 10, "color": TEXT_SECONDARY},
    )  # fmt: skip
    for name, day in EVENTS.items():
        fig.add_vline(
            x=day,
            line_dash="dot",
            line_width=1,
            line_color=TEXT_SECONDARY,
            row="all",
            col=1,
        )
        fig.add_annotation(
            x=day, y=1, yref="paper", text=name, showarrow=False, textangle=-90,
            xanchor="right", yanchor="top", font={"size": 10, "color": TEXT_SECONDARY},
        )  # fmt: skip


def figure1_update_html(
    measures: pd.DataFrame, update_start: pd.Timestamp
) -> go.Figure:
    """
    Interactive Figure 1 over both samples, for the site.

    Inputs:
        measures (pd.DataFrame): daily date, RT, LT, QV over both samples
        update_start (pd.Timestamp): the update's first day

    Returns (go.Figure): three stacked panels in annualized percent.
    """
    series = [
        ("RT^Q (k = 1.1)", 100 * measures["RT"]),
        ("LT^Q (k = 0.9)", 100 * measures["LT"]),
        ("sqrt(QV^Q)", 100 * np.sqrt(measures["QV"])),
    ]
    fig = make_subplots(
        rows=3, cols=1, shared_xaxes=True, vertical_spacing=0.06,
        subplot_titles=[name for name, _ in series],
    )  # fmt: skip
    for row, (name, values) in enumerate(series, start=1):
        fig.add_scatter(
            x=measures["date"], y=values, name=name, mode="lines",
            line={"color": SERIES_1, "width": 1}, row=row, col=1,
            hovertemplate="%{x|%b %d, %Y}: %{y:.1f}%<extra>" + name + "</extra>",
        )  # fmt: skip
        fig.update_yaxes(title_text="Annualized %", rangemode="tozero", row=row, col=1)
    shade_update_html(fig, update_start, measures["date"].max())
    fig.update_layout(  # no height: the chart fills its frame (the site's is 500px)
        template="plotly_white", showlegend=False, hovermode="x",
        margin={"t": 40, "b": 30, "l": 60, "r": 20},
    )  # fmt: skip
    return fig


def figure2_update_html(
    fixed: pd.DataFrame, reestimated: pd.DataFrame, update_start: pd.Timestamp
) -> go.Figure:
    """
    Interactive Figure 2 over both samples, for the site.

    Inputs:
        fixed (pd.DataFrame): premia with the replication's parameters (date, erp_ma22, vrp_ma22)
        reestimated (pd.DataFrame): premia re-estimated through the update
        update_start (pd.Timestamp): the update's first day

    Returns (go.Figure): ERP(k) (annualized %) and VRP(k), 22-day averages.
    """
    end = reestimated["date"].max()
    fig = make_subplots(
        rows=2, cols=1, shared_xaxes=True, vertical_spacing=0.08,
        subplot_titles=["ERP(k), 22-day average (annualized %)", "VRP(k), 22-day average"],
    )  # fmt: skip
    lines = [
        (fixed, "Parameters fixed at the replication's", SERIES_1, "solid"),
        (reestimated, f"Re-estimated through {end:%b %Y}", SERIES_2, "dash"),
    ]
    for row, (col, scale, fmt) in enumerate(
        [("erp", 100, ".2f"), ("vrp", 1, ".3f")], start=1
    ):
        for frame, label, color, dash in lines:
            d = frame.dropna(subset=[f"{col}_ma22"])
            fig.add_scatter(
                x=d["date"], y=scale * d[f"{col}_ma22"], name=label, mode="lines",
                line={"color": color, "width": 1.2, "dash": dash}, legendgroup=label,
                showlegend=row == 1, row=row, col=1,
                hovertemplate="%{x|%b %d, %Y}: %{y:" + fmt + "}<extra>" + label + "</extra>",
            )  # fmt: skip
        fig.add_hline(y=0, line_color=TEXT_SECONDARY, line_width=1, row=row, col=1)
    shade_update_html(fig, update_start, end)
    fig.update_layout(
        template="plotly_white", hovermode="x", legend={"orientation": "h", "y": -0.12},
        margin={"t": 40, "b": 30, "l": 60, "r": 20},
    )  # fmt: skip
    return fig


def figure6_update_html(
    data: pd.DataFrame, replication_label: str, update_label: str
) -> go.Figure:
    """
    Interactive Figure 6 with the update: the replication's chart plus our update curve.

    Inputs:
        data (pd.DataFrame): the output of figure6_update_data
        replication_label (str): legend label of our replication curve
        update_label (str): legend label of our update curve

    Returns (go.Figure): the three time-of-day curves.
    """
    fig = plot_figure6_html(data, replication_label, caption="")
    fig.add_scatter(
        x=data["bar"], y=data["tod_update"], name=update_label, mode="lines",
        line={"color": SERIES_3, "width": 2, "dash": "dot"},
        customdata=data[["time_et", "time_cst"]].to_numpy(),
        hovertemplate=fig.data[0].hovertemplate,
    )  # fmt: skip
    fig.update_layout(
        title_text="",  # the site's page names the chart; a title here hits the legend
        margin={"t": 100, "b": 60},  # room for the three-row legend; no caption below
    )
    return fig


def event_slug(name: str) -> str:
    """
    A letters-only key for an event, for macro names: "Mar 2020 (COVID crash)" -> "covid_crash".

    Inputs:
        name (str): the event's name in EVENT_WINDOWS

    Returns (str): the words in parentheses, lower case, joined by "_".
    """
    return "_".join(re.findall(r"[a-z]+", name.split("(")[1].lower()))


def update_summary(measures: pd.DataFrame, premia: pd.DataFrame) -> pd.Series:
    """
    The statistics the held-up tests check, over the update, for the README and report.

    Inputs:
        measures (pd.DataFrame): the update's daily date, RT, LT
        premia (pd.DataFrame): the update's premia with fixed parameters (erp, vrp and parts)

    Returns (pd.Series): the statistics by name (see the comments below).
    """
    # n_option_days, share_lt_above_rt; lt_peak (highest LT, annualized percent);
    # lt_peak_ratio_<event> and erp_peak_ratio_<event>:
    # the highest day in the event's window over the update's 90th percentile;
    # mean_erp, median_erp, share_erp_positive, mean_vrp, share_vrp_negative;
    # erp_p_to_q, vrp_p_to_q: mean size of the P part over the Q part.
    out = {
        "n_option_days": len(measures),
        "share_lt_above_rt": float((measures["LT"] > measures["RT"]).mean()),
        "lt_peak": 100 * measures["LT"].max(),
    }
    for column, frame in (("LT", measures), ("erp", premia)):
        threshold = frame[column].quantile(SPIKE_QUANTILE)
        for name, (start, end) in EVENT_WINDOWS.items():
            inside = frame["date"].between(pd.Timestamp(start), pd.Timestamp(end))
            peak = frame.loc[inside, column].max()
            out[f"{column.lower()}_peak_ratio_{event_slug(name)}"] = peak / threshold
    p = premia.dropna(subset=["erp", "vrp"])
    out.update(
        {
            "mean_erp": p["erp"].mean(),
            "median_erp": p["erp"].median(),
            "share_erp_positive": float((p["erp"] > 0).mean()),
            "mean_vrp": p["vrp"].mean(),
            "share_vrp_negative": float((p["vrp"] < 0).mean()),
        }
    )
    for premium in ("erp", "vrp"):
        p_size = (p[f"{premium}_p_left"].abs() + p[f"{premium}_p_right"].abs()).mean()
        q_size = (p[f"{premium}_q_left"].abs() + p[f"{premium}_q_right"].abs()).mean()
        out[f"{premium}_p_to_q"] = p_size / q_size
    return pd.Series(out)


def five_minute_returns(clean: pd.DataFrame) -> pd.Series:
    """
    Log 5-minute returns within each day of a clean bar grid.

    Inputs:
        clean (pd.DataFrame): clean bars (date, timestamp, close, n_trades)

    Returns (pd.Series): returns indexed by (date, position), first bar of each day dropped.
    """
    return clean.groupby("date")["close"].apply(lambda p: np.log(p).diff().dropna())


def spy_data_checks(
    clean: pd.DataFrame, crsp: pd.DataFrame, anchor_day: str = RV_ANCHOR_DAY
) -> pd.Series:
    """
    What the update bars' data tests check: bad prints, TAQ against CRSP, a known spike.

    Inputs:
        clean (pd.DataFrame): clean update bars (date, timestamp, close, n_trades)
        crsp (pd.DataFrame): CRSP's daily SPY records (date, prc; a negative prc is
            a bid-ask average, so its absolute value is the price)
        anchor_day (str): the day whose realized variance is compared with the median

    Returns (pd.Series): max_five_minute_move (absolute log return),
        taq_crsp_median_gap and taq_crsp_max_gap (TAQ's price at the NYSE close
        against CRSP's, absolute share), anchor_rv_multiple (the anchor day's
        realized variance over the median day's).
    """
    from clean_taq import session_closes

    r = five_minute_returns(clean)
    rv = r.groupby(level=0).apply(lambda x: (x**2).sum())
    closes = session_closes(pd.DatetimeIndex(clean["date"].unique()))
    at_close = clean[clean["timestamp"].isin(closes.values)].set_index("date")["close"]
    crsp_close = crsp.set_index("date")["prc"].abs()
    gap = (at_close / crsp_close.reindex(at_close.index) - 1).abs().dropna()
    return pd.Series(
        {
            "max_five_minute_move": r.abs().max(),
            "taq_crsp_median_gap": gap.median(),
            "taq_crsp_max_gap": gap.max(),
            "anchor_rv_multiple": rv.loc[anchor_day] / rv.median(),
        }
    )


# How the report quotes each statistic: (name pattern, scale, decimals). Shares,
# premia and returns are fractions in update_summary.csv and percent in the report.
MACRO_FORMATS = [
    (r"share_.*", 100, 1),
    (r"(mean|median)_erp.*|max_five_minute_move", 100, 1),
    (r".*_p_to_q|taq_crsp_.*_gap", 100, 2),
    (r".*_peak_ratio_.*", 1, 1),
    (r"anchor_rv_multiple|lt_peak", 1, 0),
    (r"(xi|rate)_(left|right)|vix_.*|mean_vrp", 1, 3),
    (r"tod_.*|p_xi_.*", 1, 2),
]


def macro_text(key: str, value: object) -> str:
    """
    A statistic as the report quotes it (see MACRO_FORMATS).

    Inputs:
        key (str): the statistic's name in update_summary.csv
        value (object): its value

    Returns (str): the formatted number; a negative one inside \\ensuremath, shares
        without a trailing ".0" (100, not 100.0).
    """
    for pattern, scale, decimals in MACRO_FORMATS:
        if re.fullmatch(pattern, key):
            text = f"{scale * float(value):.{decimals}f}"
            if key.startswith("share_"):
                text = text.removesuffix(".0")
            return rf"\ensuremath{{{text}}}" if text.startswith("-") else text
    if isinstance(value, (int, np.integer)) or (
        isinstance(value, (float, np.floating)) and float(value).is_integer()
    ):
        return f"{int(value):,}"  # a mixed Series stores counts as floats
    if isinstance(value, (float, np.floating)) and abs(value) >= 100:
        return f"{value:,.0f}"
    if isinstance(value, (float, np.floating)):
        return f"{value:.3g}"
    return str(value)


def latex_macros(summary: pd.Series) -> str:
    """
    One LaTeX command per statistic, \\Update<Name>, for the report.

    Inputs:
        summary (pd.Series): statistic name -> value

    Returns (str): the \\newcommand lines.
    """
    lines = []
    for key, value in summary.items():
        parts = [w.capitalize() for w in str(key).split("_")]
        lines.append(
            rf"\newcommand{{\Update{''.join(parts)}}}{{{macro_text(key, value)}}}"
        )
    return "\n".join(lines) + "\n"


def date_macros(dates: dict[str, pd.Timestamp]) -> str:
    """
    One LaTeX command per date, \\Update<Name>Date, for the report.

    Inputs:
        dates (dict[str, pd.Timestamp]): name (snake case) -> date

    Returns (str): the \\newcommand lines, dates as "August 29, 2025".
    """
    lines = []
    for key, day in dates.items():
        name = "".join(w.capitalize() for w in key.split("_"))
        lines.append(rf"\newcommand{{\Update{name}Date}}{{{long_date(day)}}}")
    return "\n".join(lines) + "\n"


def window_label(start: pd.Timestamp, end: pd.Timestamp) -> str:
    """
    A sample window for headers and legends: "Jan 1996 -- Aug 2025".

    Inputs:
        start (pd.Timestamp): first day
        end (pd.Timestamp): last day

    Returns (str): month and year of each, joined by an en dash (LaTeX).
    """
    return f"{start:%b %Y} -- {end:%b %Y}"


def save_figure(fig: plt.Figure, stem: Path) -> None:
    """
    Save a figure as PNG (200 dpi) and PDF, and close it.

    Inputs:
        fig (plt.Figure): the figure
        stem (Path): the path without extension

    Returns (None): writes stem.png and stem.pdf.
    """
    fig.savefig(stem.with_suffix(".png"), dpi=200)
    fig.savefig(stem.with_suffix(".pdf"))
    plt.close(fig)


def build_update_exhibits(
    data_dir: Path = DATA_DIR, output_dir: Path = OUTPUT_DIR
) -> pd.Series:
    """
    Write every update exhibit from the files the update built.

    Inputs:
        data_dir (Path): the data folder
        output_dir (Path): the output folder

    Returns (pd.Series): the summary written to update_summary.csv.
    """
    from estimate_p_tails import load_p_tail_parameters
    from jump_risk_premia import load_jump_risk_premia
    from pull_crsp_spy import load_crsp_spy
    from pull_fred import load_vix
    from realized_measures import load_p_panel
    from risk_neutral_measures import (
        load_full_risk_neutral_measures,
        load_risk_neutral_measures,
    )

    output_dir.mkdir(parents=True, exist_ok=True)
    start = UPDATE.data_start

    # Figure 1
    measures = load_full_risk_neutral_measures(data_dir)
    save_figure(plot_figure1_update(measures, start), output_dir / "figure1_update")
    figure1_update_html(measures, start).write_html(
        output_dir / "figure1_update.html", include_plotlyjs=True, default_height="100%"
    )

    # Figure 2: fixed parameters over both samples, and re-estimated
    update_premia = pd.read_parquet(
        UPDATE.path(data_dir, "jump_risk_premia", "parquet")
    )
    fixed = join_samples(load_jump_risk_premia(data_dir), update_premia)
    reestimated = pd.read_parquet(
        data_dir / "jump_risk_premia_update_reestimated.parquet"
    )
    save_figure(
        plot_figure2_update(fixed, reestimated, start), output_dir / "figure2_update"
    )
    figure2_update_html(fixed, reestimated, start).write_html(
        output_dir / "figure2_update.html", include_plotlyjs=True, default_height="100%"
    )

    # Figure 6
    replication_panel, update_panel = (
        load_p_panel(data_dir),
        load_p_panel(data_dir, update=True),
    )
    paper_curve = pd.read_csv(PAPER_CURVE_PATH)
    tod = figure6_update_data(replication_panel.tod, update_panel.tod, paper_curve)
    labels = (
        f"Ours: SPY, {window_label(REPLICATION.p_estimation_start, REPLICATION.p_estimation_end)}",
        f"Ours: SPY, {window_label(update_panel.daily['date'].min(), update_panel.daily['date'].max())}",
    )
    labels = tuple(label.replace(" -- ", " – ") for label in labels)
    save_figure(plot_figure6_update(tod, *labels), output_dir / "figure6_update")
    figure6_update_html(tod, *labels).write_html(
        output_dir / "figure6_update.html", include_plotlyjs=True, default_height="100%"
    )

    # Tables 7 and 1
    t7 = compare_samples(
        pd.read_csv(output_dir / "table7_q_tail_parameters.csv"),
        pd.read_csv(UPDATE.path(output_dir, "table7_q_tail_parameters", "csv")),
        keys=["side", "parameter"],
        value="estimate",
        paper=("paper_estimate", "paper_std_error"),
    )
    t7.to_csv(output_dir / "table7_update.csv", index=False)
    q_rep = window_label(pd.Timestamp("1996-01-01"), REPLICATION.q_estimation_end)
    q_upd = window_label(pd.Timestamp("1996-01-01"), measures["date"].max())
    (output_dir / "table7_update.tex").write_text(table7_update_latex(t7, q_rep, q_upd))
    t1 = compare_samples(
        pd.read_csv(output_dir / "table1_jump_intensities.csv"),
        pd.read_csv(UPDATE.path(output_dir, "table1_jump_intensities", "csv")),
        keys=["measure", "side", "move"],
        value="intensity",
        paper=("paper", "paper_std_error"),
    )
    t1.to_csv(output_dir / "table1_update.csv", index=False)
    p_rep = window_label(REPLICATION.p_estimation_start, REPLICATION.p_estimation_end)
    p_upd = window_label(UPDATE.p_estimation_start, update_panel.daily["date"].max())
    titles = {
        "Q": rf"under $\mathbb{{Q}}$ (replication {q_rep}; update {q_upd})",
        "P": rf"under $\mathbb{{P}}$ (replication {p_rep}; update {p_upd})",
    }
    (output_dir / "table1_update.tex").write_text(table1_update_latex(t1, titles))

    # Summary for the README and report
    p_tails = load_p_tail_parameters(data_dir, UPDATE)
    update_measures = load_risk_neutral_measures(data_dir, UPDATE)
    summary = update_summary(update_measures, update_premia)
    vix = update_measures.merge(load_vix(data_dir, UPDATE), on="date").dropna(
        subset=["VIX"]
    )
    vol = 100 * np.sqrt(vix["QV"])
    t7i = t7.set_index(["side", "parameter"])
    q_falls = t1[(t1["measure"] == "Q") & (t1["side"] == "left")].set_index("move")
    p_falls = t1[(t1["measure"] == "P") & (t1["side"] == "left")].set_index("move")
    rep_premia = load_jump_risk_premia(data_dir).dropna(subset=["erp"])
    summary = pd.concat(
        [
            summary,
            pd.Series(
                {
                    "vix_correlation": vol.corr(vix["VIX"]),
                    "vix_median_ratio": (vol / vix["VIX"]).median(),
                    "median_bus_days": update_measures[
                        "bus_days_to_settlement"
                    ].median(),
                    "xi_left": t7i.loc[("left", "xi"), "update"],
                    "xi_right": t7i.loc[("right", "xi"), "update"],
                    "rate_left": t7i.loc[("left", "rate"), "update"],
                    "rate_right": t7i.loc[("right", "rate"), "update"],
                    "min_q_to_p_falls": (q_falls["update"] / p_falls["update"]).min(),
                    "mean_erp_reestimated": reestimated.loc[
                        reestimated["date"] >= start, "erp"
                    ].mean(),
                    "mean_erp_replication": rep_premia["erp"].mean(),
                    # the paper's median daily ERP(k), Jan 1996 - Jun 2007 (Section V.A)
                    "median_erp_paper": PAPER_MEDIAN_ERP / 100,
                }
            ),
            spy_data_checks(
                pd.read_parquet(Path(data_dir) / "taq" / "spy_bars_5min_update.parquet"),
                load_crsp_spy(data_dir),
            ),
            # Figure 6 on the update alone, as the replication's figure6_summary.tex
            figure6_summary(figure6_data(update_panel.tod, paper_curve))[
                ["open_tod", "midday_min", "correlation"]
            ].rename(lambda k: "tod_" + k.removesuffix("_tod")),
            pd.Series(
                {f"p_xi_{side}": p_tails[(side, "xi")] for side in ("left", "right")}
            ),
        ]
    )
    summary.rename("value").to_csv(
        output_dir / "update_summary.csv", index_label="statistic"
    )
    dates = {
        "end": update_measures["date"].max(),
        "lt_peak": update_measures.loc[update_measures["LT"].idxmax(), "date"],
        "rv_anchor": pd.Timestamp(RV_ANCHOR_DAY),
    }
    (output_dir / "update_macros.tex").write_text(
        latex_macros(summary) + date_macros(dates)
    )
    return summary


if __name__ == "__main__":
    summary = build_update_exhibits()
    print(summary.to_string(float_format="{:.4g}".format))
