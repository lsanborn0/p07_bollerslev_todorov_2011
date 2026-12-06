"""Validate Table 1's extrapolation: do deeper out-of-the-money options agree with the fitted Q tails?

Table 7's GMM fits the generalized Pareto tails to options 7.5% to 10% out of
the money, and Table 1's 20% rows extrapolate those tails. This script prices
deeper options (K/F = 0.85 and 0.80 for puts, 1.15 and 1.20 for calls), which
the fit never used, and compares the shape they imply with the fitted one. The
reasoning is in test_validation_tail_extrapolation.py; the check levels and
tolerances are in validation_tolerances.py, which both the tests and this
script read, so the table reports exactly what the tests check.

Steps:
1. ``deep_tail_measures``: for every day in Table 7's window (January 1996 to
   June 2007), the tail measures at the reference level (K/F = 0.9 for puts,
   1.1 for calls) and at the deeper levels, computed exactly like the six
   Table 7 measures (q_tail_measures.py), with a flag saying whether the day's
   quotes reach each level and, for each deeper level, the bid, mid and ask of
   the first quoted option at or beyond it.
2. ``extrapolation_check``: on the days whose quotes reach a deeper level, the
   ratio of its mean measure to the reference level's mean measure (with a
   Parzen-kernel standard error), next to the ratio implied by our fitted tail
   (delta-method standard error) and by the paper's Table 7 estimates. As a
   diagnostic, it compares that first quoted option, day by day, with our
   fitted tail's value at the option's own strike: the share of days on which
   the fitted value lies inside the bid-ask quotes, below the bid (the quotes
   say the tail is fatter than the fit) or above the ask (thinner).

Outputs:
 - ``_data/q_tail_deep_measures.parquet``: the daily measures (tidy).
 - ``_output/tail_extrapolation_check.csv/.tex``: the validation table.
 - ``_output/tail_extrapolation_check.png/.pdf``: fitted tail shapes and the
   observed ratios.
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import numpy as np
import pandas as pd

from clean_optionmetrics import load_clean_options
from estimate_q_tails import ESTIMATION_END_DATE, HAC_LAGS, long_run_covariance
from jump_intensities import OURS, PAPER, paper_q_tail_fits, q_tail_fits
from q_tail_measures import SIDES, load_q_tail_measures, side_quotes, tail_measures_at
from risk_neutral_measures import TRADING_DAYS_PER_YEAR
from settings import config
from tail_integrals import TRUNCATION, call_tail_integral, put_tail_integral
from validation_tolerances import (
    DEEP_MONEYNESS,
    MIN_DAYS_REACHED,
    REFERENCE_MONEYNESS,
    extrapolation_tolerance,
)

DATA_DIR = Path(config("DATA_DIR"))
OUTPUT_DIR = Path(config("OUTPUT_DIR"))
DEEP_PATH = DATA_DIR / "q_tail_deep_measures.parquet"


def deep_tail_measures(clean, start=None, end=ESTIMATION_END_DATE):
    """Daily tail measures at the reference and deeper levels, for the days in [start, end].

    One row per day, side and level. On days when no quote reaches even the
    nearest deeper level, none of the deeper levels can be checked, so the vols
    are not solved: those rows have a NaN measure and ``bracketed`` False. For
    the deeper levels, ``quote_moneyness`` and ``quote_bid``, ``quote_mid`` and
    ``quote_ask`` describe the first quoted option at or beyond the level, with
    its prices scaled like the measures (forward price / (T - t) / F).
    """
    if start is not None:
        clean = clean[clean["date"] >= pd.Timestamp(start)]
    if end is not None:
        clean = clean[clean["date"] <= pd.Timestamp(end)]
    rows = []
    for date, day in clean.groupby("date", sort=True):
        tau_bus = int(day["bus_days_to_settlement"].iloc[0]) / TRADING_DAYS_PER_YEAR
        for side, (cp_flag, _) in SIDES.items():
            targets = (REFERENCE_MONEYNESS[side], *DEEP_MONEYNESS[side])
            quoted = day.loc[day["cp_flag"] == cp_flag, "moneyness"]
            nearest = DEEP_MONEYNESS[side][0]
            reaches = (
                quoted.min() <= nearest if side == "left" else quoted.max() >= nearest
            )
            solved = side_quotes(day, cp_flag) if reaches else None
            if solved is None:
                levels = [
                    {"moneyness": m, "measure": np.nan, "bracketed": False}
                    for m in targets
                ]
            else:
                forward, tau_cal, quotes = solved
                levels = tail_measures_at(
                    forward, tau_cal, quotes, cp_flag, targets, tau_bus
                )
                for level in levels[1:]:
                    level.update(
                        first_quote_beyond(quotes, level, side, tau_bus, forward)
                    )
            for level in levels:
                rows.append(
                    {
                        "date": date,
                        "side": side,
                        "moneyness": level["moneyness"],
                        "measure": level["measure"],
                        "bracketed": level["bracketed"],
                        **{k: level.get(k, np.nan) for k in QUOTE_COLUMNS},
                    }
                )
    return pd.DataFrame(rows)


QUOTE_COLUMNS = (
    "quote_moneyness",
    "quote_bid",
    "quote_mid",
    "quote_ask",
    "price_scale",
)


def first_quote_beyond(quotes, level, side, tau_bus, forward):
    """The quoted option at or beyond a level that is closest to it, priced like the measures.

    ``price_scale`` = (T - t) * F turns a measure back into a forward price in
    index points.
    """
    m = quotes["moneyness"]
    beyond = (
        quotes[m <= level["moneyness"]]
        if side == "left"
        else quotes[m >= level["moneyness"]]
    )
    if beyond.empty:
        return {}
    quote = beyond.iloc[-1] if side == "left" else beyond.iloc[0]  # sorted by moneyness
    scale = tau_bus * forward
    return {
        "quote_moneyness": quote["moneyness"],
        "quote_bid": quote["bid_fwd"] / scale,
        "quote_mid": quote["mid_fwd"] / scale,
        "quote_ask": quote["ask_fwd"] / scale,
        "price_scale": scale,
    }


def load_deep_tail_measures(data_dir=DATA_DIR):
    """Load the daily measures at the reference and deeper levels (tidy format)."""
    return pd.read_parquet(Path(data_dir) / "q_tail_deep_measures.parquet")


def ratio_of_means(values, lags=HAC_LAGS):
    """Ratio of the means of two columns, with a delta-method HAC standard error."""
    values = np.asarray(values, dtype=float)
    n = len(values)
    if n < 2:
        return np.nan, np.nan
    a, b = values.mean(axis=0)
    gradient = np.array([1 / b, -a / b**2])
    omega = long_run_covariance(values, min(lags, n - 1))
    variance = max(float(gradient @ omega @ gradient), 0.0) / n  # >= 0 up to rounding
    return a / b, float(np.sqrt(variance))


def fitted_ratio(fit, level, reference, rel_step=1e-6):
    """Ratio of a fitted tail's mean measures at ``level`` and ``reference``, with a delta-method s.e.

    The rate cancels, so the ratio depends only on (xi, sigma).
    """
    integral = put_tail_integral if fit.side == "left" else call_tail_integral

    def ratio(xi, sigma):
        return float(
            integral(level, xi, sigma, fit.tr) / integral(reference, xi, sigma, fit.tr)
        )

    theta = np.array([fit.xi, fit.sigma])
    gradient = np.empty(2)
    for i in range(2):
        step = rel_step * theta[i]
        up, down = theta.copy(), theta.copy()
        up[i] += step
        down[i] -= step
        gradient[i] = (ratio(*up) - ratio(*down)) / (2 * step)
    std_error = float(np.sqrt(gradient @ fit.cov[:2, :2] @ gradient))
    return ratio(*theta), std_error


def extrapolation_check(deep, fits, lags=HAC_LAGS):
    """Observed vs. fitted ratio of each deeper level's mean measure to the reference level's."""
    paper = paper_q_tail_fits()
    n_window = deep["date"].nunique()
    rows = []
    for side, levels in DEEP_MONEYNESS.items():
        reference = REFERENCE_MONEYNESS[side]
        sub = deep[deep["side"] == side]
        measure = sub.pivot(index="date", columns="moneyness", values="measure")
        reached = sub.pivot(index="date", columns="moneyness", values="bracketed")
        reached = reached.eq(True)  # a missing value counts as not reached
        for level in levels:
            days = reached[level] & reached[reference]
            observed, observed_se = ratio_of_means(
                measure.loc[days, [level, reference]], lags
            )
            model, model_se = fitted_ratio(fits[side], level, reference)
            quotes = quotes_against_fit(sub, days, level, reference, fits[side])
            row = {
                "side": side,
                "moneyness": level,
                "n_days": int(days.sum()),
                "share_of_days": days.sum() / n_window,
                "observed_ratio": observed,
                "observed_std_error": observed_se,
                "model_ratio": model,
                "model_std_error": model_se,
                "paper_model_ratio": fitted_ratio(paper[side], level, reference)[0],
            }
            row["relative_gap"] = observed / model - 1
            row["z_score"] = (observed - model) / np.hypot(observed_se, model_se)
            row.update(quotes)
            if row["n_days"] < MIN_DAYS_REACHED:
                row["result"] = f"not judged (fewer than {MIN_DAYS_REACHED} days)"
            else:
                met = abs(observed - model) <= extrapolation_tolerance(row)
                row["result"] = "met" if met else "not met"
            rows.append(row)
    return pd.DataFrame(rows)


def quotes_against_fit(sub, days, level, reference, fit):
    """Our fitted tail against the first quoted option beyond ``level``, day by day.

    Each day's fitted value at the option's own strike is the day's reference
    measure times the fitted shape, I(strike) / I(reference). Returns the share
    of days on which the fitted value lies inside the bid-ask quotes, below the
    bid or above the ask; on the days below the bid, the median bid and fitted
    value in index points (the minimum tick is 0.05); the sums of the bid, mid
    and ask over all days, each divided by the sum of the fitted values; and
    the median bid-ask spread relative to the mid.
    """
    keys = [
        "fit_inside_share",
        "fit_below_bid_share",
        "fit_above_ask_share",
        "median_bid_points_when_below",
        "median_fit_points_when_below",
        "bid_vs_fit",
        "mid_vs_fit",
        "ask_vs_fit",
        "median_spread_to_mid",
    ]
    rows = sub[sub["moneyness"] == level].set_index("date").loc[days[days].index]
    if rows.empty:
        return dict.fromkeys(keys, np.nan)
    ref = sub[sub["moneyness"] == reference].set_index("date")["measure"]
    integral = put_tail_integral if fit.side == "left" else call_tail_integral
    shape = integral(
        rows["quote_moneyness"].to_numpy(), fit.xi, fit.sigma, fit.tr
    ) / integral(reference, fit.xi, fit.sigma, fit.tr)
    fitted = ref.loc[rows.index].to_numpy() * shape
    bid, mid, ask = (rows[f"quote_{q}"].to_numpy() for q in ("bid", "mid", "ask"))
    below, above = bid > fitted, ask < fitted
    scale = rows["price_scale"].to_numpy()
    values = [
        np.mean(~below & ~above),
        below.mean(),
        above.mean(),
        np.median(bid[below] * scale[below]) if below.any() else np.nan,
        np.median(fitted[below] * scale[below]) if below.any() else np.nan,
        bid.sum() / fitted.sum(),
        mid.sum() / fitted.sum(),
        ask.sum() / fitted.sum(),
        float(np.median((ask - bid) / mid)),
    ]
    return dict(zip(keys, values))


def write_check_latex(check, path):
    """LaTeX tabular of the extrapolation check."""
    header = [
        r" & Days with & \multicolumn{3}{c}{Ratio to the reference measure} & &",
        r"Our fit vs.\ first quote & \\",
        r"Option & quotes & Observed & Our fit & Paper's fit & Gap &",
        r"in / below bid / above ask & Tolerance \\",
    ]
    lines = [
        r"\begin{tabular}{lccccccl}",
        r"\toprule",
        " ".join(header[:2]),
        r"\cmidrule(lr){3-5}",
        " ".join(header[2:]),
        r"\midrule",
    ]
    for _, r in check.iterrows():
        kind = "Put" if r["side"] == "left" else "Call"
        if r["n_days"] == 0:
            observed, gap, quotes = "--", "--", "--"
        else:
            observed = f"{r['observed_ratio']:.3f} ({r['observed_std_error']:.3f})"
            gap = f"{100 * r['relative_gap']:+.0f}\\%"
            quotes = " / ".join(
                f"{100 * r[k]:.0f}\\%"
                for k in (
                    "fit_inside_share",
                    "fit_below_bid_share",
                    "fit_above_ask_share",
                )
            )
        lines.append(
            f"{kind}, $K/F = {r['moneyness']:.2f}$ "
            f"& {r['n_days']:,} ({100 * r['share_of_days']:.0f}\\%) "
            f"& {observed} "
            f"& {r['model_ratio']:.3f} ({r['model_std_error']:.3f}) "
            f"& {r['paper_model_ratio']:.3f} & {gap} & {quotes} & {r['result']} \\\\"
        )
    lines += [r"\bottomrule", r"\end{tabular}", ""]
    Path(path).write_text("\n".join(lines))


def plot_extrapolation_check(check, fits):
    """Fitted tail shapes beyond the fitted range, with the ratios observed in deeper options."""
    paper = paper_q_tail_fits()
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.4))
    for ax, side in zip(axes, ("left", "right")):
        reference = REFERENCE_MONEYNESS[side]
        tr = TRUNCATION[side]
        if side == "left":
            grid = np.linspace(0.78, 1 / tr, 150)
            fit_range = (reference, 1 / tr)
            title, xlabel = r"Puts: $E[LT^Q(k)]$ / $E[LT^Q(0.9)]$", "Put moneyness K/F"
        else:
            grid = np.linspace(1 + tr, 1.22, 150)
            fit_range = (1 + tr, reference)
            title, xlabel = (
                r"Calls: $E[RT^Q(k)]$ / $E[RT^Q(1.1)]$",
                "Call moneyness K/F",
            )
        ours = np.array([fitted_ratio(fits[side], m, reference) for m in grid])
        ax.axvspan(
            *fit_range, color="0.85", alpha=0.6, lw=0, label="Range used in the fit"
        )
        ax.fill_between(
            grid,
            ours[:, 0] - 2 * ours[:, 1],
            ours[:, 0] + 2 * ours[:, 1],
            color=OURS,
            alpha=0.15,
            lw=0,
        )
        ax.plot(grid, ours[:, 0], color=OURS, lw=1.8, label="Our fitted tail (±2 s.e.)")
        paper_curve = [fitted_ratio(paper[side], m, reference)[0] for m in grid]
        ax.plot(
            grid, paper_curve, "--", color=PAPER, lw=1.8, label="Paper's fitted tail"
        )
        points = check[(check["side"] == side) & (check["n_days"] > 0)]
        for _, r in points.iterrows():
            judged = r["n_days"] >= MIN_DAYS_REACHED
            ratio, se = r["observed_ratio"], r["observed_std_error"]
            ax.errorbar(
                r["moneyness"],
                ratio,
                yerr=[[min(2 * se, 0.95 * ratio)], [2 * se]],  # stay above 0 (log axis)
                fmt="o",
                color="black",
                mfc="black" if judged else "white",
                ms=7,
                capsize=3,
                label="Observed in deeper options (±2 s.e.)"
                if judged
                else f"Observed, fewer than {MIN_DAYS_REACHED} days (not judged)",
            )
            # Label below the rising put curve, above the falling call curve.
            ax.annotate(
                f"{r['n_days']:,} days",
                (r["moneyness"], r["observed_ratio"]),
                textcoords="offset points",
                xytext=(8, -14) if side == "left" else (8, 6),
                fontsize=8,
                color="0.3",
            )
        ax.set_yscale("log")
        ax.yaxis.set_major_locator(mticker.LogLocator(base=10, subs=(1, 2, 5)))
        ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda y, _: f"{y:g}"))
        ax.yaxis.set_minor_formatter(mticker.NullFormatter())
        ax.set_title(title, fontsize=11)
        ax.set_xlabel(xlabel)
        ax.set_ylabel("Ratio (log scale)")
        ax.grid(alpha=0.3, which="both")
    handles, labels = [], []
    for ax in axes:
        for h, label in zip(*ax.get_legend_handles_labels()):
            if label not in labels:
                handles.append(h)
                labels.append(label)
    fig.legend(handles, labels, loc="lower center", ncol=3, frameon=False)
    fig.tight_layout(rect=(0, 0.13, 1, 1))
    return fig


if __name__ == "__main__":
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    deep = deep_tail_measures(load_clean_options())
    deep.to_parquet(DEEP_PATH)

    fits = q_tail_fits(load_q_tail_measures())
    check = extrapolation_check(deep, fits)
    check.to_csv(OUTPUT_DIR / "tail_extrapolation_check.csv", index=False)
    write_check_latex(check, OUTPUT_DIR / "tail_extrapolation_check.tex")

    fig = plot_extrapolation_check(check, fits)
    fig.savefig(OUTPUT_DIR / "tail_extrapolation_check.png", dpi=200)
    fig.savefig(OUTPUT_DIR / "tail_extrapolation_check.pdf")
    plt.close(fig)

    print(f"{deep['date'].nunique():,} days in Table 7's window")
    print(check.to_string(index=False, float_format="{:.4f}".format))
