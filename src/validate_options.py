"""Build the data-validation exhibits for the option-implied measures.

Produces, in ``_output/``:
 - ``validation_vix.png/.pdf``: our sqrt(QV^Q_t) against the CBOE VIX (FRED),
   with a scatter of one against the other.
 - ``validation_vix_summary.csv/.tex``: correlation, median ratio, and mean
   levels by subperiod.
 - ``option_coverage.png/.pdf``: number of OTM puts and calls per day and
   days-to-expiry through time (the coverage figure for the data-cleaning
   deliverable).

The pass/fail checks with pre-set tolerances live in ``test_validation_options.py``;
this module only makes the exhibits that show the results.
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from clean_optionmetrics import load_clean_options
from pull_fred import load_vix
from risk_neutral_measures import load_risk_neutral_measures
from settings import config

OUTPUT_DIR = Path(config("OUTPUT_DIR"))


def merge_with_vix(measures, vix):
    """Daily frame with our implied vol (percent) next to the VIX."""
    df = measures.merge(vix, on="date", how="inner").dropna(subset=["VIX", "QV"])
    df["implied_vol"] = 100 * np.sqrt(df["QV"])
    return df


def vix_summary(df):
    """Correlation, median ratio, and means of our implied vol vs. VIX, by period."""
    periods = {
        "Full sample": df,
        "1996 - Jun 2007 (estimation)": df[df["date"] <= "2007-06-30"],
        "Jul 2007 - Dec 2008": df[
            (df["date"] > "2007-06-30") & (df["date"] <= "2008-12-31")
        ],
    }
    if df["date"].max() > pd.Timestamp("2008-12-31"):
        periods["2009 onward (update)"] = df[df["date"] > "2008-12-31"]
    rows = []
    for name, sub in periods.items():
        if sub.empty:
            continue
        rows.append(
            {
                "Period": name,
                "Days": len(sub),
                "Correlation": sub["implied_vol"].corr(sub["VIX"]),
                "Median ratio": (sub["implied_vol"] / sub["VIX"]).median(),
                "Mean sqrt(QV)": sub["implied_vol"].mean(),
                "Mean VIX": sub["VIX"].mean(),
            }
        )
    return pd.DataFrame(rows)


def plot_vix_validation(df):
    """Time series and scatter of our implied vol against the VIX."""
    fig, (ax1, ax2) = plt.subplots(
        1, 2, figsize=(11, 4), gridspec_kw={"width_ratios": [2.2, 1]}
    )
    ax1.plot(df["date"], df["VIX"], color="tab:gray", linewidth=0.6, label="CBOE VIX")
    ax1.plot(
        df["date"], df["implied_vol"], color="tab:blue", linewidth=0.6,
        alpha=0.8, label=r"Our $\sqrt{QV^Q}$",
    )  # fmt: skip
    ax1.set_ylabel("Annualized volatility (%)")
    ax1.legend(frameon=False)
    ax1.grid(alpha=0.3)
    ax2.scatter(df["VIX"], df["implied_vol"], s=2, alpha=0.3, color="tab:blue")
    lim = [0, max(df["VIX"].max(), df["implied_vol"].max()) * 1.05]
    ax2.plot(lim, lim, color="black", linewidth=0.8, linestyle="--", label="45° line")
    ax2.set_xlim(lim)
    ax2.set_ylim(lim)
    ax2.set_xlabel("CBOE VIX")
    ax2.set_ylabel(r"Our $\sqrt{QV^Q}$")
    ax2.legend(frameon=False, loc="upper left")
    ax2.grid(alpha=0.3)
    fig.tight_layout()
    return fig


def plot_coverage(clean, measures):
    """Daily counts of usable OTM puts and calls, and business days to expiry."""
    counts = clean.groupby(["date", "cp_flag"]).size().unstack(fill_value=0)
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(8, 5), sharex=True)
    ax1.plot(counts.index, counts["P"], linewidth=0.6, label="OTM puts")
    ax1.plot(counts.index, counts["C"], linewidth=0.6, label="OTM calls")
    ax1.set_ylabel("Options per day")
    ax1.legend(frameon=False)
    ax1.grid(alpha=0.3)
    ax2.plot(
        measures["date"],
        measures["bus_days_to_settlement"],
        linewidth=0.6,
        color="tab:green",
    )
    ax2.set_ylabel("Trading days\nto settlement")
    ax2.grid(alpha=0.3)
    fig.tight_layout()
    return fig


def save(fig, stem):
    fig.savefig(stem.with_suffix(".png"), dpi=200)
    fig.savefig(stem.with_suffix(".pdf"))
    plt.close(fig)


if __name__ == "__main__":
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    measures = load_risk_neutral_measures()
    df = merge_with_vix(measures, load_vix())

    summary = vix_summary(df)
    summary.to_csv(OUTPUT_DIR / "validation_vix_summary.csv", index=False)
    summary.to_latex(
        OUTPUT_DIR / "validation_vix_summary.tex", index=False,
        float_format="{:.3f}".format, column_format="lrrrrr",
    )  # fmt: skip
    print(summary.to_string(index=False))

    save(plot_vix_validation(df), OUTPUT_DIR / "validation_vix")
    save(plot_coverage(load_clean_options(), measures), OUTPUT_DIR / "option_coverage")
