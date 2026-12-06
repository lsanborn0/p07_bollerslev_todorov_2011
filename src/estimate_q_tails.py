"""Estimate the risk-neutral (Q) jump-tail parameters of Table 7 by exactly identified GMM.

Bollerslev and Todorov (2011, working paper, Appendix A.2, page 39). For each
tail, the three parameters theta = (xi, sigma, rate) of the generalized Pareto
tail model solve

    mean_t LT^Q_t(k_j) = E[LT^Q(k_j); theta],   j = 1, 2, 3   (left tail, puts)
    mean_t RT^Q_t(k_j) = E[RT^Q(k_j); theta],   j = 1, 2, 3   (right tail, calls)

at K/F = 0.925, 0.9125, 0.9 and 1.075, 1.0875, 1.1, with the model means from
tail_integrals.py. Three moments and three parameters per tail make the system
exactly identified: the estimate sets the sample moments exactly equal to the
model's, so the GMM weighting matrix plays no role.

Solving: ``rate`` (alpha * nu_bar(tr), the yearly rate of jumps beyond 7.5%)
scales all three model means, so the two ratios of the sample means pin down
(xi, sigma), and rate then follows from the first mean.

Standard errors: by the delta method, Var(theta_hat) = G^-1 (Omega / T) G^-1'
with G the Jacobian of the model means in theta, Omega the long-run covariance
of the three daily measures, and T the number of days. The daily measures are
very persistent (each option series is used for up to a month, and volatility
is persistent), so Omega must allow for autocorrelation. The paper does not say
how it computed Table 7's standard errors; we use the Parzen kernel with 70 lags
that it reports for its rank test on these daily option measures (Table 4;
Table 3 uses the same kernel for the realized P-side measures).

Sample: January 1996 (the start of OptionMetrics) through ESTIMATION_END_DATE
(June 2007), as in the paper. Change the window through the function arguments,
e.g. for the update.

Outputs, in ``_output/``:
 - ``table7_q_tail_parameters.csv/.tex``: our estimates and standard errors next to Table 7.
 - ``table7_tail_means.csv/.tex``: the six sample means (the GMM inputs) next to
   the means implied by the paper's estimates.
 - ``table7_tail_fit.png/.pdf``: the fitted mean tail measures across moneyness,
   ours and the paper's, with our six sample means.
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import numpy as np
import pandas as pd
from scipy.optimize import least_squares

from q_tail_measures import load_full_q_tail_measures, load_q_tail_measures
from samples import REPLICATION, sample_from_argv
from settings import config
from tail_integrals import (
    MONEYNESS,
    TRUNCATION,
    call_tail_integral,
    expected_tail_measure,
    put_tail_integral,
)

OUTPUT_DIR = Path(config("OUTPUT_DIR"))
ESTIMATION_END_DATE = pd.Timestamp(config("ESTIMATION_END_DATE"))

PARAMETERS = ("xi", "sigma", "rate")
HAC_LAGS = 70  # Parzen kernel lag length the paper uses for Table 4 (and Table 3)
# Table 7 of the working paper: (estimate, standard error), used for the exhibits.
PAPER_TABLE_7 = {
    ("left", "xi"): (0.2581, 0.02816),
    ("left", "sigma"): (0.0497, 0.0021),
    ("left", "rate"): (0.9888, 0.0525),
    ("right", "xi"): (0.0793, 0.0147),
    ("right", "sigma"): (0.0238, 0.0010),
    ("right", "rate"): (0.5551, 0.0443),
}
LATEX_LABELS = {
    ("left", "xi"): r"$\xi^{-}_{\mathbb{Q}}$",
    ("left", "sigma"): r"$\sigma^{-}_{\mathbb{Q}}$",
    (
        "left",
        "rate",
    ): r"$\alpha^{-}_{\mathbb{Q}}\bar{\nu}^{\mathbb{Q}-}_{\psi}\left(\frac{1}{1-0.075}\right)$",
    ("right", "xi"): r"$\xi^{+}_{\mathbb{Q}}$",
    ("right", "sigma"): r"$\sigma^{+}_{\mathbb{Q}}$",
    (
        "right",
        "rate",
    ): r"$\alpha^{+}_{\mathbb{Q}}\bar{\nu}^{\mathbb{Q}+}_{\psi}(0.075)$",
}


def paper_theta(side):
    """The paper's Table 7 estimates for one tail, as (xi, sigma, rate)."""
    return tuple(PAPER_TABLE_7[(side, p)][0] for p in PARAMETERS)


def moment_panel(measures, side, start=None, end=ESTIMATION_END_DATE):
    """Daily measures at one tail's three moneyness levels (closest to the money first).

    Rows are trading days in [start, end] with all three measures available.
    """
    sub = measures[measures["side"] == side]
    if start is not None:
        sub = sub[sub["date"] >= pd.Timestamp(start)]
    if end is not None:
        sub = sub[sub["date"] <= pd.Timestamp(end)]
    wide = sub.pivot(index="date", columns="moneyness", values="measure")
    return wide[list(MONEYNESS[side])].dropna()


def model_means(theta, side):
    """Model-implied mean tail measures at the tail's three moneyness levels."""
    xi, sigma, rate = theta
    return np.array(
        [
            float(expected_tail_measure(m, side, rate, xi, sigma))
            for m in MONEYNESS[side]
        ]
    )


def solve_tail_parameters(means, side):
    """Exactly identified GMM: the (xi, sigma, rate) whose model means equal ``means``.

    ``means`` are the sample means at MONEYNESS[side], closest to the money
    first. Raises if no (xi, sigma) with 0 < xi < 1 matches the two mean ratios.

    >>> theta = (0.2581, 0.0497, 0.9888)
    >>> np.round(solve_tail_parameters(model_means(theta, "left"), "left"), 6).tolist()
    [0.2581, 0.0497, 0.9888]
    """
    means = np.asarray(means, dtype=float)
    if np.any(~np.isfinite(means)) or np.any(means <= 0):
        raise ValueError(f"sample means must be positive, got {means}")
    integral = call_tail_integral if side == "right" else put_tail_integral
    levels = np.asarray(MONEYNESS[side])
    target = np.log(means[1:] / means[0])

    def residuals(p):
        values = integral(levels, p[0], np.exp(p[1]))
        return np.log(values[1:] / values[0]) - target

    # Try starting points until one solves the two equations exactly; the extra
    # starts only matter if the solver stalls from the first one.
    starts = [(0.2, 0.03)] + [
        (x, s) for x in (0.1, 0.3, 0.6) for s in (0.01, 0.03, 0.1)
    ]
    for xi0, sigma0 in starts:
        fit = least_squares(
            residuals,
            x0=[xi0, np.log(sigma0)],
            bounds=([1e-3, np.log(1e-4)], [0.99, 0.0]),
            xtol=1e-15,
            ftol=1e-15,
            gtol=1e-15,
        )
        if np.max(np.abs(fit.fun)) <= 1e-10:
            break
    else:
        raise RuntimeError(
            f"{side} tail: no xi in (0, 1) matches the mean ratios {np.exp(target)}"
        )
    xi, sigma = float(fit.x[0]), float(np.exp(fit.x[1]))
    rate = float(means[0] / integral(levels[0], xi, sigma))
    return xi, sigma, rate


def parzen_weights(lags):
    """Parzen kernel weights for autocovariance lags 1..lags (bandwidth lags + 1).

    >>> np.round(parzen_weights(3), 4).tolist()
    [0.7188, 0.25, 0.0312]
    """
    x = np.arange(1, lags + 1) / (lags + 1)
    return np.where(x <= 0.5, 1 - 6 * x**2 + 6 * x**3, 2 * (1 - x) ** 3)


def long_run_covariance(values, lags=HAC_LAGS):
    """Parzen-kernel HAC estimate of the long-run covariance of the columns of ``values``.

    With ``lags=0`` this is the ordinary (biased, 1/T) sample covariance.
    """
    u = np.asarray(values, dtype=float)
    u = u - u.mean(axis=0)
    n = len(u)
    omega = u.T @ u / n
    for j, weight in enumerate(parzen_weights(lags), start=1):
        gamma = u[j:].T @ u[:-j] / n
        omega += weight * (gamma + gamma.T)
    return omega


def model_jacobian(theta, side, rel_step=1e-6):
    """Derivatives of the three model means with respect to (xi, sigma, rate)."""
    theta = np.asarray(theta, dtype=float)
    jac = np.empty((3, 3))
    for i in range(3):
        step = rel_step * abs(theta[i])
        up, down = theta.copy(), theta.copy()
        up[i] += step
        down[i] -= step
        jac[:, i] = (model_means(up, side) - model_means(down, side)) / (2 * step)
    return jac


def gmm_covariance(theta, panel, side, lags=HAC_LAGS):
    """Delta-method covariance matrix of the exactly identified GMM estimate (xi, sigma, rate)."""
    jac_inv = np.linalg.inv(model_jacobian(theta, side))
    omega = long_run_covariance(panel.to_numpy(), lags)
    return jac_inv @ omega @ jac_inv.T / len(panel)


def gmm_standard_errors(theta, panel, side, lags=HAC_LAGS):
    """Delta-method standard errors of the exactly identified GMM estimate."""
    return np.sqrt(np.diag(gmm_covariance(theta, panel, side, lags)))


def estimate_q_tail_parameters(
    measures, start=None, end=ESTIMATION_END_DATE, lags=HAC_LAGS
):
    """Table 7: GMM estimates and standard errors for both tails, in tidy format."""
    rows = []
    for side in ("left", "right"):
        panel = moment_panel(measures, side, start, end)
        theta = solve_tail_parameters(panel.mean().to_numpy(), side)
        se = gmm_standard_errors(theta, panel, side, lags)
        for name, value, error in zip(PARAMETERS, theta, se):
            rows.append(
                {
                    "side": side,
                    "parameter": name,
                    "estimate": value,
                    "std_error": error,
                    "n_days": len(panel),
                    "first_date": panel.index.min(),
                    "last_date": panel.index.max(),
                }
            )
    return pd.DataFrame(rows)


def tail_means_table(measures, start=None, end=ESTIMATION_END_DATE, lags=HAC_LAGS):
    """Sample means of the six measures (with HAC standard errors) and the paper-implied means."""
    rows = []
    for side in ("left", "right"):
        panel = moment_panel(measures, side, start, end)
        se = np.sqrt(np.diag(long_run_covariance(panel.to_numpy(), lags)) / len(panel))
        implied = model_means(paper_theta(side), side)
        for j, level in enumerate(MONEYNESS[side]):
            rows.append(
                {
                    "side": side,
                    "moneyness": level,
                    "mean": panel[level].mean(),
                    "std_error": se[j],
                    "paper_implied_mean": implied[j],
                }
            )
    return pd.DataFrame(rows)


def table7_comparison(estimates):
    """Our estimates next to the paper's, one row per tail and parameter."""
    table = estimates[["side", "parameter", "estimate", "std_error"]].copy()
    keys = list(zip(table["side"], table["parameter"]))
    table["paper_estimate"] = [PAPER_TABLE_7[k][0] for k in keys]
    table["paper_std_error"] = [PAPER_TABLE_7[k][1] for k in keys]
    return table


def write_table7_latex(comparison, path):
    """LaTeX tabular of Table 7: paper and ours, estimate (standard error)."""
    lines = [
        r"\begin{tabular}{lcccc}",
        r"\toprule",
        r" & \multicolumn{2}{c}{Paper (Table 7)} & \multicolumn{2}{c}{Ours} \\",
        r"\cmidrule(lr){2-3} \cmidrule(lr){4-5}",
        r"Parameter & Estimate & St.\ error & Estimate & St.\ error \\",
        r"\midrule",
    ]
    for side, title in [("left", "Left tail"), ("right", "Right tail")]:
        lines.append(rf"\multicolumn{{5}}{{l}}{{\textit{{{title}}}}} \\")
        for _, r in comparison[comparison["side"] == side].iterrows():
            label = LATEX_LABELS[(side, r["parameter"])]
            lines.append(
                f"{label} & {r['paper_estimate']:.4f} & {r['paper_std_error']:.4f} "
                f"& {r['estimate']:.4f} & {r['std_error']:.4f} \\\\"
            )
    lines += [r"\bottomrule", r"\end{tabular}", ""]
    Path(path).write_text("\n".join(lines))


def write_means_latex(means, path):
    """LaTeX tabular of the six sample means (in percent) and the paper-implied means."""
    lines = [
        r"\begin{tabular}{llccc}",
        r"\toprule",
        r"Measure & $K/F$ & Ours (\%) & St.\ error & Implied by Table 7 (\%) \\",
        r"\midrule",
    ]
    for _, r in means.iterrows():
        name = r"$LT^{\mathbb{Q}}$" if r["side"] == "left" else r"$RT^{\mathbb{Q}}$"
        lines.append(
            f"{name} & {r['moneyness']:.4f} & {100 * r['mean']:.3f} "
            f"& {100 * r['std_error']:.3f} & {100 * r['paper_implied_mean']:.3f} \\\\"
        )
    lines += [r"\bottomrule", r"\end{tabular}", ""]
    Path(path).write_text("\n".join(lines))


def plot_tail_fit(estimates, means):
    """Fitted mean tail measure across moneyness: ours, the paper's, and our sample means."""
    est = estimates.set_index(["side", "parameter"])["estimate"]
    fig, axes = plt.subplots(1, 2, figsize=(10, 4))
    for ax, side in zip(axes, ("left", "right")):
        tr = TRUNCATION[side]
        if side == "left":
            grid = np.linspace(0.80, 1 / tr, 200)
            title, xlabel = r"Left tail: $E[LT^Q(k)]$", "Put moneyness K/F"
        else:
            grid = np.linspace(1 + tr, 1.20, 200)
            title, xlabel = r"Right tail: $E[RT^Q(k)]$", "Call moneyness K/F"
        ours = tuple(est[(side, p)] for p in PARAMETERS)
        for theta, label, style in [
            (ours, "Our fit", "-"),
            (paper_theta(side), "Paper (Table 7)", "--"),
        ]:
            xi, sigma, rate = theta
            ax.plot(
                grid,
                100 * expected_tail_measure(grid, side, rate, xi, sigma),
                style,
                label=label,
            )
        sample = means[means["side"] == side]
        ax.plot(
            sample["moneyness"],
            100 * sample["mean"],
            "o",
            color="black",
            label="Our sample means",
        )
        ax.set_yscale("log")
        ax.yaxis.set_major_locator(mticker.LogLocator(base=10, subs=(1, 2, 5)))
        ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda y, _: f"{y:g}"))
        ax.yaxis.set_minor_formatter(mticker.NullFormatter())
        ax.set_title(title, fontsize=11)
        ax.set_xlabel(xlabel)
        ax.set_ylabel("Annualized percent (log scale)")
        ax.grid(alpha=0.3, which="both")
        ax.legend(frameon=False)
    fig.tight_layout()
    return fig


if __name__ == "__main__":
    # Replication: Jan 1996 - Jun 2007. Update: re-estimated on Jan 1996 -
    # UPDATE_END_DATE, the replication's measures joined to the update's.
    sample = sample_from_argv()
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    measures = (
        load_q_tail_measures() if sample == REPLICATION else load_full_q_tail_measures()
    )
    end = sample.q_estimation_end
    estimates = estimate_q_tail_parameters(measures, end=end)
    comparison = table7_comparison(estimates)
    comparison.to_csv(
        sample.path(OUTPUT_DIR, "table7_q_tail_parameters", "csv"), index=False
    )
    write_table7_latex(
        comparison, sample.path(OUTPUT_DIR, "table7_q_tail_parameters", "tex")
    )

    means = tail_means_table(measures, end=end)
    means.to_csv(sample.path(OUTPUT_DIR, "table7_tail_means", "csv"), index=False)
    write_means_latex(means, sample.path(OUTPUT_DIR, "table7_tail_means", "tex"))

    fig = plot_tail_fit(estimates, means)
    fig.savefig(sample.path(OUTPUT_DIR, "table7_tail_fit", "png"), dpi=200)
    fig.savefig(sample.path(OUTPUT_DIR, "table7_tail_fit", "pdf"))
    plt.close(fig)

    first, last = estimates["first_date"].min(), estimates["last_date"].max()
    print(
        f"Table 7 sample: {first:%Y-%m-%d} to {last:%Y-%m-%d}, {estimates['n_days'].iloc[0]:,} days"
    )
    print(comparison.to_string(index=False, float_format="{:.4f}".format))
