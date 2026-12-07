"""The live monitor's exhibits for the report: its index beside the replication's.

The report's extension section needs the monitor's numbers and a comparison with the
replication's Investor Fears Index, none of which the validation script writes. This
module reads the files the pipeline already produces and writes:

- ``_output/monitor_comparison.csv/.tex``: the index of the replication (SPX options
  and SPY, October 2003 to December 2008, the days with a P part) and of the monitor
  (E-mini options and futures, ``LIVE_START_DATE`` to ``LIVE_BACKFILL_END_DATE``) side
  by side: its level, its worst day, and how small the P part is next to the Q part.
- ``_output/monitor_fi.png/.pdf``: both daily indexes with their 22-day moving
  averages on one vertical axis.
- ``_output/monitor_macros.tex``: the numbers the report's text quotes, from the
  history, the validation table (``monitor_checks.csv``) and the E-mini filter counts.

Both indexes are the paper's eq. (32), ``FI = (P left - Q left) - (P right - Q
right)``; the replication's is built from the ``vrp_*`` columns of
``jump_risk_premia.parquet``.

Each macro is ``\\newcommand{\\Name}{value}`` with a letters-only name.
"""

import re
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from monitor_measures import HISTORY_PATH
from monitor_tolerances import MAX_PARITY_GAP
from report_macros import count, macro_lines, number
from settings import config

DATA_DIR = Path(config("DATA_DIR"))
OUTPUT_DIR = Path(config("OUTPUT_DIR"))
CHECKS_PATH = OUTPUT_DIR / "monitor_checks.csv"
FILTER_COUNTS_PATH = OUTPUT_DIR / "databento_filter_counts.csv"
PREMIA_PATH = DATA_DIR / "jump_risk_premia.parquet"
COMPARISON_STEM = OUTPUT_DIR / "monitor_comparison"
FIGURE_STEM = OUTPUT_DIR / "monitor_fi"
MACROS_PATH = OUTPUT_DIR / "monitor_macros.tex"
REPLICATION_BLUE, MONITOR_ORANGE = "#2a78d6", "#eb6834"


def replication_index(premia):
    """The replication's daily index and its parts, on the days that have a P part.

    Inputs:
        premia (pd.DataFrame): ``jump_risk_premia.parquet`` (date, vrp_p_left, vrp_q_left,
            vrp_p_right, vrp_q_right, vrp_left, vrp_right)

    Returns (pd.DataFrame): date, fi, fi_ma22 and the four parts, as the monitor's history.
    """
    days = premia.dropna(subset=["vrp_p_left"]).sort_values("date")
    out = days[["date", "vrp_p_left", "vrp_q_left", "vrp_p_right", "vrp_q_right"]]
    out = out.reset_index(drop=True)
    out["fi"] = (out["vrp_p_left"] - out["vrp_q_left"]) - (
        out["vrp_p_right"] - out["vrp_q_right"]
    )
    out["fi_ma22"] = out["fi"].rolling(22, min_periods=22).mean()
    return out


def date_text(day):
    """A date as it reads in the text: August 1, 2025."""
    day = pd.Timestamp(day)
    return f"{day:%B} {day.day}, {day.year}"


def month_text(day):
    """A month as it reads in the text: October 2003."""
    return f"{pd.Timestamp(day):%B %Y}"


def month_list(days):
    """Months of the given dates, in order, as text: 'May 2007 and September 2008'."""
    months = list(dict.fromkeys(month_text(d) for d in sorted(days)))
    if len(months) <= 1:
        return "".join(months)
    return ", ".join(months[:-1]) + " and " + months[-1]


def index_summary(index):
    """The comparison's rows for one index: days, level, worst day, P part against Q."""
    worst = index.loc[index["fi"].idxmin()]
    return {
        "days": len(index),
        "start": index["date"].min(),
        "end": index["date"].max(),
        "median": float(index["fi"].median()),
        "worst": float(worst["fi"]),
        "worst_date": worst["date"],
        "share_positive": float((index["fi"] > 0).mean()),
        "q_left": float(index["vrp_q_left"].median()),
        "q_right": float(index["vrp_q_right"].median()),
        "p_share_left": float(index["vrp_p_left"].sum() / index["vrp_q_left"].sum()),
        "p_share_right": float(index["vrp_p_right"].sum() / index["vrp_q_right"].sum()),
    }


def comparison_table(replication, monitor):
    """The replication's index and the monitor's, one row per property."""
    r, m = index_summary(replication), index_summary(monitor)

    def window(s):
        return f"{s['start']:%b %Y} -- {s['end']:%b %Y}"

    def worst(s):
        return f"{s['worst']:.3f} ({s['worst_date']:%b %d, %Y})"

    rows = [
        ("Options", "SPX (OptionMetrics)", "E-mini S\\&P 500 (Databento)"),
        ("High-frequency prices", "SPY (TAQ)", "E-mini futures (Databento)"),
        ("Window", window(r), window(m)),
        ("Trading days", f"{r['days']:,}", f"{m['days']:,}"),
        ("Median daily index", f"{r['median']:.4f}", f"{m['median']:.4f}"),
        ("Lowest day", worst(r), worst(m)),
        ("Days with a positive index", f"{r['share_positive']:.1%}", f"{m['share_positive']:.1%}"),
        ("Median Q left part", f"{r['q_left']:.4f}", f"{m['q_left']:.4f}"),
        ("Median Q right part", f"{r['q_right']:.5f}", f"{m['q_right']:.5f}"),
        ("P part as a share of the Q part, left", f"{r['p_share_left']:.4%}", f"{m['p_share_left']:.4%}"),
        ("P part as a share of the Q part, right", f"{r['p_share_right']:.2%}", f"{m['p_share_right']:.2%}"),
    ]  # fmt: skip
    return pd.DataFrame(rows, columns=["", "Replication", "Monitor"])


def write_comparison(table):
    """Save the comparison as CSV and as a LaTeX tabular."""
    table.to_csv(COMPARISON_STEM.with_suffix(".csv"), index=False)
    # the CSV keeps plain text; the LaTeX version escapes % and uses a true minus sign
    latex = table.replace(r"%", r"\%", regex=True)
    latex = latex.replace(r"(^|\()-(?=\d)", r"\g<1>$-$", regex=True)
    latex.to_latex(
        COMPARISON_STEM.with_suffix(".tex"),
        index=False,
        escape=False,
        column_format="p{6.2cm}p{4.4cm}p{4.4cm}",
    )


def plot_indexes(replication, monitor):
    """Both daily indexes and their 22-day averages, side by side on one axis."""
    fig, axes = plt.subplots(
        1, 2, figsize=(10, 3.8), sharey=True, gridspec_kw={"wspace": 0.06}
    )
    panels = [
        (axes[0], replication, REPLICATION_BLUE, "(a) Replication: SPX options and SPY"),
        (axes[1], monitor, MONITOR_ORANGE, "(b) Monitor: E-mini options and futures"),
    ]  # fmt: skip
    for ax, index, color, title in panels:
        ax.plot(index["date"], index["fi"], color=color, alpha=0.35, linewidth=0.8,
                label="daily")  # fmt: skip
        ax.plot(index["date"], index["fi_ma22"], color=color, linewidth=1.8,
                label="22-day average")  # fmt: skip
        ax.axhline(0, color="0.25", linewidth=0.8)
        ax.set_title(title, fontsize=10, loc="left")
        ax.grid(alpha=0.3, linewidth=0.6)
        ax.legend(frameon=False, fontsize=8, loc="lower left")
        for side in ("top", "right"):
            ax.spines[side].set_visible(False)
    axes[0].set_ylabel("Investor Fears Index")
    fig.autofmt_xdate()
    return fig


def check_macros(checks):
    """The validation table's numbers, read back from ``monitor_checks.csv``.

    Inputs:
        checks (pd.DataFrame): Check, Result, Tolerance, Met as ``validate_monitor`` writes them
    """

    def result(prefix):
        row = checks[checks["Check"].str.startswith(prefix)]
        if len(row) != 1:
            raise ValueError(
                f"expected one check starting {prefix!r}, found {len(row)}"
            )
        return str(row.iloc[0]["Result"])

    def find(pattern, text):
        found = re.search(pattern, text)
        if found is None:
            raise ValueError(f"{pattern!r} not in {text!r}")
        return found.groups()

    share, days, median_gap, largest_gap = find(
        r"([\d.]+)% of (\d+) days; median gap ([\d.]+)%, largest ([\d.]+)%",
        result("Parity forward"),
    )
    cv_check = checks[
        checks["Check"].str.contains("E-mini against SPY: correlation \\(")
    ]
    (cv_days,) = find(r"\((\d+) days\)", cv_check.iloc[0]["Check"])
    rolls, n_rolls, roll_min, roll_max = find(
        r"(\d+) of (\d+) rolls, between (\d+) and (\d+)", result("Front-contract rolls")
    )
    decided = checks[checks["Met"].isin(["yes", "no"])]
    return {
        "MonitorUsableDays": result("NYSE trading days").split(" of ")[0],
        "MonitorSessions": result("NYSE trading days").split(" of ")[1],
        "MonitorChecksMet": str(int((decided["Met"] == "yes").sum())),
        "MonitorChecks": str(len(decided)),
        "MonitorParityShare": share,
        "MonitorParityMedianGap": median_gap,
        "MonitorParityLargestGap": largest_gap,
        "MonitorCVDays": cv_days,
        "MonitorCVCorr": cv_check.iloc[0]["Result"],
        "MonitorCVRatio": result("Daily continuous variation: ratio"),
        "MonitorOvernightCorr": result("Overnight return, E-mini against SPY"),
        "MonitorRollsMade": rolls,
        "MonitorRolls": n_rolls,
        "MonitorRollRange": roll_min
        if roll_min == roll_max
        else f"{roll_min} to {roll_max}",
        "MonitorRollMin": roll_min,
        "MonitorRollMax": roll_max,
        "MonitorLargestOvernight": result("Largest overnight return").rstrip("%"),
    }


def filter_macros(counts):
    """The E-mini option cleaning: quotes pulled, kept, and removed by the arbitrage filter."""
    return {
        "MonitorQuotesPulled": count(counts["rows"].iloc[0]),
        "MonitorQuotesKept": count(counts["rows"].iloc[-1]),
        "MonitorQuotesKeptShare": number(
            100 * counts["rows"].iloc[-1] / counts["rows"].iloc[0], 0
        ),
        "MonitorQuotesArbitrage": count(counts["rows_removed"].iloc[-1]),
    }


def index_macros(replication, monitor):
    """The index's level, extremes and P part, the monitor's and the replication's."""
    r, m = index_summary(replication), index_summary(monitor)
    return {
        "MonitorStart": date_text(m["start"]),
        "MonitorEnd": date_text(m["end"]),
        "MonitorDays": count(m["days"]),
        "MonitorMedianIndex": number(m["median"], 4),
        "MonitorLowestIndex": number(m["worst"], 3),
        "MonitorLowestDate": date_text(m["worst_date"]),
        "MonitorMALowest": number(monitor["fi_ma22"].min(), 3),
        "MonitorRepMALowest": number(replication["fi_ma22"].min(), 3),
        "MonitorPositiveDays": count(round(m["share_positive"] * m["days"])),
        "MonitorPShareLeft": number(100 * m["p_share_left"], 4),
        "MonitorPShareRight": number(100 * m["p_share_right"], 1),
        "MonitorMonths": str(round((m["end"] - m["start"]).days / 30.44)),
        "MonitorRepStart": month_text(r["start"]),
        "MonitorRepEnd": month_text(r["end"]),
        "MonitorRepPositiveMonths": month_list(replication.loc[replication["fi"] > 0, "date"]),
        "MonitorRepDays": count(r["days"]),
        "MonitorRepMedianIndex": number(r["median"], 4),
        "MonitorRepLowestIndex": number(r["worst"], 3),
        "MonitorRepLowestDate": date_text(r["worst_date"]),
        "MonitorRepPositiveShare": number(100 * r["share_positive"], 1),
        "MonitorRepPShareRight": number(100 * r["p_share_right"], 2),
        "MonitorMedianRatio": number(m["median"] / r["median"], 1),
    }


def near_expiry_macros(monitor):
    """The monitor's lowest day: business days to the options' expiry and the implied
    volatility (sqrt of QV) that day and the next, when the options were a later expiry."""
    position = int(monitor["fi"].to_numpy().argmin())
    day, after = monitor.iloc[position], monitor.iloc[min(position + 1, len(monitor) - 1)]
    return {
        "MonitorLowestBusDays": str(int(day["bus_days_to_settlement"])),
        "MonitorLowestVol": number(100 * day["QV"] ** 0.5, 0),
        "MonitorNextVol": number(100 * after["QV"] ** 0.5, 0),
    }


def all_macros(replication, monitor, checks, counts):
    """Every macro of the extension section."""
    return {
        **index_macros(replication, monitor),
        **near_expiry_macros(monitor),
        "MonitorParityTol": f"{100 * MAX_PARITY_GAP:.2f}",
        **check_macros(checks),
        **filter_macros(counts),
    }


if __name__ == "__main__":
    monitor = pd.read_csv(HISTORY_PATH, parse_dates=["date"])
    replication = replication_index(pd.read_parquet(PREMIA_PATH))
    checks = pd.read_csv(CHECKS_PATH, keep_default_na=False)
    counts = pd.read_csv(FILTER_COUNTS_PATH)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    table = comparison_table(replication, monitor)
    write_comparison(table)
    fig = plot_indexes(replication, monitor)
    fig.savefig(FIGURE_STEM.with_suffix(".png"), dpi=200, bbox_inches="tight")
    fig.savefig(FIGURE_STEM.with_suffix(".pdf"), bbox_inches="tight")
    plt.close(fig)
    macros = all_macros(replication, monitor, checks, counts)
    MACROS_PATH.write_text(macro_lines(macros, "monitor_report.py"), encoding="utf-8")
    print(table.to_string(index=False))
