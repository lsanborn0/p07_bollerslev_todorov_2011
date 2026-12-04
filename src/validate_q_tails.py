"""Build the data-validation exhibits for the six-moneyness tail measures (Table 7's inputs).

Table 7 is estimated from daily LT^Q and RT^Q at K/F = 0.925, 0.9125, 0.9 and
1.075, 1.0875, 1.1. This module checks those inputs against facts that do not
depend on the paper's results, and writes:

 - ``_data/q_tail_interpolation_check.parquet``: a leave-one-out check of the
   paper's interpolation step. For each quoted OTM option near the targets
   (K/F in [0.85, 0.95] for puts, [1.05, 1.15] for calls) that has a quoted
   neighbour on each side, we interpolate its implied vol linearly from those
   two neighbours, price it with Black's formula, and measure the pricing
   error in units of the option's own half bid-ask spread (1 = at the bid or
   the ask). The neighbours are twice as far apart as in the real
   interpolation, so the check is conservative.
 - ``_output/q_tail_checks.csv/.tex``: the validation table, one column per
   tail: the number of days checked; the share of days with all three
   measures; the share of days on which the three values are monotone and
   convex in the strike (no-arbitrage); diagnostics on the violating days (are
   the quoted mid prices themselves out of order, and for monotonicity, is
   there arbitrage at the actual bid and ask?); the leave-one-out errors; the
   share of days on which quotes bracket each target (otherwise footnote 29's
   deepest-vol proxy is used); and the largest relative difference from the
   Figure 1 series at K/F = 0.9 and 1.1. Each check with a tolerance says
   whether both tails meet it.
 - ``_output/q_tail_checks_by_year.png/.pdf``: by year, the share of days on
   which quotes bracket each target (top) and the share of days that violate
   monotonicity or convexity (bottom).

The checks cover every day in the measures (January 1996 - December 2008 for
the paper's sample), not only Table 7's estimation window, because they test
the data the pipeline builds. The pass/fail tests, with tolerances fixed in
advance, live in ``test_validation_q_tails.py``; this module reads the same
tolerances and computes the numbers and exhibits.
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from clean_optionmetrics import load_clean_options
from q_tail_measures import SIDES, load_q_tail_measures, side_quotes
from risk_neutral_measures import black_forward_price, load_risk_neutral_measures
from settings import config
from tail_integrals import LEFT_MONEYNESS, RIGHT_MONEYNESS

# The tolerances live in the test file, where they were fixed before the first
# run; the table reads them from there so the two cannot drift apart.
from test_validation_q_tails import (
    FIGURE1_REL_TOL,
    MAX_MEDIAN_LOO_ERROR,
    MIN_SHARE_DAYS_COMPLETE,
    MIN_SHARE_DAYS_CONVEX,
    MIN_SHARE_DAYS_MONOTONE,
)

DATA_DIR = Path(config("DATA_DIR"))
OUTPUT_DIR = Path(config("OUTPUT_DIR"))
LOO_PATH = DATA_DIR / "q_tail_interpolation_check.parquet"

# Moneyness band of the quotes used in the leave-one-out check.
LOO_BANDS = {"left": (0.85, 0.95), "right": (1.05, 1.15)}
# Quotes around the three targets, used to explain no-arbitrage violations.
QUOTE_BANDS = {"left": (0.885, 0.94), "right": (1.06, 1.115)}
# Row labels for the bracketing shares: left / right target, closest to the money first.
BRACKET_LABELS = [
    f"Quotes bracket the {name} target (K/F = {left:g} / {right:g})"
    for name, left, right in zip(
        ["closest", "middle", "deepest"], LEFT_MONEYNESS, RIGHT_MONEYNESS
    )
]
FIGURE1_LABEL = "Max relative difference from Figure 1 (K/F = 0.9 / 1.1)"
# Checks with a pass/fail tolerance: row label -> (comparison, threshold).
THRESHOLDS = {
    "Days with all three measures": (">=", MIN_SHARE_DAYS_COMPLETE),
    "Monotone in strike (no spread arbitrage)": (">=", MIN_SHARE_DAYS_MONOTONE),
    "Convex in strike (no butterfly arbitrage)": (">=", MIN_SHARE_DAYS_CONVEX),
    "Leave-one-out error, median (half-spreads)": ("<=", MAX_MEDIAN_LOO_ERROR),
    FIGURE1_LABEL: ("<=", FIGURE1_REL_TOL),
}
# Rows that explain the no-arbitrage results rather than test them.
DIAGNOSTICS = (
    "Monotone violations: quoted mids out of order",
    "Monotone violations: no arbitrage at bid/ask",
    "Convex violations: quoted mids out of order",
)


def leave_one_out_errors(clean):
    """Leave-one-out pricing errors of linear implied-vol interpolation (see module docstring)."""
    frames = []
    for date, day in clean.groupby("date", sort=True):
        for side, (cp_flag, _) in SIDES.items():
            solved = side_quotes(day, cp_flag)
            if solved is None or len(solved[2]) < 3:
                continue
            forward, tau_cal, q = solved
            m, iv = q["moneyness"].to_numpy(), q["iv"].to_numpy()
            j = np.arange(1, len(q) - 1)
            lo, hi = LOO_BANDS[side]
            j = j[(m[j] >= lo) & (m[j] <= hi)]
            if len(j) == 0:
                continue
            weight = (m[j] - m[j - 1]) / (m[j + 1] - m[j - 1])
            sigma = iv[j - 1] + weight * (iv[j + 1] - iv[j - 1])
            strikes = q["strike_price"].to_numpy()[j]
            model = black_forward_price(forward, strikes, sigma, tau_cal, cp_flag)
            mid = q["mid_fwd"].to_numpy()[j]
            half_spread = (q["ask_fwd"].to_numpy()[j] - q["bid_fwd"].to_numpy()[j]) / 2
            frames.append(
                pd.DataFrame(
                    {
                        "date": date,
                        "side": side,
                        "moneyness": m[j],
                        "mid_fwd": mid,
                        "model_fwd": model,
                        "half_spread_fwd": half_spread,
                        "error_half_spreads": np.abs(model - mid) / half_spread,
                    }
                )
            )
    return pd.concat(frames, ignore_index=True)


def ordered_levels(wide, side):
    """One tail's daily values, columns from closest to the money to deepest."""
    levels = wide[side]
    order = sorted(levels.columns, key=lambda m: abs(m - 1))
    return levels[order]


def no_arbitrage_violations(wide, side):
    """Per day: does the tail violate monotonicity, and does it violate convexity, in the strike?"""
    v = ordered_levels(wide, side).dropna()
    a = v.to_numpy()
    return pd.DataFrame(
        {
            "monotone": ~((a[:, 0] >= a[:, 1]) & (a[:, 1] >= a[:, 2])),
            "convex": ~(a[:, 1] <= (a[:, 0] + a[:, 2]) / 2),
        },
        index=v.index,
    )


def explain_violations(days, clean, side):
    """On the given days: share whose quoted mids are out of order, and share with no arbitrage at bid/ask.

    Uses the quotes around the three targets (QUOTE_BANDS), ordered from the
    closest to the money to the deepest. Mids are out of order when a deeper
    option's mid exceeds a shallower one's. There is arbitrage at the quotes
    only if a deeper option's bid exceeds a shallower option's ask.
    """
    cp_flag = SIDES[side][0]
    lo, hi = QUOTE_BANDS[side]
    q = clean[
        (clean["cp_flag"] == cp_flag)
        & clean["moneyness"].between(lo, hi)
        & clean["date"].isin(days)
    ].sort_values(["date", "strike_price"], ascending=[True, cp_flag == "C"])
    out_of_order, no_arbitrage, n = 0, 0, 0
    for _, g in q.groupby("date"):
        if len(g) < 2:
            continue
        n += 1
        mid, bid, ask = (g[c].to_numpy() for c in ["mid", "best_bid", "best_offer"])
        out_of_order += bool(np.any(np.diff(mid) > 0))
        no_arbitrage += bool(np.all(bid[1:] <= ask[:-1]))
    if n == 0:  # no violating days to explain
        return np.nan, np.nan
    return out_of_order / n, no_arbitrage / n


def validation_table(measures, loo, figure1, clean):
    """The validation table: one row per check, one column per tail."""
    wide = measures.pivot(index="date", columns=["side", "moneyness"], values="measure")
    flags = measures.pivot(
        index="date", columns=["side", "moneyness"], values="bracketed"
    ).astype(float)
    fig1 = figure1.set_index("date")
    rows = {}
    for side, fig1_col, deepest in [("left", "LT", 0.9), ("right", "RT", 1.1)]:
        levels = ordered_levels(wide, side)
        violations = no_arbitrage_violations(wide, side)
        monotone_days = violations.index[violations["monotone"]]
        convex_days = violations.index[violations["convex"]]
        mono_out_of_order, mono_no_arbitrage = explain_violations(
            monotone_days, clean, side
        )
        convex_out_of_order, _ = explain_violations(convex_days, clean, side)
        errors = loo.loc[loo["side"] == side, "error_half_spreads"]
        complete = (np.isfinite(levels) & (levels > 0)).all(axis=1)
        col = {
            "Trading days checked": len(levels),
            "Days with all three measures": complete.mean(),
            "Monotone in strike (no spread arbitrage)": 1
            - violations["monotone"].mean(),
            "Convex in strike (no butterfly arbitrage)": 1
            - violations["convex"].mean(),
            "Monotone violations: quoted mids out of order": mono_out_of_order,
            "Monotone violations: no arbitrage at bid/ask": mono_no_arbitrage,
            "Convex violations: quoted mids out of order": convex_out_of_order,
            "Leave-one-out error, median (half-spreads)": errors.median(),
            "Leave-one-out quotes priced inside the spread": (errors <= 1).mean(),
            "Leave-one-out quotes checked": len(errors),
        }
        bracket = ordered_levels(flags, side)
        for label, target in zip(BRACKET_LABELS, bracket.columns):
            col[label] = bracket[target].mean()
        ours, theirs = wide[(side, deepest)].align(fig1[fig1_col], join="inner")
        col[FIGURE1_LABEL] = ((ours - theirs).abs() / theirs.abs()).max()
        rows[side] = col
    table = pd.DataFrame(rows)
    table.columns = ["Left tail (puts)", "Right tail (calls)"]
    table["Tolerance"] = [
        tolerance_text(check, table.loc[check]) for check in table.index
    ]
    table.index.name = "Check"
    return table


def tolerance_text(check, values):
    """The tolerance of a check and whether both tails meet it, e.g. '>= 99% (not met)'."""
    if check in DIAGNOSTICS:
        return "diagnostic"
    if check not in THRESHOLDS:
        return "reported"
    op, threshold = THRESHOLDS[check]
    tails = values.iloc[:2].astype(float)
    met = (tails >= threshold).all() if op == ">=" else (tails <= threshold).all()
    return f"{op} {format_value(check, threshold)} ({'met' if met else 'not met'})"


def format_value(check, value):
    """Display a table entry: shares as percentages, counts with commas."""
    if check.endswith("checked"):
        return f"{int(value):,}"
    if check.startswith("Leave-one-out error"):
        return f"{value:.2f}"
    if check.startswith("Max relative"):
        return f"{value:.1e}"
    return f"{100 * value:.1f}%"


def write_table_latex(table, path):
    """LaTeX tabular of the validation table."""
    lines = [
        r"\begin{tabular}{lccc}",
        r"\toprule",
        r"Check & Left tail (puts) & Right tail (calls) & Tolerance \\",
        r"\midrule",
    ]
    for check, r in table.iterrows():
        left, right = (
            format_value(check, r[c]).replace("%", r"\%") for c in table.columns[:2]
        )
        text = check.replace("%", r"\%")
        tol = (
            r["Tolerance"]
            .replace(">=", r"$\geq$")
            .replace("<=", r"$\leq$")
            .replace("%", r"\%")
        )
        lines.append(f"{text} & {left} & {right} & {tol} \\\\")
    lines += [r"\bottomrule", r"\end{tabular}", ""]
    Path(path).write_text("\n".join(lines))


def plot_checks_by_year(measures):
    """By year: share of days with quotes beyond each target, and share violating no-arbitrage."""
    wide = measures.pivot(index="date", columns=["side", "moneyness"], values="measure")
    df = measures.assign(year=measures["date"].dt.year)
    bracket = df.groupby(["side", "moneyness", "year"])["bracketed"].mean()
    fig, axes = plt.subplots(2, 2, figsize=(10, 6.5), sharex=True)
    for col, side, title in [
        (0, "left", "Left tail (OTM puts)"),
        (1, "right", "Right tail (OTM calls)"),
    ]:
        ax = axes[0, col]
        levels = sorted(
            bracket.loc[side].index.get_level_values(0).unique(),
            key=lambda m: abs(m - 1),
        )
        for level in levels:
            s = bracket.loc[(side, level)]
            ax.plot(
                s.index,
                100 * s.values,
                marker="o",
                markersize=3,
                label=f"K/F = {level:g}",
            )
        ax.set_title(title, fontsize=11)
        ax.set_ylim(0, 102)
        ax.grid(alpha=0.3)
        ax.legend(frameon=False, loc="lower center")
        ax = axes[1, col]
        violations = no_arbitrage_violations(wide, side)
        by_year = violations.groupby(violations.index.year).mean()
        ax.plot(
            by_year.index,
            100 * by_year["monotone"],
            marker="o",
            markersize=3,
            label="Not monotone",
        )
        ax.plot(
            by_year.index,
            100 * by_year["convex"],
            marker="o",
            markersize=3,
            label="Not convex",
        )
        ax.set_xlabel("Year")
        ax.grid(alpha=0.3)
        ax.legend(frameon=False, loc="upper center" if side == "left" else "upper left")
    axes[0, 0].set_ylabel("Days with quotes\nbeyond the target (%)")
    axes[1, 0].set_ylabel("Days violating\nno-arbitrage (%)")
    fig.tight_layout()
    return fig


if __name__ == "__main__":
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    measures = load_q_tail_measures()
    clean = load_clean_options()
    loo = leave_one_out_errors(clean)
    loo.to_parquet(LOO_PATH)

    table = validation_table(measures, loo, load_risk_neutral_measures(), clean)
    table.to_csv(OUTPUT_DIR / "q_tail_checks.csv")
    write_table_latex(table, OUTPUT_DIR / "q_tail_checks.tex")
    print(table.to_string())

    fig = plot_checks_by_year(measures)
    fig.savefig(OUTPUT_DIR / "q_tail_checks_by_year.png", dpi=200)
    fig.savefig(OUTPUT_DIR / "q_tail_checks_by_year.pdf")
    plt.close(fig)
