"""Build the data-validation exhibits for the live Investor Fears monitor.

The monitor's inputs are checked against facts that do not depend on the index
itself, and the checks are written out as one table and one figure:

 - ``_output/monitor_checks.csv/.tex``: coverage (the NYSE trading days with a usable
   index value, those excluded for too few quotes, and those with no option data), and
   each check with its tolerance and whether it is met:
   put-call parity (the forward implied by the option quotes against the traded
   future at the close, on the usable days); the E-mini realized measures against the
   replication's SPY panel over the days both cover (daily continuous variation:
   correlation and ratio of means; overnight returns: correlation); the front
   contract's rolls against the third-Friday expiries; and the largest overnight
   return.
 - ``_output/monitor_checks.png/.pdf``: (a) the parity forward's gap to the future by
   day, with the tolerance, the excluded days marked; (b) the E-mini against the SPY
   daily continuous variation; (c) coverage by month.

The tolerances are in ``monitor_tolerances.py``; ``test_monitor.py`` asserts the same
checks, and this module computes the numbers and exhibits.
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import numpy as np
import pandas as pd

from clean_databento import load_clean_es_options
from clean_databento_futures import load_es_futures_bars, load_es_futures_overnight
from monitor_measures import (
    BACKFILL_END_DATE,
    EXCLUDED_PATH,
    HISTORY_PATH,
    MIN_QUOTES_PER_SIDE,
    p_daily_measures,
)
from monitor_parameters import load_monitor_parameters
from monitor_tolerances import (
    CV_RATIO_BOUNDS,
    MAX_ABS_OVERNIGHT_RETURN,
    MAX_PARITY_GAP,
    MIN_CV_CORRELATION,
    MIN_OVERLAP_DAYS,
    MIN_OVERNIGHT_CORRELATION,
    MIN_SHARE_WITHIN_PARITY_GAP,
    ROLL_DAYS_BEFORE_EXPIRY,
)
from pull_databento_futures import third_friday
from settings import config

DATA_DIR = Path(config("DATA_DIR"))
OUTPUT_DIR = Path(config("OUTPUT_DIR"))
CHECKS_STEM = OUTPUT_DIR / "monitor_checks"
# The update P panel built through LIVE_SPY_END_DATE (the update itself ends earlier)
SPY_PANEL = DATA_DIR / "p_panel_live" / "daily_realized.parquet"
CV_UNITS = 1e4  # decimal squared returns -> percent squared

# Usable and excluded days (blue and orange, the pair of the project's other
# figures), with different marker shapes so color is not the only cue; no data in gray.
USABLE, EXCLUDED, MISSING = "#2a78d6", "#eb6834", "0.72"
INK = "0.25"
RAGGED = r">{\raggedright\arraybackslash}"  # left-aligned wrapped text in a fixed-width column


def parity_gaps(clean, usable_dates):
    """Relative gap between the parity forward and the traded future, one row per day.

    Inputs:
        clean (pd.DataFrame): the cleaned panel (date, forward, parity_forward)
        usable_dates (pd.Series): the dates in the monitor's history

    Returns (pd.DataFrame): date, gap, usable.
    """
    days = clean.groupby("date")[["forward", "parity_forward"]].first()
    gap = days["parity_forward"] / days["forward"] - 1
    return pd.DataFrame(
        {
            "date": days.index,
            "gap": gap.to_numpy(),
            "usable": days.index.isin(pd.to_datetime(usable_dates)),
        }
    )


def coverage_by_month(start, end, usable_dates, excluded_dates, no_quote_dates=()):
    """NYSE trading days by month: usable, too few quotes, no quotes at all, or no data.

    ``excluded_dates`` are the days screened out for too few puts or calls;
    ``no_quote_dates`` are sessions listed as excluded with no option quotes.

    >>> c = coverage_by_month("2025-09-01", "2025-09-12", ["2025-09-02", "2025-09-03"],
    ...                       ["2025-09-04"], ["2025-09-05"])
    >>> c.loc["2025-09"].to_dict()  # Sep 1 is Labor Day: 9 trading days to the 12th
    {'usable': 2, 'excluded': 1, 'no quotes': 1, 'no data': 5}
    """
    import pandas_market_calendars as mcal

    days = mcal.get_calendar("NYSE").valid_days(start, end).tz_localize(None)
    status = pd.Series("no data", index=days)
    status[status.index.isin(pd.to_datetime(no_quote_dates))] = "no quotes"
    status[status.index.isin(pd.to_datetime(excluded_dates))] = "excluded"
    status[status.index.isin(pd.to_datetime(usable_dates))] = "usable"
    counts = (
        status.groupby([status.index.to_period("M").astype(str), status])
        .size()
        .unstack(fill_value=0)
    )
    return counts.reindex(
        columns=["usable", "excluded", "no quotes", "no data"], fill_value=0
    )


def roll_timing(overnight):
    """Calendar days before the old contract's third-Friday expiry at each front-contract change.

    Returns (pd.Series): days, indexed by the date of the change.
    """
    o = overnight.sort_values("date").reset_index(drop=True)
    changed = o.index[o["contract"] != o["contract"].shift()][1:]
    rows = {}
    for i in changed:
        old = o.loc[i - 1, "contract"]
        month = {"H": 3, "M": 6, "U": 9, "Z": 12}[old[2]]
        rows[o.loc[i, "date"]] = (
            third_friday(2020 + int(old[3]), month) - o.loc[i, "date"]
        ).days
    return pd.Series(rows, dtype=float)


def spy_comparison(es_daily, spy):
    """Daily E-mini against SPY measures on the days both cover (percent squared for CV)."""
    both = es_daily.merge(spy, on="date", suffixes=("_es", "_spy"))
    return both.assign(cv_es=both["cv_es"] * CV_UNITS, cv_spy=both["cv_spy"] * CV_UNITS)


def validation_table(coverage, parity, spy_both, rolls, overnight):
    """The checks, one row each: what was found, the tolerance, and whether it is met."""
    rows = []

    def add(check, result, tolerance="", met=""):
        rows.append(
            {"Check": check, "Result": result, "Tolerance": tolerance, "Met": met}
        )

    def yes(ok):
        return "yes" if ok else "no"

    total = int(coverage.to_numpy().sum())
    add(
        "NYSE trading days with a usable index value",
        f"{int(coverage['usable'].sum())} of {total}",
    )
    add(
        f"Days excluded: fewer than {MIN_QUOTES_PER_SIDE} puts or calls",
        f"{int(coverage['excluded'].sum())}",
    )
    add(
        "Days excluded: no option quotes (outage)",
        f"{int(coverage['no quotes'].sum())}",
    )
    add("Trading days with no option data", f"{int(coverage['no data'].sum())}")

    usable = parity[parity["usable"]]
    share = float((usable["gap"].abs() <= MAX_PARITY_GAP).mean())
    add(
        "Parity forward within tolerance of the traded future (usable days)",
        f"{share:.1%} of {len(usable)} days; median gap "
        f"{usable['gap'].abs().median():.3%}, largest {usable['gap'].abs().max():.2%}",
        f"{MAX_PARITY_GAP:.2%} on at least {MIN_SHARE_WITHIN_PARITY_GAP:.0%}",
        yes(share >= MIN_SHARE_WITHIN_PARITY_GAP),
    )

    if spy_both is not None and len(spy_both) >= MIN_OVERLAP_DAYS:
        corr = spy_both["cv_es"].corr(spy_both["cv_spy"])
        ratio = spy_both["cv_es"].mean() / spy_both["cv_spy"].mean()
        lo, hi = CV_RATIO_BOUNDS
        on = spy_both.dropna(subset=["r_on_es", "r_on_spy"])
        on_corr = on["r_on_es"].corr(on["r_on_spy"])
        add(
            f"Daily continuous variation, E-mini against SPY: correlation ({len(spy_both)} days)",
            f"{corr:.3f}",
            f">= {MIN_CV_CORRELATION}",
            yes(corr >= MIN_CV_CORRELATION),
        )
        add(
            "Daily continuous variation: ratio of means",
            f"{ratio:.3f}",
            f"{lo} to {hi}",
            yes(lo <= ratio <= hi),
        )
        add(
            "Overnight return, E-mini against SPY: correlation",
            f"{on_corr:.3f}",
            f">= {MIN_OVERNIGHT_CORRELATION}",
            yes(on_corr >= MIN_OVERNIGHT_CORRELATION),
        )
    elif spy_both is not None:  # a panel that overlaps too few days fails the check
        add(
            "E-mini realized measures against the SPY panel",
            f"only {len(spy_both)} days in both",
            f"at least {MIN_OVERLAP_DAYS} days",
            yes(False),
        )
    else:
        add(
            "E-mini realized measures against the SPY panel",
            "not available (needs the live SPY panel, `doit p_panel_live`)",
        )

    lo, hi = ROLL_DAYS_BEFORE_EXPIRY
    ok = rolls.between(lo, hi)
    add(
        "Front-contract rolls, calendar days before expiry",
        f"{int(ok.sum())} of {len(rolls)} rolls, between {int(rolls.min())} and {int(rolls.max())}"
        if len(rolls)
        else "no rolls in the sample",
        f"{lo} to {hi}",
        yes(bool(ok.all())) if len(rolls) else "",
    )
    largest = float(overnight["r_on"].abs().max())
    add(
        "Largest overnight return",
        f"{largest:.2%}",
        f"below {MAX_ABS_OVERNIGHT_RETURN:.0%}",
        yes(largest < MAX_ABS_OVERNIGHT_RETURN),
    )
    return pd.DataFrame(rows)


def write_table_latex(table, path):
    """Save the table as a LaTeX tabular."""
    table.to_latex(
        path,
        index=False,
        escape=True,
        column_format=(
            f"{RAGGED}p{{6.4cm}}{RAGGED}p{{5.2cm}}{RAGGED}p{{3.2cm}}c"
        ),
    )


def plot_checks(parity, spy_both, coverage):
    """Parity gap by day, E-mini against SPY variation, and coverage by month."""
    fig = plt.figure(figsize=(10, 7.6))
    grid = fig.add_gridspec(2, 2, height_ratios=[1, 0.85], hspace=0.38, wspace=0.28)
    ax_parity = fig.add_subplot(grid[0, 0])
    ax_cv = fig.add_subplot(grid[0, 1])
    ax_cover = fig.add_subplot(grid[1, :])

    gap = np.maximum(parity["gap"].abs() * 100, 1e-4)
    for flag, color, marker, label in [
        (True, USABLE, "o", "usable day"),
        (
            False,
            EXCLUDED,
            "x",
            f"excluded: fewer than {MIN_QUOTES_PER_SIDE} puts or calls",
        ),
    ]:
        m = parity["usable"] == flag
        ax_parity.scatter(
            parity.loc[m, "date"],
            gap[m],
            s=14,
            color=color,
            marker=marker,
            label=label,
            linewidths=1.2,
        )
    ax_parity.axhline(MAX_PARITY_GAP * 100, color=INK, linestyle="--", linewidth=1)
    ax_parity.text(
        0.99,
        MAX_PARITY_GAP * 100 * 0.8,
        f"tolerance {MAX_PARITY_GAP:.2%}",
        transform=ax_parity.get_yaxis_transform(),
        ha="right",
        va="top",
        fontsize=8,
        color=INK,
    )
    ax_parity.set_yscale("log")
    top = max(gap.max(), MAX_PARITY_GAP * 100) * 12
    ax_parity.set_ylim(gap.min() / 1.8, top)
    locator = mdates.AutoDateLocator(minticks=3, maxticks=5)
    ax_parity.xaxis.set_major_locator(locator)
    ax_parity.xaxis.set_major_formatter(mdates.ConciseDateFormatter(locator))
    ax_parity.set_ylabel("|parity forward / future - 1| (%)")
    ax_parity.set_title(
        "(a) Parity forward against the traded future", fontsize=10, loc="left"
    )
    ax_parity.legend(frameon=False, fontsize=8, loc="upper left")

    if spy_both is not None and len(spy_both):
        low = min(spy_both["cv_spy"].min(), spy_both["cv_es"].min())
        high = max(spy_both["cv_spy"].max(), spy_both["cv_es"].max())
        ax_cv.plot(
            [low, high],
            [low, high],
            color=INK,
            linewidth=1,
            linestyle="--",
            label="equal",
        )
        ax_cv.scatter(
            spy_both["cv_spy"], spy_both["cv_es"], s=14, color=USABLE, label="day"
        )
        ax_cv.set_xscale("log")
        ax_cv.set_yscale("log")
        for axis in (ax_cv.xaxis, ax_cv.yaxis):
            axis.set_major_formatter(mticker.FormatStrFormatter("%g"))
            axis.set_minor_formatter(mticker.NullFormatter())
        ax_cv.set_xlabel("SPY panel, daily continuous variation (%$^2$)")
        ax_cv.set_ylabel("E-mini, daily continuous variation (%$^2$)")
        ax_cv.text(
            0.04, 0.95,
            f"correlation {spy_both['cv_es'].corr(spy_both['cv_spy']):.3f}\n"
            f"ratio of means {spy_both['cv_es'].mean() / spy_both['cv_spy'].mean():.3f}\n"
            f"{len(spy_both)} days",
            transform=ax_cv.transAxes, va="top", fontsize=8, color=INK,
        )  # fmt: skip
        ax_cv.legend(frameon=False, fontsize=8, loc="lower right")
    else:
        ax_cv.text(
            0.5,
            0.5,
            "SPY panel not available",
            ha="center",
            transform=ax_cv.transAxes,
            color=INK,
        )
    ax_cv.set_title(
        "(b) E-mini against SPY realized variation", fontsize=10, loc="left"
    )

    bottom = np.zeros(len(coverage))
    for column, color, hatch in [
        ("usable", USABLE, None),
        ("excluded", EXCLUDED, "//"),
        ("no quotes", "#8f5fd0", "\\\\"),
        ("no data", MISSING, None),
    ]:
        values = coverage[column].to_numpy()
        ax_cover.bar(
            np.arange(len(coverage)), values, bottom=bottom, color=color, hatch=hatch,
            edgecolor="white", linewidth=1.5, label=column, width=0.8,
        )  # fmt: skip
        bottom += values
    ax_cover.set_xticks(np.arange(len(coverage)))
    ax_cover.set_xticklabels(coverage.index, rotation=45, ha="right", fontsize=8)
    ax_cover.set_ylabel("NYSE trading days")
    ax_cover.set_title("(c) Coverage by month", fontsize=10, loc="left")
    ax_cover.set_ylim(0, max(bottom.max(), 1) * 1.3)
    ax_cover.legend(frameon=False, fontsize=8, ncol=4, loc="upper left")
    for ax in (ax_parity, ax_cv, ax_cover):
        ax.grid(alpha=0.3, linewidth=0.6)
        ax.set_axisbelow(True)
        for side in ("top", "right"):
            ax.spines[side].set_visible(False)
    return fig


if __name__ == "__main__":
    history = pd.read_csv(HISTORY_PATH, parse_dates=["date"])
    excluded = pd.read_csv(EXCLUDED_PATH, parse_dates=["date"])
    clean = load_clean_es_options()
    clean = clean[clean["date"] <= BACKFILL_END_DATE]
    # the backfill window only (monitor_measures.py cuts there), not later cached days
    overnight = load_es_futures_overnight()
    overnight = overnight[overnight["date"] <= BACKFILL_END_DATE]
    bars = load_es_futures_bars()
    bars = bars[bars["date"] <= BACKFILL_END_DATE]
    params = load_monitor_parameters()
    es_daily = p_daily_measures(bars, overnight, params["tod"], params["alpha_bar"])
    spy_both = (
        spy_comparison(es_daily, pd.read_parquet(SPY_PANEL))
        if SPY_PANEL.exists()
        else None
    )

    no_quotes = excluded["reason"] == "no option quotes"
    coverage = coverage_by_month(
        history["date"].min(),
        history["date"].max(),
        history["date"],
        excluded.loc[~no_quotes, "date"],
        excluded.loc[no_quotes, "date"],
    )
    parity = parity_gaps(clean, history["date"])
    table = validation_table(
        coverage, parity, spy_both, roll_timing(overnight), overnight
    )
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    table.to_csv(CHECKS_STEM.with_suffix(".csv"), index=False)
    write_table_latex(table, CHECKS_STEM.with_suffix(".tex"))
    fig = plot_checks(parity, spy_both, coverage)
    fig.savefig(CHECKS_STEM.with_suffix(".png"), dpi=200, bbox_inches="tight")
    fig.savefig(CHECKS_STEM.with_suffix(".pdf"), bbox_inches="tight")
    plt.close(fig)
    print(table.to_string(index=False))
