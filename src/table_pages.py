"""The ChartBook pages of Table 5 and Table 7: ours next to the paper's.

ChartBook shows each exhibit as an HTML page in a frame (``chart_text.py``).
Tables 5 and 7 are tables, so their pages are HTML tables with notes under them;
every number in the notes is computed here from the tables. The inputs are the
files the estimation scripts already write, so nothing upstream changes:

- Table 7 (``estimate_q_tails.py``): ``_output/table7_q_tail_parameters.csv``,
  ``table7_tail_means.csv`` and the fit figure ``table7_tail_fit.png``.
- Table 5 (``table5_monte_carlo.py``): ``_output/table5.csv``, with the paper's
  values from ``table5_monte_carlo.PAPER_TABLE_V``.

Output: ``_output/table7_q_tail_parameters.html`` and
``_output/table5_monte_carlo.html``, registered as charts in ``chartbook.toml``,
and the tables behind them, ours and the paper's side by side, as the charts'
dataframes: ``_data/table7_q_tail_parameters.parquet`` and
``_data/table5_monte_carlo.parquet``.
"""

from pathlib import Path

import pandas as pd

from chart_text import table_page
from settings import config

DATA_DIR = Path(config("DATA_DIR"))
OUTPUT_DIR = Path(config("OUTPUT_DIR"))
TABLE7_PAGE = OUTPUT_DIR / "table7_q_tail_parameters.html"
TABLE7_UPDATE = OUTPUT_DIR / "table7_q_tail_parameters_update.csv"  # doit update
TABLE5_PAGE = OUTPUT_DIR / "table5_monte_carlo.html"
TABLE7_DATA = DATA_DIR / "table7_q_tail_parameters.parquet"
TABLE5_DATA = DATA_DIR / "table5_monte_carlo.parquet"

TABLE7_LABELS = {
    "xi": "Tail index &xi;",
    "sigma": "Scale &sigma;",
    "rate": "Jumps beyond 7.5% per year",
}
SIDES = {"left": "Left tail (crashes)", "right": "Right tail (rallies)"}
TABLE5_COLUMNS = ["lt_true", "lt_median", "lt_mad", "rt_true", "rt_median", "rt_mad"]
MODEL_NAMES = {
    "A": "Merton: constant volatility, normal jumps",
    "B": "Stochastic volatility, normal jumps",
    "C": "Stochastic volatility, tempered-stable jumps (&alpha; = 0)",
    "D": "Stochastic volatility, tempered-stable jumps (&alpha; = 0.5)",
}


def month_year(day) -> str:
    """'January 1996' from a date."""
    return f"{pd.Timestamp(day):%B %Y}"


def cell(x: float, digits: int = 4) -> str:
    """A table cell: the number, or an en dash where there is none."""
    return "&ndash;" if pd.isna(x) else f"{x:.{digits}f}"


## Table 7


def table7_gaps(comparison: pd.DataFrame) -> pd.Series:
    """Our estimate minus the paper's, in the paper's standard errors, by (side, parameter)."""
    t = comparison.set_index(["side", "parameter"])
    return (t["estimate"] - t["paper_estimate"]) / t["paper_std_error"]


def table7_html(comparison: pd.DataFrame, update: pd.DataFrame | None = None) -> str:
    """
    Table 7 as an HTML table: paper and ours, estimate and standard error, and the gap.

    Inputs:
        comparison (pd.DataFrame): the replication's Table 7 next to the paper's
        update (pd.DataFrame | None): the update's Table 7 (same columns), or None

    Returns (str): the <table>, with the update's estimates last if given.
    """
    gaps = table7_gaps(comparison)
    later = None if update is None else update.set_index(["side", "parameter"])
    rows = []
    for side, title in SIDES.items():
        span = 6 if later is None else 7
        rows.append(f'<tr class="section"><td colspan="{span}">{title}</td></tr>')
        for _, r in comparison[comparison["side"] == side].iterrows():
            extra = (
                ""
                if later is None
                else f"<td><b>{cell(later.loc[(side, r['parameter']), 'estimate'])}</b></td>"
            )
            rows.append(
                "<tr>"
                f'<td class="label">{TABLE7_LABELS[r["parameter"]]}</td>'
                f"<td>{cell(r['paper_estimate'])}</td>"
                f"<td>{cell(r['paper_std_error'])}</td>"
                f"<td><b>{cell(r['estimate'])}</b></td>"
                f"<td>{cell(r['std_error'])}</td>"
                f"<td>{gaps[(side, r['parameter'])]:+.2f}</td>"
                f"{extra}"
                "</tr>"
            )
    group, header = (
        ("", "")
        if later is None
        else (
            '<th class="group">Update</th>',
            "<th>Est.</th>",
        )
    )
    return f"""<table>
<thead>
<tr><th class="label"></th><th class="group" colspan="2">Paper (Table 7)</th>
    <th class="group" colspan="2">Ours</th><th></th>{group}</tr>
<tr><th class="label">Parameter</th><th>Est.</th><th>S.e.</th>
    <th>Est.</th><th>S.e.</th><th>Gap<br>(paper s.e.)</th>{header}</tr>
</thead>
<tbody>
{chr(10).join(rows)}
</tbody>
</table>"""


def table7_notes(
    comparison: pd.DataFrame, means: pd.DataFrame, start, end
) -> list[str]:
    """The notes under Table 7, every number computed from the tables."""
    gaps = table7_gaps(comparison)
    worst = gaps.abs().idxmax()
    est = comparison.set_index(["side", "parameter"])
    strikes = {
        side: ", ".join(
            f"{k:g}" for k in sorted(means.loc[means["side"] == side, "moneyness"])
        )
        for side in SIDES
    }
    worst_label = TABLE7_LABELS[worst[1]].replace("Jumps", "jumps")
    return [
        (
            f"Every estimate of our replication is within {gaps.abs().max():.2f} paper standard errors "
            f"of the paper's value; the largest gap is the {worst[0]} tail's "
            f"{worst_label} ({gaps[worst]:+.2f})."
        ),
        (
            f"The left (crash) tail is heavier than the right: &xi; is "
            f"{est.loc[('left', 'xi'), 'estimate']:.3f} against "
            f"{est.loc[('right', 'xi'), 'estimate']:.3f} (paper "
            f"{est.loc[('left', 'xi'), 'paper_estimate']:.3f} against "
            f"{est.loc[('right', 'xi'), 'paper_estimate']:.3f}), and large falls are "
            f"priced as {est.loc[('left', 'rate'), 'estimate'] / est.loc[('right', 'rate'), 'estimate']:.1f} "
            f"times as frequent as large rises."
        ),
        (
            "Beyond moves of 7.5%, each risk-neutral tail is generalized Pareto with "
            "index &xi; and scale &sigma;. The three parameters per tail are estimated "
            "by exactly identified GMM from the average option-implied tail measures "
            f"at three strikes (K/F = {strikes['left']} for puts, {strikes['right']} "
            f"for calls), {month_year(start)} &ndash; {month_year(end)}. Standard "
            "errors use a Parzen-kernel long-run covariance (estimate_q_tails.py)."
        ),
    ]


def table7_update_note(update: pd.DataFrame, start, update_end) -> str:
    """
    The note on the update's Table 7, every number computed from the table.

    Inputs:
        update (pd.DataFrame): the update's Table 7 next to the paper's
        start: the first option date of both samples
        update_end: UPDATE_END_DATE

    Returns (str): one paragraph: the update's window, its xi and their gaps.
    """
    gaps = table7_gaps(update)
    est = update.set_index(["side", "parameter"])["estimate"]
    return (
        f"Update: re-estimated on {month_year(start)} &ndash; {month_year(update_end)}, "
        f"&xi; is {est[('left', 'xi')]:.3f} on the left and "
        f"{est[('right', 'xi')]:.3f} on the right, {gaps[('left', 'xi')]:+.1f} and "
        f"{gaps[('right', 'xi')]:+.1f} paper standard errors from the paper's "
        "(README, Update)."
    )


def table7_page(
    comparison, means, start, end, image=None, update=None, update_end=None
) -> str:
    notes = table7_notes(comparison, means, start, end)
    if update is not None:
        notes.insert(2, table7_update_note(update, start, update_end))
    return table_page(
        "Table 7: risk-neutral tail parameters",
        table7_html(comparison, update),
        notes,
        image=image,
        image_label="Fit across strikes",
        image_caption="The fitted average tail measures across strikes: our fit, "
        "the paper's, and our sample means.",
    )


## Table 5


def table5_bias(table: pd.DataFrame) -> pd.DataFrame:
    """Median estimate over the true value, minus one, by model (columns lt, rt)."""
    return pd.DataFrame(
        {
            side: table[f"{side}_median"] / table[f"{side}_true"] - 1
            for side in ("lt", "rt")
        }
    )


def table5_html(ours: pd.DataFrame, paper: pd.DataFrame) -> str:
    """Table 5 as an HTML table: for each model, the paper's row and ours."""
    rows = []
    models = list(ours.index)
    for i, model in enumerate(models):
        rows.append(
            f'<tr class="section"><td colspan="7">Model {model}: '
            f"{MODEL_NAMES.get(model, '')}</td></tr>"
        )
        for label, table, css in (("Paper", paper, "paper"), ("Ours", ours, "ours")):
            last = " rule" if label == "Ours" and i < len(models) - 1 else ""
            cells = "".join(
                f"<td>{cell(table.loc[model, c])}</td>" for c in TABLE5_COLUMNS
            )
            rows.append(
                f'<tr class="{css}{last}"><td class="label">{label}</td>{cells}</tr>'
            )
    return f"""<table>
<thead>
<tr><th class="label"></th><th class="group" colspan="3">LT<sup>Q</sup> (puts, K/F = 0.9)</th>
    <th class="group" colspan="3">RT<sup>Q</sup> (calls, K/F = 1.1)</th></tr>
<tr><th class="label"></th><th>True</th><th>Median</th><th>MAD</th>
    <th>True</th><th>Median</th><th>MAD</th></tr>
</thead>
<tbody>
{chr(10).join(rows)}
</tbody>
</table>"""


def table5_notes(ours, paper, n_days, tau_days, model_a_note) -> list[str]:
    """The notes under Table 5, every number computed from the tables."""
    bias, paper_bias = table5_bias(ours), table5_bias(paper)
    compared = ["lt_true", "lt_median", "rt_true", "rt_median"]
    largest_gap = (ours[compared] - paper.loc[ours.index, compared]).abs().max().max()

    def span(x):
        low, high = round(float(100 * x.min())), round(float(100 * x.max()))
        if low == high:
            return f"{low}%"
        return f"{low}&ndash;{high}%" if low >= 0 else f"{low}% to {high}%"

    return [
        (
            "The option-based measures overstate the true jump tails, because options "
            "with a few weeks to expiry also pay off from ordinary volatility: the "
            f"median estimate is above the truth by {span(bias['lt'])} for "
            f"LT<sup>Q</sup> and {span(bias['rt'])} for RT<sup>Q</sup> across the four "
            f"models (paper: {span(paper_bias['lt'])} and {span(paper_bias['rt'])})."
        ),
        f"Our true values and medians are within {largest_gap:.4f} of the paper's.",
        (
            f"Option prices are simulated on {n_days:,} days from four models whose "
            f"true jump tails are known, with {tau_days:g} trading days to expiry, and "
            "the tail measures are computed from those prices as from the real "
            "options (Section VI.C; table5_monte_carlo.py). True: the jump-only value. "
            f"MAD: median absolute deviation across days. {model_a_note}"
        ),
    ]


def table5_page(ours, paper, n_days, tau_days, model_a_note) -> str:
    return table_page(
        "Table 5: Monte Carlo check of the option-based tail measures",
        table5_html(ours, paper),
        table5_notes(ours, paper, n_days, tau_days, model_a_note),
    )


def table5_with_paper(ours: pd.DataFrame, paper: pd.DataFrame) -> pd.DataFrame:
    """One row per model: our columns, then the paper's with a ``paper_`` prefix."""
    return (
        ours[TABLE5_COLUMNS]
        .join(paper[TABLE5_COLUMNS].add_prefix("paper_"))
        .reset_index()
    )


if __name__ == "__main__":
    from q_tail_measures import load_q_tail_measures
    from table5_monte_carlo import MODEL_A_NOTE, N_DAYS, PAPER_TABLE_V, TAU

    comparison = pd.read_csv(OUTPUT_DIR / "table7_q_tail_parameters.csv")
    means = pd.read_csv(OUTPUT_DIR / "table7_tail_means.csv")
    TABLE7_PAGE.write_text(
        table7_page(
            comparison,
            means,
            load_q_tail_measures()["date"].min(),  # the first option date
            config("ESTIMATION_END_DATE"),
            image=OUTPUT_DIR / "table7_tail_fit.png",
            update=pd.read_csv(TABLE7_UPDATE),
            update_end=config("UPDATE_END_DATE"),
        ),
        encoding="utf-8",
    )
    comparison.to_parquet(TABLE7_DATA, index=False)
    ours = pd.read_csv(OUTPUT_DIR / "table5.csv", index_col="model")
    table5_with_paper(ours, PAPER_TABLE_V).to_parquet(TABLE5_DATA, index=False)
    TABLE5_PAGE.write_text(
        table5_page(ours, PAPER_TABLE_V, N_DAYS, round(TAU * 252), MODEL_A_NOTE),
        encoding="utf-8",
    )
    print(f"Wrote {TABLE7_PAGE} and {TABLE5_PAGE}")
