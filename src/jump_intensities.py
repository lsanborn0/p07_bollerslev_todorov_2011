"""Table 1: mean jump intensities under Q and P, from the fitted jump tails.

Bollerslev and Todorov (2011, working paper, Table 1 on page 18) report the
annualized intensity of jumps larger than 7.5%, 10% and 20% (rises) and smaller
than -7.5%, -10% and -20% (falls), under the risk-neutral measure Q and the
statistical measure P. Jump sizes are percentage changes in the price level.

Each entry comes from a fitted generalized Pareto tail (tail_integrals.py): the
average yearly rate of jumps beyond the tail's truncation level ``tr``, times
the share of those jumps that are also larger than the given move,

    intensity(move) = rate * (1 + xi * (psi(move) - tr) / sigma) ** (-1 / xi),

where psi puts the move on its tail's scale (a rise of 10% is 0.10, a fall of
10% is 1 / (1 - 0.10)). Standard errors follow from the covariance of the
estimates (xi, sigma, rate) by the delta method.

- Under Q (step 3), the fit is Table 7's exactly identified GMM, recomputed
  here with estimate_q_tails.py because Table 1's standard errors need the
  covariance of the estimates, which Table 7 does not report. Its truncation
  levels are the 7.5% moves themselves, so the +-7.5% rows equal Table 7's rate
  parameters (0.5551 and 0.9888 in the paper).
- Under P (step 5), the fit is Table 6's model, from high-frequency data, with
  tr = e^0.006 - 1 (rises) and e^0.006 (falls). Its rate is the average yearly
  rate of moves beyond tr over full days, which under the paper's (3.6)
  combines Table 6's alpha_0 and alpha_1 terms with the mean variance.
  p_tail_fit.py saves it to ``_data/p_tail_fit.parquet`` in the format of
  ``tail_fits_to_frame``, and this script reads it (``load_p_tail_fits``). Its
  sample is September 2003 - December 2008 (README, deviation 1).

Outputs, in ``_output/``:
 - ``table1_jump_intensities.csv/.tex``: our intensities and standard errors
   next to Table 1's.
 - ``table1_jump_intensities.png/.pdf``: intensity against jump size, ours and
   the paper's.
 - ``table1_jump_intensities.html``: an interactive version of the figure for the
   ChartBook site, whose dataframe is ``_data/table1_jump_intensities.parquet``.
"""

from dataclasses import dataclass
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import numpy as np
import pandas as pd
from plotly.subplots import make_subplots

from estimate_q_tails import (
    ESTIMATION_END_DATE,
    HAC_LAGS,
    gmm_covariance,
    moment_panel,
    paper_theta,
    solve_tail_parameters,
)
from q_tail_measures import load_q_tail_measures
from samples import REPLICATION, sample_from_argv
from settings import config
from tail_integrals import TRUNCATION, jump_rate, psi

DATA_DIR = Path(config("DATA_DIR"))
OUTPUT_DIR = Path(config("OUTPUT_DIR"))
P_TAIL_FIT_PATH = DATA_DIR / "p_tail_fit.parquet"

PARAMETERS = ("xi", "sigma", "rate")
JUMP_SIZES = (0.075, 0.10, 0.20)
# Table 1 of the working paper: (intensity, standard error), keyed by
# (measure, side, jump size). Used for the exhibits; the tests keep their own copy.
PAPER_TABLE_1 = {
    ("Q", "right", 0.075): (0.5551, 0.0443),
    ("Q", "right", 0.10): (0.2026, 0.0206),
    ("Q", "right", 0.20): (0.0069, 0.0014),
    ("Q", "left", 0.075): (0.9888, 0.0525),
    ("Q", "left", 0.10): (0.5640, 0.0346),
    ("Q", "left", 0.20): (0.0862, 0.0084),
    ("P", "right", 0.075): (0.0098, 0.0142),
    ("P", "right", 0.10): (0.0050, 0.0083),
    ("P", "right", 0.20): (0.0010, 0.0022),
    ("P", "left", 0.075): (0.0036, 0.0048),
    ("P", "left", 0.10): (0.0017, 0.0026),
    ("P", "left", 0.20): (0.0002, 0.0005),
}
# Colors: ours and the paper's (a colorblind-safe pair).
OURS, PAPER = "#2a78d6", "#eb6834"


@dataclass(frozen=True, eq=False)
class TailFit:
    """A fitted jump tail: GPD shape ``xi`` and scale ``sigma`` (psi scale), and ``rate``,
    the average yearly rate of jumps beyond the truncation level ``tr``.

    ``cov`` is the covariance matrix of the estimates (xi, sigma, rate), in that order.
    """

    side: str
    xi: float
    sigma: float
    rate: float
    tr: float
    cov: np.ndarray


def jump_size_label(side, move):
    """Table 1's row label, e.g. '> 10%' for rises and '< -10%' for falls."""
    return f"{'> ' if side == 'right' else '< -'}{100 * move:g}%"


def intensity_gradient(move, fit):
    """Derivatives of the intensity of jumps larger than ``move`` in (xi, sigma, rate).

    With u = 1 + xi (y - tr) / sigma and share = u^(-1/xi), the intensity is
    rate * share, and

        d log(share) / d xi    = log(u) / xi^2 - (y - tr) / (xi sigma u)
        d log(share) / d sigma = (y - tr) / (sigma^2 u).

    At the truncation level (y = tr) only the rate matters: the gradient is (0, 0, 1).
    """
    excess = psi(move, fit.side) - fit.tr
    u = 1 + fit.xi * excess / fit.sigma
    share = u ** (-1 / fit.xi)
    d_xi = np.log(u) / fit.xi**2 - excess / (fit.xi * fit.sigma * u)
    d_sigma = excess / (fit.sigma**2 * u)
    return np.array([fit.rate * share * d_xi, fit.rate * share * d_sigma, share])


def jump_intensities(fit, moves=JUMP_SIZES):
    """Mean yearly intensity of jumps larger than each move, with delta-method standard errors."""
    rows = []
    for move in moves:
        intensity = jump_rate(move, fit.side, fit.rate, fit.xi, fit.sigma, fit.tr)
        gradient = intensity_gradient(move, fit)
        rows.append(
            {
                "side": fit.side,
                "move": move,
                "intensity": float(intensity),
                "std_error": float(np.sqrt(gradient @ fit.cov @ gradient)),
            }
        )
    return pd.DataFrame(rows)


def q_tail_fits(measures, start=None, end=ESTIMATION_END_DATE, lags=HAC_LAGS):
    """Table 7's fitted Q tails, with the covariance of the estimates, for both sides."""
    fits = {}
    for side in ("left", "right"):
        panel = moment_panel(measures, side, start, end)
        theta = solve_tail_parameters(panel.mean().to_numpy(), side)
        cov = gmm_covariance(theta, panel, side, lags)
        fits[side] = TailFit(side, *theta, TRUNCATION[side], cov)
    return fits


def paper_q_tail_fits():
    """The paper's Table 7 estimates as fitted tails (covariance unknown, set to zero)."""
    return {
        side: TailFit(side, *paper_theta(side), TRUNCATION[side], np.zeros((3, 3)))
        for side in ("left", "right")
    }


def tail_fits_to_frame(fits):
    """Fitted tails as a tidy table: one row per side and parameter, the covariance as columns.

    This is the format in which step 5 should save the P tail fit for Table 1.
    """
    rows = []
    for fit in fits.values():
        for i, name in enumerate(PARAMETERS):
            row = {"side": fit.side, "parameter": name, "estimate": getattr(fit, name)}
            row["tr"] = fit.tr
            row.update({f"cov_{p}": fit.cov[i, j] for j, p in enumerate(PARAMETERS)})
            rows.append(row)
    return pd.DataFrame(rows)


def tail_fits_from_frame(frame):
    """Inverse of ``tail_fits_to_frame``."""
    fits = {}
    for side, rows in frame.groupby("side"):
        rows = rows.set_index("parameter").loc[list(PARAMETERS)]
        estimate = rows["estimate"].astype(float)
        cov = rows[[f"cov_{p}" for p in PARAMETERS]].to_numpy(dtype=float)
        fits[side] = TailFit(
            side, *(estimate[p] for p in PARAMETERS), float(rows["tr"].iloc[0]), cov
        )
    return fits


def load_p_tail_fits(path=P_TAIL_FIT_PATH):
    """The P tail fit saved by step 5, or None while there is none."""
    path = Path(path)
    if not path.exists():
        return None
    return tail_fits_from_frame(pd.read_parquet(path))


def table1(fits):
    """Table 1 in tidy form: one row per measure (Q, P), side and jump size, next to the paper.

    ``fits`` maps "Q" and "P" to {"left": TailFit, "right": TailFit}, or to
    None when that fit is not available, which leaves its rows NaN.
    """
    rows = []
    for measure in ("Q", "P"):
        sides = fits.get(measure)
        for side in ("right", "left"):
            ours = None if sides is None else jump_intensities(sides[side])
            for i, move in enumerate(JUMP_SIZES):
                paper, paper_se = PAPER_TABLE_1[(measure, side, move)]
                rows.append(
                    {
                        "measure": measure,
                        "side": side,
                        "move": move,
                        "jump_size": jump_size_label(side, move),
                        "intensity": np.nan if ours is None else ours["intensity"][i],
                        "std_error": np.nan if ours is None else ours["std_error"][i],
                        "paper": paper,
                        "paper_std_error": paper_se,
                    }
                )
    return pd.DataFrame(rows)


def write_table1_latex(table, path):
    """LaTeX tabular of Table 1: intensity (standard error), the paper's and ours, under Q and P."""

    def number(x):
        # Four decimals like the paper; values below 1e-4 (our P falls) would
        # print as 0.0000, so they get scientific notation.
        if x == 0 or abs(x) >= 1e-4:
            return f"{x:.4f}"
        mantissa, exponent = f"{x:.1e}".split("e")
        return rf"${mantissa} \times 10^{{{int(exponent)}}}$"

    def cell(value, se):
        return "--" if np.isnan(value) else f"{number(value)} ({number(se)})"

    rows = table.set_index(["measure", "side", "move"])
    lines = [
        r"\begin{tabular}{lcccc}",
        r"\toprule",
        r" & \multicolumn{2}{c}{Under $\mathbb{Q}$} & \multicolumn{2}{c}{Under $\mathbb{P}$} \\",
        r"\cmidrule(lr){2-3} \cmidrule(lr){4-5}",
        r"Jump size & Paper & Ours & Paper & Ours \\",
        r"\midrule",
    ]
    for side in ("right", "left"):
        if side == "left":
            lines.append(r"\addlinespace")
        for move in JUMP_SIZES:
            q, p = rows.loc[("Q", side, move)], rows.loc[("P", side, move)]
            label = jump_size_label(side, move).replace(" ", "").replace("%", r"\%")
            lines.append(
                f"${label}$ & {cell(q['paper'], q['paper_std_error'])} "
                f"& {cell(q['intensity'], q['std_error'])} "
                f"& {cell(p['paper'], p['paper_std_error'])} "
                f"& {cell(p['intensity'], p['std_error'])} \\\\"
            )
    lines += [r"\bottomrule", r"\end{tabular}", ""]
    Path(path).write_text("\n".join(lines))


def plot_jump_intensities(fits):
    """Intensity of jumps larger than each size: our fitted tails, the paper's, and Table 1."""
    paper_q = paper_q_tail_fits()
    grid = np.linspace(0.075, 0.25, 176)
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.4), sharey=True)
    panels = [
        ("left", "Falls: jumps below -x", "Size of fall x (%)"),
        ("right", "Rises: jumps above x", "Size of rise x (%)"),
    ]
    for ax, (side, title, xlabel) in zip(axes, panels):
        ours = jump_intensities(fits["Q"][side], grid)
        x = 100 * grid
        ax.fill_between(
            x,
            ours["intensity"] - 2 * ours["std_error"],
            ours["intensity"] + 2 * ours["std_error"],
            color=OURS,
            alpha=0.15,
            linewidth=0,
        )
        ax.plot(
            x, ours["intensity"], color=OURS, lw=1.8, label="Ours, under Q (±2 s.e.)"
        )
        paper_curve = jump_intensities(paper_q[side], grid)["intensity"]
        ax.plot(
            x, paper_curve, "--", color=PAPER, lw=1.8, label="Paper, under Q (Table 7)"
        )
        sizes = 100 * np.array(JUMP_SIZES)
        ax.plot(
            sizes,
            [PAPER_TABLE_1[("Q", side, m)][0] for m in JUMP_SIZES],
            "o",
            mfc="white",
            mec=PAPER,
            mew=1.5,
            ms=7,
            label="Paper, under Q (Table 1)",
        )
        if fits.get("P") is not None:
            ours_p = jump_intensities(fits["P"][side], grid)["intensity"]
            ax.plot(x, ours_p, ":", color=OURS, lw=1.8, label="Ours, under P")
        ax.plot(
            sizes,
            [PAPER_TABLE_1[("P", side, m)][0] for m in JUMP_SIZES],
            "s",
            mfc="white",
            mec=PAPER,
            mew=1.5,
            ms=7,
            label="Paper, under P (Table 1)",
        )
        ax.set_yscale("log")
        # Decade ticks: with our P curves the axis spans about ten decades.
        ax.yaxis.set_major_locator(mticker.LogLocator(base=10, numticks=12))
        ax.yaxis.set_major_formatter(mticker.LogFormatterMathtext())
        ax.yaxis.set_minor_formatter(mticker.NullFormatter())
        ax.set_xticks([7.5, 10, 15, 20, 25])
        ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda v, _: f"{v:g}"))
        ax.set_title(title, fontsize=11)
        ax.set_xlabel(xlabel)
        ax.grid(alpha=0.3, which="both")
    axes[0].set_ylabel("Jumps per year (log scale)")
    handles, labels = axes[0].get_legend_handles_labels()
    # One row fits four entries; with our P curve too, use two rows.
    ncol = len(labels) if len(labels) <= 4 else 3
    fig.legend(handles, labels, loc="lower center", ncol=ncol, frameon=False)
    fig.tight_layout(rect=(0, 0.08 if ncol == len(labels) else 0.13, 1, 1))
    return fig


def plot_jump_intensities_html(table):
    """Table 1 as an interactive chart for the site: jumps per year against jump size,
    ours and the paper's, under Q and P."""
    fig = make_subplots(
        rows=1,
        cols=2,
        shared_yaxes=True,
        subplot_titles=("Falls: jumps below -x", "Rises: jumps above x"),
    )
    styles = {"Q": ("solid", "circle"), "P": ("dot", "square")}
    hover = "%{y:.3g} a year (s.e. %{customdata:.2g})<extra></extra>"
    for col, side in enumerate(("left", "right"), start=1):
        for measure, (dash, symbol) in styles.items():
            rows = table[(table["side"] == side) & (table["measure"] == measure)]
            rows = rows.sort_values("move")
            x = 100 * rows["move"]
            fig.add_scatter(
                x=x,
                y=rows["intensity"],
                customdata=rows["std_error"],
                mode="lines+markers",
                line={"color": OURS, "dash": dash},
                marker={"color": OURS, "symbol": symbol, "size": 8},
                name=f"Ours, under {measure}",
                legendgroup=f"ours_{measure}",
                showlegend=col == 1,
                hovertemplate=hover,
                row=1,
                col=col,
            )
            fig.add_scatter(
                x=x,
                y=rows["paper"],
                customdata=rows["paper_std_error"],
                mode="markers",
                marker={
                    "color": PAPER,
                    "symbol": f"{symbol}-open",
                    "size": 10,
                    "line": {"width": 2},
                },
                name=f"Paper, under {measure} (Table 1)",
                legendgroup=f"paper_{measure}",
                showlegend=col == 1,
                hovertemplate=hover,
                row=1,
                col=col,
            )
    fig.update_yaxes(type="log", exponentformat="power")
    fig.update_yaxes(title_text="Jumps per year (log scale)", row=1, col=1)
    fig.update_xaxes(title_text="Size of the jump x (%)", tickvals=[7.5, 10, 20])
    fig.update_layout(
        template="plotly_white", height=500, legend={"orientation": "h", "y": -0.2}
    )
    return fig


if __name__ == "__main__":
    # Replication: Q on Jan 1996 - Jun 2007, P on Sep 2003 - Dec 2008. Update: both
    # re-estimated through UPDATE_END_DATE (Q on the joined measures; P from
    # p_tail_fit_update.parquet, built by `python p_tail_fit.py update`).
    from q_tail_measures import load_full_q_tail_measures

    sample = sample_from_argv()
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    measures = (
        load_q_tail_measures() if sample == REPLICATION else load_full_q_tail_measures()
    )
    p_fit_path = sample.path(DATA_DIR, "p_tail_fit", "parquet")
    fits = {
        "Q": q_tail_fits(measures, end=sample.q_estimation_end),
        "P": load_p_tail_fits(p_fit_path),
    }
    table = table1(fits)
    stem = "table1_jump_intensities"
    table.to_csv(sample.path(OUTPUT_DIR, stem, "csv"), index=False)
    table.to_parquet(
        sample.path(DATA_DIR, "table1_jump_intensities", "parquet"), index=False
    )
    write_table1_latex(table, sample.path(OUTPUT_DIR, stem, "tex"))

    fig = plot_jump_intensities(fits)
    fig.savefig(sample.path(OUTPUT_DIR, stem, "png"), dpi=200)
    fig.savefig(sample.path(OUTPUT_DIR, stem, "pdf"))
    plt.close(fig)
    plot_jump_intensities_html(table).write_html(
        sample.path(OUTPUT_DIR, stem, "html"), include_plotlyjs=True
    )

    if fits["P"] is None:
        print(f"P column left empty: no P tail fit at {p_fit_path} (step 5).")
    print(table.to_string(index=False, float_format="{:.4f}".format))
