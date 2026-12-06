"""Equity and variance risk premia due to "large" jumps, ERP_t(k) and VRP_t(k) (Figure 2).

Bollerslev and Todorov (2011, working paper, equations 1.12-1.13) define, for jumps
beyond k (log moves above ln 1.1 or below ln 0.9, the moneyness of the tail options;
Table 2),

    ERP_t(k) = E^P_t[(1/(T-t)) int int_{|x|>k} (e^x - 1) nu^P_s(dx) ds]
             - E^Q_t[(1/(T-t)) int int_{|x|>k} (e^x - 1) nu^Q_s(dx) ds],

and VRP_t(k) likewise with x^2 in place of (e^x - 1). Each is the sum of a left-tail
part (negative jumps; ERP-(k) > 0) and a right-tail part (positive jumps; ERP+(k) < 0).

Q part (Section 2, Proposition 1 and Appendix A.2). Under (2.6) the time variation
of the Q jump measure is the same for all jump sizes in a tail, so the day-t Q
expectation of any tail integral is that day's option-implied tail measure times a
ratio of integrals over the fitted GPD tail (Table 7's xi and sigma):

    Q right_t = RT^Q_t(1.1) * int_{x > ln 1.1} f(x) nu^Q(x) dx / int (e^x - 1.1)^+ nu^Q(x) dx
    Q left_t  = LT^Q_t(0.9) * int_{x < ln 0.9} f(x) nu^Q(x) dx / int (0.9 - e^x)^+ nu^Q(x) dx

P part (equations 3.6-3.8). The P intensity is (alpha_0 + alpha_1 sigma^2) per tail,
so the expectation over [t, T] is

    P side_t = 252 (a + b * E^P_t[avg daily CV over the T - t trading days] / (1 - pi)) * int_{beyond k} f(x) nu^P(x) dx / nu_bar(tr),

with a, b, pi and the GPD shape from estimate_p_tails.py (the paper's Table 6
model) and the expected CV from the VAR(22) (var_forecasts.py). CV covers the
trading hours, a share 1 - pi of the day's variance, so it is scaled by 1 / (1 - pi)
for the full-day intensity (see p_intensity). The intensity is floored at zero (our choice): the
model requires alpha_0, alpha_1 >= 0, but on our sample the unrestricted estimate
of a is negative (see estimate_p_tails.py and the README), which would otherwise
imply a negative jump rate on calm days. Both parts are annualized over trading days, matching the
business-time convention of the option measures.

Figure 2 plots 22-day moving averages of the daily estimates (footnote 32).

Output ``_data/jump_risk_premia.parquet``: one row per option day with the P and Q
parts of each tail for both premia, the totals (NaN where there is no TAQ data,
i.e. before October 2003), the 22-day moving averages, and an *options-only*
version (P part set to zero) on every option day since 1996. Because the P part is
tiny next to the Q part (Table 2), the options-only series lets us compare with the
paper over its own 1996 - 2007 window, which TAQ does not cover.
"""

from pathlib import Path

import numpy as np
import pandas as pd

from estimate_p_tails import TRUNCATION_MOVE, truncation_level
from samples import REPLICATION, UPDATE, Sample, join_samples, sample_from_argv
from settings import config
from tail_integrals import call_tail_integral, put_tail_integral, tail_integral

DATA_DIR = Path(config("DATA_DIR"))
OUTPUT_DIR = Path(config("OUTPUT_DIR"))
PREMIA_PATH = DATA_DIR / "jump_risk_premia.parquet"

LEFT_MONEYNESS, RIGHT_MONEYNESS = 0.9, 1.1
K = {"left": np.log(LEFT_MONEYNESS), "right": np.log(RIGHT_MONEYNESS)}
TRADING_DAYS = 252
MA_DAYS = 22
PAYOFFS = {"erp": np.expm1, "vrp": np.square}  # f(x) = e^x - 1 and x^2


def q_ratio(premium, side, xi, sigma):
    """int_{beyond k} f(x) nu^Q / (the option tail integral at K/F = 0.9 or 1.1), GPD tail of Table 7.

    Multiplying RT^Q_t(1.1) (right) or LT^Q_t(0.9) (left) by this gives the day-t Q part.
    """
    numerator = tail_integral(PAYOFFS[premium], side, K[side], xi, sigma)
    if side == "right":
        return numerator / float(call_tail_integral(RIGHT_MONEYNESS, xi, sigma))
    return numerator / float(put_tail_integral(LEFT_MONEYNESS, xi, sigma))


def p_integral(premium, side, xi, sigma, move=TRUNCATION_MOVE):
    """int_{beyond k} f(x) nu^P(x) dx per unit nu_bar(tr), with the P truncation of Table 6."""
    return tail_integral(
        PAYOFFS[premium], side, K[side], xi, sigma, tr=truncation_level(side, move)
    )


def p_intensity(
    p_params: dict, side: str, expected_cv_avg: float | np.ndarray | pd.Series
) -> float | np.ndarray | pd.Series:
    """
    Daily P exceedance intensity over a full day, a + b * E[avg CV] / (1 - pi).

    Eq. (27)-(28) put the intensity alpha_0 + alpha_1 sigma^2 per full day (close to
    close), while CV covers only the active part of the day, a share 1 - pi of the
    day's variance (the count moment is (1 - pi) a + b CV). At the sample's mean CV
    this is the observed daily count of moves divided by 1 - pi. Appendix C instead
    uses the summed CV forecasts as expected integrated volatility, i.e.
    a + b * E[avg CV]: our deviation (README row 17). Floored at zero
    (alpha_0, alpha_1 >= 0): with a < 0 the line can turn negative on calm days.

    Inputs:
        p_params (dict): (side, name) -> estimate, with a, b per side and ("both", "pi")
        side (str): "left" or "right"
        expected_cv_avg (float | np.ndarray | pd.Series): expected average daily CV (percent^2)

    Returns (float | np.ndarray | pd.Series): moves beyond tr per trading day.
    """
    pi = p_params[("both", "pi")]
    return np.maximum(
        p_params[(side, "a")] + p_params[(side, "b")] * expected_cv_avg / (1 - pi), 0.0
    )


def jump_risk_premia(options, expected_cv, p_params, q_params):
    """Daily P and Q parts and the premia. ``p_params``/``q_params`` map (side, name) -> value.

    ``options`` has date, RT, LT; ``expected_cv`` has date, expected_cv_avg (percent^2).
    p_params: sigma, xi (decimal), a, b; q_params: xi, sigma (Table 7).
    """
    df = options[["date", "RT", "LT"]].merge(
        expected_cv[["date", "expected_cv_avg"]], on="date", how="left"
    )
    tail_measure = {"right": df["RT"], "left": df["LT"]}
    for premium in PAYOFFS:
        for side in ("left", "right"):
            q = q_ratio(
                premium, side, q_params[(side, "xi")], q_params[(side, "sigma")]
            )
            df[f"{premium}_q_{side}"] = tail_measure[side] * q
            rate = TRADING_DAYS * p_intensity(p_params, side, df["expected_cv_avg"])
            integral = p_integral(
                premium, side, p_params[(side, "xi")], p_params[(side, "sigma")]
            )
            df[f"{premium}_p_{side}"] = rate * integral
            df[f"{premium}_{side}"] = (
                df[f"{premium}_p_{side}"] - df[f"{premium}_q_{side}"]
            )
        df[premium] = df[f"{premium}_left"] + df[f"{premium}_right"]
        df[f"{premium}_options_only"] = -(
            df[f"{premium}_q_left"] + df[f"{premium}_q_right"]
        )
        df[f"{premium}_ma22"] = df[premium].rolling(MA_DAYS, min_periods=MA_DAYS).mean()
        df[f"{premium}_options_only_ma22"] = (
            df[f"{premium}_options_only"].rolling(MA_DAYS, min_periods=MA_DAYS).mean()
        )
    return df


def summary_table(premia, start, end):
    """Means and medians of the daily premia and their parts over [start, end]."""
    p = premia[
        (premia["date"] >= pd.Timestamp(start)) & (premia["date"] <= pd.Timestamp(end))
    ]
    p = p.dropna(subset=["erp", "vrp"])
    rows = {}
    for premium in PAYOFFS:
        rows[f"Mean {premium.upper()}(k)"] = p[premium].mean()
        rows[f"Median {premium.upper()}(k)"] = p[premium].median()
        for side in ("left", "right"):
            rows[f"Mean {premium.upper()} {side}: P part"] = p[
                f"{premium}_p_{side}"
            ].mean()
            rows[f"Mean {premium.upper()} {side}: Q part"] = p[
                f"{premium}_q_{side}"
            ].mean()
    rows["Days"] = len(p)
    return pd.Series(rows)


def load_jump_risk_premia(data_dir=DATA_DIR):
    return pd.read_parquet(Path(data_dir) / "jump_risk_premia.parquet")


def load_q_tail_parameters(
    output_dir: Path = OUTPUT_DIR, sample: Sample = REPLICATION
) -> dict[tuple[str, str], float]:
    """
    A sample's Table 7 estimates, by side and parameter.

    Inputs:
        output_dir (Path): the output folder
        sample (Sample): REPLICATION or UPDATE

    Returns (dict[tuple[str, str], float]): {(side, parameter): estimate}.
    """
    t = pd.read_csv(sample.path(output_dir, "table7_q_tail_parameters", "csv"))
    return dict(zip(zip(t["side"], t["parameter"]), t["estimate"]))


def full_span_baseline(
    data_dir: Path = DATA_DIR, output_dir: Path = OUTPUT_DIR
) -> pd.DataFrame:
    """
    The premia, Jan 1996 - UPDATE_END_DATE, with the replication's parameters held fixed.

    Inputs:
        data_dir (Path): the data folder
        output_dir (Path): the output folder (Table 7's estimates)

    Returns (pd.DataFrame): jump_risk_premia output over both samples, 22-day averages across the seam.
    """
    from estimate_p_tails import load_p_tail_parameters
    from risk_neutral_measures import load_full_risk_neutral_measures
    from var_forecasts import load_expected_cv

    expected_cv = join_samples(
        load_expected_cv(data_dir), load_expected_cv(data_dir, "expected_cv_update")
    )
    return jump_risk_premia(
        load_full_risk_neutral_measures(data_dir),
        expected_cv,
        load_p_tail_parameters(data_dir),
        load_q_tail_parameters(output_dir),
    )


def update_premia(
    data_dir: Path = DATA_DIR, output_dir: Path = OUTPUT_DIR
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """
    Figure 2's update: the out-of-sample baseline and the re-estimated robustness line.

    Inputs:
        data_dir (Path): the data folder
        output_dir (Path): the output folder (Table 7's estimates)

    Returns (tuple[pd.DataFrame, pd.DataFrame]): the fixed baseline from the update's start; the re-estimated premia from 1996.
    """
    from estimate_p_tails import load_p_tail_parameters
    from risk_neutral_measures import load_full_risk_neutral_measures
    from var_forecasts import load_expected_cv

    full = full_span_baseline(data_dir, output_dir)
    baseline = full[full["date"] >= UPDATE.data_start].reset_index(drop=True)
    reestimated = jump_risk_premia(
        load_full_risk_neutral_measures(data_dir),
        load_expected_cv(data_dir, "expected_cv_update_reestimated"),
        load_p_tail_parameters(data_dir, UPDATE),
        load_q_tail_parameters(output_dir, UPDATE),
    )
    return baseline, reestimated


if __name__ == "__main__" and sample_from_argv() == UPDATE:
    baseline, reestimated = update_premia()
    baseline.to_parquet(UPDATE.path(DATA_DIR, "jump_risk_premia", "parquet"))
    reestimated.to_parquet(DATA_DIR / "jump_risk_premia_update_reestimated.parquet")
    print(
        f"Update premia: baseline {baseline['date'].min():%Y-%m-%d} to "
        f"{baseline['date'].max():%Y-%m-%d} ({len(baseline):,} days); re-estimated "
        f"{reestimated['date'].min():%Y-%m-%d} to {reestimated['date'].max():%Y-%m-%d}"
    )
elif __name__ == "__main__":
    from estimate_p_tails import load_p_tail_parameters
    from risk_neutral_measures import load_risk_neutral_measures
    from var_forecasts import load_expected_cv

    premia = jump_risk_premia(
        load_risk_neutral_measures(),
        load_expected_cv(),
        load_p_tail_parameters(),
        load_q_tail_parameters(),
    )
    premia.to_parquet(PREMIA_PATH)
    full = premia.dropna(subset=["erp"])
    print(
        f"ERP(k), VRP(k) on {len(full):,} days ({full['date'].min():%Y-%m-%d} to "
        f"{full['date'].max():%Y-%m-%d}); median ERP(k) = {full['erp'].median():.2%}, "
        f"mean VRP(k) = {full['vrp'].mean():.4f}"
    )
