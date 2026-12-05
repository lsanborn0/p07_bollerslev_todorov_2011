"""
The P tail fit in the form Table 1 reads it (jump_intensities.py, table1 branch).

Per tail: the GPD shape xi and scale sigma (psi scale, decimal), the truncation
level tr (psi scale: e^0.006 - 1 for rises, e^0.006 for falls), and rate, the
average yearly rate of moves beyond tr over full days,

    rate = 252 (a + b mean CV / (1 - pi)),

the same intensity as Figure 2 (jump_risk_premia.p_intensity, README deviation
17). At the sample's mean CV it equals 252 times the observed daily count of
moves beyond tr, divided by 1 - pi. The covariance of (xi, sigma, rate) comes
from the GMM's (estimate_p_tails.py) by the delta method, with the sample's
mean CV as one more estimated parameter (moment CV_t - mean CV): with our 0.6%
moves bunched into late 2008, its sampling error is most of the rate's. The
rate's variance is then that of 252 mean(N) / (1 - pi) computed directly.

Output: ``_data/p_tail_fit.parquet``: one row per tail and parameter, with
columns side, parameter, estimate, tr, cov_xi, cov_sigma, cov_rate.
"""

from pathlib import Path

import numpy as np
import pandas as pd

from estimate_p_tails import truncation_level
from jump_risk_premia import TRADING_DAYS, p_intensity
from samples import Sample, sample_from_argv
from settings import config

DATA_DIR = Path(config("DATA_DIR"))
P_TAIL_FIT_PATH = DATA_DIR / "p_tail_fit.parquet"
FIT_PARAMETERS = ("xi", "sigma", "rate")  # jump_intensities.PARAMETERS


def rate_jacobian(estimates: pd.DataFrame, side: str) -> np.ndarray:
    """
    Derivatives of (xi, sigma, rate) of one tail in every GMM parameter and mean CV.

    Inputs:
        estimates (pd.DataFrame): estimate_p_tail_parameters output (with attrs)
        side (str): "left" or "right"

    Returns (np.ndarray): 3 x (k + 1), rows xi, sigma, rate; columns in the order of the rows of estimates, then mean CV.
    """
    names = list(zip(estimates["side"], estimates["parameter"]))
    value = dict(zip(names, estimates["estimate"]))
    pi, b = value[("both", "pi")], value[(side, "b")]
    full_day_cv = estimates.attrs["mean_cv"] / (1 - pi)
    jac = np.zeros((3, len(names) + 1))
    jac[0, names.index((side, "xi"))] = 1
    jac[1, names.index((side, "sigma"))] = 1
    jac[2, names.index((side, "a"))] = TRADING_DAYS
    jac[2, names.index((side, "b"))] = TRADING_DAYS * full_day_cv
    jac[2, names.index(("both", "pi"))] = TRADING_DAYS * b * full_day_cv / (1 - pi)
    jac[2, -1] = TRADING_DAYS * b / (1 - pi)  # mean CV
    return jac


def p_tail_fit(estimates: pd.DataFrame) -> pd.DataFrame:
    """
    The P tail fit for Table 1: xi, sigma and the full-day yearly rate per tail,
    with the truncation level and the covariance of the three.

    Inputs:
        estimates (pd.DataFrame): estimate_p_tail_parameters output (with attrs)

    Returns (pd.DataFrame): side, parameter, estimate, tr, cov_xi, cov_sigma, cov_rate.
    """
    value = dict(
        zip(zip(estimates["side"], estimates["parameter"]), estimates["estimate"])
    )
    rows = []
    for side in ("left", "right"):
        rate = TRADING_DAYS * float(
            p_intensity(value, side, estimates.attrs["mean_cv"])
        )
        point = {
            "xi": value[(side, "xi")],
            "sigma": value[(side, "sigma")],
            "rate": rate,
        }
        jac = rate_jacobian(estimates, side)
        if rate == 0:  # floored at zero (p_intensity): a reported 0 has no variance
            jac[2] = 0
        cov = jac @ estimates.attrs["covariance_with_mean_cv"] @ jac.T
        for i, name in enumerate(FIT_PARAMETERS):
            row = {"side": side, "parameter": name, "estimate": point[name],
                   "tr": truncation_level(side, estimates.attrs["move"])}  # fmt: skip
            row.update({f"cov_{p}": cov[i, j] for j, p in enumerate(FIT_PARAMETERS)})
            rows.append(row)
    return pd.DataFrame(rows)


def p_tail_fit_for(sample: Sample) -> pd.DataFrame:
    """
    The P tail fit of one sample, on its estimation window.

    Inputs:
        sample (Sample): REPLICATION (Sep 2003 - Dec 2008) or UPDATE
            (Sep 2003 - UPDATE_END_DATE)

    Returns (pd.DataFrame): p_tail_fit output for that sample.
    """
    from estimate_p_tails import estimate_p_tails_for

    return p_tail_fit(estimate_p_tails_for(sample))


if __name__ == "__main__":
    sample = sample_from_argv()
    fit = p_tail_fit_for(sample)
    fit.to_parquet(sample.path(DATA_DIR, "p_tail_fit", "parquet"), index=False)
    fit["std_error"] = [
        np.sqrt(getattr(r, f"cov_{r.parameter}")) for r in fit.itertuples()
    ]
    print(
        fit[["side", "parameter", "estimate", "std_error", "tr"]].to_string(index=False)
    )
