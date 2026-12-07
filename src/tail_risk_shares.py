"""
How much of the equity and variance risk premia is due to tail risk: jumps beyond
+-10% (the paper's Sections 5.1 and 5.2, and its Table 2).

Equity premium. The paper compares its median ERP(k), 5.2% a year over January 1996 -
June 2007, with a typical equity premium of 8% (Cochrane 2005) and finds "roughly
two-thirds". We divide Figure 2's median (plot_figure2.figure2_summary) by the same 8%.

Variance premium. Table 2 splits the average variance risk premium,

    E(VRP) = E(QV^Q) - E(QV^P),

into the parts due to rises beyond +10% and falls beyond -10%,

    share = (Q tail x^2 moment - P tail x^2 moment) / E(VRP),

and finds 14.8% for rises and 88.4% for falls ("close to 3/4" for falls minus rises).
We compute the same split on our data:

- E(QV^Q): Figure 1's implied variance (risk_neutral_measures.parquet, column QV).
- The tail moments: the Q and P parts of Figure 2's VRP(k) by tail
  (jump_risk_premia.parquet, columns vrp_q_* and vrp_p_*).
- E(QV^P), the one new piece: expected total variance until each option's
  settlement, from the paper's VAR(22) of Appendix C (var_forecasts.py). Figure 2
  needs only the forecasts of continuous variation (for the P jump intensity), so
  var_forecasts.py sums only those; total variance is the sum of all four VAR
  variables (continuous variation, up and down jump variation, and the squared
  overnight return). Annualized like QV^Q: trading days to settlement / 252.

The window is September 2003 (our first 5-minute data) to June 2007 (the end of the
paper's Table 2 and of its VAR). As in the paper, the VAR is fitted on the same
window as the averages. The pipeline's VAR for Figure 2 is fitted through December
2008; the crisis raises the level it reverts to, so on 2003-2007 it forecasts far more
variance than happened, which would shrink the premium (see the README). As a check
that needs no model, QV^P is also computed from what happened: the realized total
variance until settlement.

Outputs, in ``_output/``: tail_risk_shares.csv (the split, ours and the paper's),
tail_risk_shares.tex (the same as a LaTeX table) and tail_risk_share_macros.tex
(LaTeX macros for the report).
"""

from pathlib import Path

import numpy as np
import pandas as pd

from settings import config
from var_forecasts import N_LAGS, companion, var_data

OUTPUT_DIR = Path(config("OUTPUT_DIR"))
DATA_DIR = Path(config("DATA_DIR"))
TRADING_DAYS = 252
CV_UNITS = 1e4  # daily percent squared -> decimal (var_forecasts.var_data's units)

# The window of the variance split: our first 5-minute day to the end of the paper's
# Table 2 (and of Table 7, ESTIMATION_END_DATE)
WINDOW = (
    pd.Timestamp(config("P_ESTIMATION_START_DATE")),
    pd.Timestamp(config("ESTIMATION_END_DATE")),
)

# The paper's numbers. Equity premium: Section 5.1 (working paper p. 22), median
# ERP(k) against "the prototypical estimate of 8%" (Cochrane 2005). Variance premium:
# Table 2, annualized averages (Q: Jan 1996 - Jun 2007; P: Jan 1990 - Jun 2007).
EQUITY_PREMIUM = 0.08
PAPER_MEDIAN_ERP = 0.052  # plot_figure2.PAPER_MEDIAN_ERP, in decimal
PAPER_TABLE2 = pd.Series(
    {
        "qv_q": 0.0472,
        "qv_p": 0.0269,
        "q_right": 0.0032,
        "q_left": 0.0180,
        "p_right": 0.000196,
        "p_left": 0.000062,
    }
)


## Expected total variance under P


def expected_total_variance_sums(x, coef, horizons):
    """
    Sum over the next h days of the VAR forecasts of total daily variance.

    The same recursion as var_forecasts.expected_cv_sums, but each day's forecast
    is the sum of all four VAR variables instead of the first (CV) only.

    Inputs:
        x (np.ndarray): T x 4 VAR data (var_forecasts.var_data), daily percent squared
        coef (dict): VAR coefficients (var_forecasts.fit_har_var)
        horizons (np.ndarray): trading days to settlement for each day, NaN if none

    Returns (np.ndarray): length T; NaN without 22 lags or without a horizon.
    """
    x = np.asarray(x, dtype=float)
    c, f = companion(coef)
    n = x.shape[1]
    out = np.full(len(x), np.nan)
    for t in range(N_LAGS - 1, len(x)):
        h = int(horizons[t]) if np.isfinite(horizons[t]) else 0
        if h < 1:
            continue
        z = x[t - N_LAGS + 1 : t + 1][::-1].ravel()  # X_t, X_{t-1}, ..., X_{t-21}
        total = 0.0
        for _ in range(h):
            z = c + f @ z
            total += z[:n].sum()
        out[t] = total
    return out


def realized_total_variance_sums(x, horizons):
    """
    What happened: the sum of total daily variance over the next h days.

    Inputs and units as in expected_total_variance_sums. NaN where the next h days
    run past the data.
    """
    daily_total = np.asarray(x, dtype=float).sum(axis=1)
    cumulative = np.concatenate([[0.0], np.cumsum(daily_total)])
    out = np.full(len(daily_total), np.nan)
    for t in range(len(daily_total)):
        h = int(horizons[t]) if np.isfinite(horizons[t]) else 0
        if h >= 1 and t + h < len(daily_total):
            out[t] = cumulative[t + 1 + h] - cumulative[t + 1]
    return out


def qv_p(daily, options, coef):
    """
    QV^P for each option day, annualized like QV^Q: from the VAR and from what happened.

    Inputs:
        daily (pd.DataFrame): the P panel's daily table (realized_measures.load_p_panel)
        options (pd.DataFrame): risk_neutral_measures.parquet (date, bus_days_to_settlement)
        coef (dict): VAR coefficients

    Returns (pd.DataFrame): indexed by date, columns qv_p and qv_p_realized.
    """
    x = var_data(daily)
    days = options.set_index("date")["bus_days_to_settlement"].reindex(x.index)
    h = days.to_numpy(dtype=float)
    per_year = TRADING_DAYS / (h * CV_UNITS)  # sum over h days -> annualized decimal
    return pd.DataFrame(
        {
            "qv_p": expected_total_variance_sums(x.to_numpy(), coef, h) * per_year,
            "qv_p_realized": realized_total_variance_sums(x.to_numpy(), h) * per_year,
        },
        index=x.index,
    )


## The split


def variance_split(means: pd.Series) -> pd.Series:
    """
    Table 2's split of the variance risk premium, from the averages.

    Inputs:
        means (pd.Series): qv_q, qv_p, q_right, q_left, p_right, p_left (averages,
            annualized)

    Returns (pd.Series): the inputs, then vrp (E(QV^Q) - E(QV^P)), right and left
    (Q minus P tail moment), and right_share, left_share, tails_share and
    fear_share (left minus right), as fractions of vrp. On the paper's Table 2
    this gives its 14.8% and 88.4% (test_tail_risk_shares.py).
    """
    s = means.copy()
    s["vrp"] = s["qv_q"] - s["qv_p"]
    s["right"] = s["q_right"] - s["p_right"]
    s["left"] = s["q_left"] - s["p_left"]
    s["right_share"] = s["right"] / s["vrp"]
    s["left_share"] = s["left"] / s["vrp"]
    s["tails_share"] = (s["right"] + s["left"]) / s["vrp"]
    s["fear_share"] = (s["left"] - s["right"]) / s["vrp"]
    return s


def window_means(options, premia, qv_p_frame, window=WINDOW):
    """
    The averages Table 2 needs, over the option days in ``window`` with a P side.

    Returns (pd.Series): qv_q, qv_p, qv_p_realized, q_right, q_left, p_right,
    p_left, plus days, first_date and last_date.
    """
    d = (
        options.set_index("date")[["QV"]]
        .rename(columns={"QV": "qv_q"})
        .join(
            premia.set_index("date")[
                ["vrp_q_right", "vrp_q_left", "vrp_p_right", "vrp_p_left"]
            ].rename(columns=lambda c: c.removeprefix("vrp_"))
        )
        .join(qv_p_frame)
    )
    d = d.loc[window[0] : window[1]].dropna(subset=["qv_p", "p_right", "p_left"])
    means = d.drop(columns="qv_p_realized").mean()
    means["qv_p_realized"] = d["qv_p_realized"].mean()  # all days but the last few
    means["days"] = len(d)
    means["first_date"], means["last_date"] = d.index.min(), d.index.max()
    return means


## Report outputs


def month_year(day) -> str:
    """E.g. 'October 2003' (portable: no platform-specific strftime flags)."""
    return f"{day:%B} {day.year}"


def share_macros(
    erp_median, ours: pd.Series, paper: pd.Series, qv_p_figure2_var: float
) -> dict[str, str]:
    """
    LaTeX macros for the report: the two shares, ours and the paper's.

    Inputs:
        erp_median (float): our median ERP(k), Jan 1996 - Jun 2007 (decimal)
        ours, paper (pd.Series): variance_split output (ours also has
            qv_p_realized, first_date, last_date)
        qv_p_figure2_var (float): E(QV^P) on the same days from Figure 2's VAR
            (fitted through Dec 2008), to show why it is not used here
    """

    def pct(x, digits=0):
        return f"{100 * x:.{digits}f}"

    return {
        "TailShareEquityPremium": pct(EQUITY_PREMIUM),
        "TailShareERPMedianPaper": pct(PAPER_MEDIAN_ERP, 1),
        "TailShareERP": pct(erp_median / EQUITY_PREMIUM),
        "TailShareERPPaper": pct(PAPER_MEDIAN_ERP / EQUITY_PREMIUM),
        "TailShareStart": month_year(ours["first_date"]),
        "TailShareEnd": month_year(ours["last_date"]),
        "TailShareVRP": f"{ours['vrp']:.4f}",
        "TailShareVRPPaper": f"{paper['vrp']:.3f}",
        "TailShareVRPLeft": pct(ours["left_share"]),
        "TailShareVRPRight": pct(ours["right_share"]),
        "TailShareVRPTails": pct(ours["tails_share"]),
        "TailShareVRPFear": pct(ours["fear_share"]),
        "TailShareVRPLeftPaper": pct(paper["left_share"], 1),
        "TailShareVRPRightPaper": pct(paper["right_share"], 1),
        "TailShareVRPTailsPaper": pct(paper["tails_share"]),
        "TailShareVRPFearPaper": pct(paper["fear_share"]),
        "TailShareQVP": f"{ours['qv_p']:.4f}",
        "TailShareQVPRealized": f"{ours['qv_p_realized']:.4f}",
        "TailShareQVPFigureTwoVAR": f"{qv_p_figure2_var:.4f}",
    }


def split_table(ours: pd.Series, paper: pd.Series) -> pd.DataFrame:
    """The split as a table: one row per quantity, columns Paper and Ours."""
    rows = {
        "Expected variance, risk-neutral, E(QV^Q)": "qv_q",
        "Expected variance, statistical, E(QV^P)": "qv_p",
        "Variance risk premium, E(QV^Q) - E(QV^P)": "vrp",
        "Due to rises beyond +10%": "right",
        "Due to falls beyond -10%": "left",
        "Share due to rises (%)": "right_share",
        "Share due to falls (%)": "left_share",
    }
    table = pd.DataFrame(
        {"Paper": paper[list(rows.values())], "Ours": ours[list(rows.values())]}
    )
    table.index = list(rows)
    shares = table.index.str.startswith("Share")
    table.loc[shares] = 100 * table.loc[shares].astype(float)
    return table


def split_latex(ours: pd.Series, paper: pd.Series) -> str:
    """The split as a LaTeX tabular: values, with the tail parts' shares in parentheses."""
    label = {
        "qv_q": r"Expected variance, risk-neutral, $E(QV^{\mathbb{Q}})$",
        "qv_p": r"Expected variance, statistical, $E(QV^{\mathbb{P}})$",
        "vrp": r"Variance risk premium (the difference)",
        "right": r"\quad due to rises beyond $+10\%$",
        "left": r"\quad due to falls beyond $-10\%$",
    }

    def cell(s, key):
        if key in ("right", "left"):
            return f"{s[key]:.4f} ({100 * s[f'{key}_share']:.1f}\\%)"
        return f"{s[key]:.4f}"

    lines = [
        r"\begin{tabular}{lcc}",
        r"\toprule",
        r" & Paper & Ours \\",
        (
            r" & Jan 1996 -- Jun 2007 & "
            f"{ours['first_date']:%b} {ours['first_date'].year} -- "
            f"{ours['last_date']:%b} {ours['last_date'].year} \\\\"
        ),
        r"\midrule",
    ]
    for key, text in label.items():
        if key == "right":
            lines.append(r"\addlinespace")
        lines.append(f"{text} & {cell(paper, key)} & {cell(ours, key)} \\\\")
    lines += [r"\bottomrule", r"\end{tabular}"]
    return "\n".join(lines) + "\n"


def macro_file(macros: dict[str, str]) -> str:
    """The .tex macro file (names must be letters only, as LaTeX requires)."""
    for name in macros:
        if not name.isalpha():
            raise ValueError(f"LaTeX macro names must be letters only: {name!r}")
    lines = ["% Generated by src/tail_risk_shares.py; do not edit by hand."]
    lines += [f"\\newcommand{{\\{k}}}{{{v}}}" for k, v in macros.items()]
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    from jump_risk_premia import load_jump_risk_premia
    from plot_figure2 import figure2_summary
    from realized_measures import load_p_panel
    from var_forecasts import estimate_var

    options = pd.read_parquet(DATA_DIR / "risk_neutral_measures.parquet")
    premia = load_jump_risk_premia()
    daily = load_p_panel().daily

    # Equity premium: Figure 2's median ERP(k), Jan 1996 - Jun 2007 (percent)
    erp_median = figure2_summary(premia)["erp_median_paper_sample"] / 100

    # Variance premium: the VAR on the window itself, as the paper
    fit = estimate_var(daily, start=WINDOW[0], end=WINDOW[1])
    means = window_means(options, premia, qv_p(daily, options, fit["coef"]))
    ours = variance_split(means)
    paper = variance_split(PAPER_TABLE2)
    # For comparison: Figure 2's VAR (Sep 2003 - Dec 2008) on the same days
    figure2_fit = estimate_var(daily)
    figure2_qv_p = window_means(
        options, premia, qv_p(daily, options, figure2_fit["coef"])
    )

    split_table(ours, paper).to_csv(OUTPUT_DIR / "tail_risk_shares.csv")
    (OUTPUT_DIR / "tail_risk_shares.tex").write_text(split_latex(ours, paper))
    macros = share_macros(erp_median, ours, paper, figure2_qv_p["qv_p"])
    (OUTPUT_DIR / "tail_risk_share_macros.tex").write_text(macro_file(macros))
    print(
        f"ERP(k) median {100 * erp_median:.1f}% = {macros['TailShareERP']}% of an 8% "
        f"equity premium (paper {macros['TailShareERPPaper']}%)"
    )
    print(
        f"VRP {ours['first_date']:%Y-%m-%d} to {ours['last_date']:%Y-%m-%d} "
        f"({int(ours['days'])} days): {ours['vrp']:.4f}; falls "
        f"{macros['TailShareVRPLeft']}%, rises {macros['TailShareVRPRight']}%, fear "
        f"{macros['TailShareVRPFear']}% (paper {macros['TailShareVRPLeftPaper']}%, "
        f"{macros['TailShareVRPRightPaper']}%, {macros['TailShareVRPFearPaper']}%); "
        f"E(QV^P) {ours['qv_p']:.4f}, realized {ours['qv_p_realized']:.4f}, "
        f"from Figure 2's VAR {figure2_qv_p['qv_p']:.4f}"
    )
