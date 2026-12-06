"""Expected integrated volatility from the restricted VAR(22) of Appendix C, an input to Figure 2.

The VAR is the one behind the paper's Table 8; Table 8 itself is not one of our
exhibits, so only the forecasts are written out.

The P part of Figure 2's risk premia needs E_t^P[ integral_t^T sigma_s^2 ds ], the
expected diffusive variance until each option's expiration, because the P jump
intensity rises with volatility (equation 3.6). Bollerslev and Todorov (2011,
working paper, Section 3.2 and Appendix C) forecast it with a VAR of order 22 for

    X_t = (CV_t, RJV_t, LJV_t, overnight return_t^2)',

restricted HAR-style (Corsi, 2009) so that only the daily, weekly and monthly
averages of the lags enter, equation (C.11):

    X_t = A0 + A1 X_{t-1} + A5 (1/5) sum_{i=1..5} X_{t-i} + A22 (1/22) sum_{i=1..22} X_{t-i} + e_t.

Every equation has the same regressors, so equation-by-equation OLS is efficient.
The expected integrated volatility to expiration is the sum of the iterated
forecasts of the first element (CV) over the trading days to expiration; we iterate
the VAR in companion form (the paper's "recursive linear projections").

Units: daily percent squared (a 1% daily volatility is CV = 1), as in the paper.
Standard errors: heteroskedasticity-robust (White); the paper does not say.
Sample: September 2003 - December 2008, the same window as the P tails (
see estimate_p_tails.py for why it differs from the paper's 1990 - June 2007).

Output: ``_data/expected_cv.parquet`` (per option date: horizon in trading days, and the
expected sum and average of daily CV over it).

The update (``python var_forecasts.py update``) forecasts on the joined P panels,
so the 22 lags of January 2009 reach back into December 2008:

- ``expected_cv_update.parquet``: the update's option days, with the
  replication's VAR (Sep 2003 - Dec 2008) held fixed: Figure 2's out-of-sample
  baseline;
- ``expected_cv_update_reestimated.parquet``: every option day with a P panel
  (Sep 2003 - UPDATE_END_DATE), with the VAR re-estimated on that whole window:
  the robustness line.
"""

from pathlib import Path

import numpy as np
import pandas as pd

from estimate_p_tails import CV_UNITS, P_ESTIMATION_END, P_ESTIMATION_START
from samples import REPLICATION, UPDATE, sample_from_argv
from settings import config

DATA_DIR = Path(config("DATA_DIR"))
EXPECTED_CV_PATH = DATA_DIR / "expected_cv.parquet"

VARIABLES = ["cv", "rjv", "ljv", "r_on_sq"]  # P panel columns (realized_measures.py)
LAGS = (1, 5, 22)
N_LAGS = 22


def var_data(daily):
    """The four VAR variables in daily percent squared, indexed by date.

    The first TAQ day has no overnight return (no previous close) and is dropped.
    """
    d = daily.sort_values("date").set_index("date")
    return (d[VARIABLES].astype(float) * CV_UNITS).dropna()


def har_regressors(x):
    """Regressors of (C.11) for each day with 22 lags available: [1, X_{t-1}, avg5, avg22].

    ``x`` is a (T x 4) array; returns (T - 22) x 13 rows aligned with x[22:].

    >>> x = np.arange(30 * 4, dtype=float).reshape(30, 4)
    >>> har_regressors(x).shape
    (8, 13)
    """
    x = np.asarray(x, dtype=float)
    rows = []
    for t in range(N_LAGS, len(x)):
        rows.append(
            np.concatenate(
                [[1.0], x[t - 1], x[t - 5 : t].mean(axis=0), x[t - 22 : t].mean(axis=0)]
            )
        )
    return np.array(rows)


def fit_har_var(x):
    """OLS of (C.11). Returns dict with A0 (4,), A1, A5, A22 (4 x 4) and matching White s.e."""
    x = np.asarray(x, dtype=float)
    z = har_regressors(x)
    y = x[N_LAGS:]
    coef, *_ = np.linalg.lstsq(z, y, rcond=None)  # 13 x 4
    resid = y - z @ coef
    zz_inv = np.linalg.inv(z.T @ z)
    se = np.empty_like(coef)
    for j in range(y.shape[1]):
        meat = (z * resid[:, [j]]).T @ (z * resid[:, [j]])
        se[:, j] = np.sqrt(np.diag(zz_inv @ meat @ zz_inv))
    n = x.shape[1]

    def split(m):
        return {
            "A0": m[0],
            "A1": m[1 : 1 + n].T,
            "A5": m[1 + n : 1 + 2 * n].T,
            "A22": m[1 + 2 * n :].T,
        }

    return {"coef": split(coef), "se": split(se), "n_obs": len(y)}


def companion(coef):
    """Intercept c and matrix F of the companion form Z_{t+1} = c + F Z_t, Z_t = (X_t, ..., X_{t-21})."""
    a0, a1, a5, a22 = coef["A0"], coef["A1"], coef["A5"], coef["A22"]
    n = len(a0)
    first = np.zeros((n, n * N_LAGS))
    for lag in range(N_LAGS):  # lag 0 is X_t
        block = a22 / 22
        if lag < 5:
            block = block + a5 / 5
        if lag == 0:
            block = block + a1
        first[:, lag * n : (lag + 1) * n] = block
    f = np.zeros((n * N_LAGS, n * N_LAGS))
    f[:n] = first
    f[n:, : n * (N_LAGS - 1)] = np.eye(n * (N_LAGS - 1))
    c = np.zeros(n * N_LAGS)
    c[:n] = a0
    return c, f


def expected_cv_sums(x, coef, horizons):
    """Sum of the 1..h step-ahead forecasts of CV made at each day t (NaN without 22 lags).

    ``x`` is the (T x 4) data, ``horizons`` an integer array of length T (h_t >= 1).
    """
    x = np.asarray(x, dtype=float)
    c, f = companion(coef)
    out = np.full(len(x), np.nan)
    for t in range(N_LAGS - 1, len(x)):
        h = int(horizons[t]) if np.isfinite(horizons[t]) else 0
        if h < 1:
            continue
        z = x[t - N_LAGS + 1 : t + 1][::-1].ravel()  # X_t, X_{t-1}, ..., X_{t-21}
        total = 0.0
        for _ in range(h):
            z = c + f @ z
            total += z[0]
        out[t] = total
    return out


def expected_cv(daily, option_days, coef):
    """Per option date: horizon h (trading days to settlement) and E[sum of daily CV over h]."""
    x = var_data(daily)
    horizon = option_days.set_index("date")["bus_days_to_settlement"].reindex(x.index)
    sums = expected_cv_sums(x.to_numpy(), coef, horizon.to_numpy(dtype=float))
    out = pd.DataFrame(
        {"horizon": horizon, "expected_cv_sum": sums}, index=x.index
    ).dropna()
    out["expected_cv_avg"] = out["expected_cv_sum"] / out["horizon"]
    return out.reset_index()


def estimate_var(daily, start=P_ESTIMATION_START, end=P_ESTIMATION_END):
    """Fit (C.11) on the estimation window."""
    x = var_data(daily)
    x = x[(x.index >= pd.Timestamp(start)) & (x.index <= pd.Timestamp(end))]
    fit = fit_har_var(x.to_numpy())
    fit["first_date"], fit["last_date"] = x.index[N_LAGS], x.index[-1]
    return fit


def fixed_and_reestimated_var(daily: pd.DataFrame) -> tuple[dict, dict]:
    """
    The VAR on the replication's window (held fixed) and on the update's (re-estimated).

    Inputs:
        daily (pd.DataFrame): a P panel's daily table (the joined panels for the update)

    Returns (tuple[dict, dict]): estimate_var output on REPLICATION's P window, then on UPDATE's.
    """
    fixed = estimate_var(
        daily, REPLICATION.p_estimation_start, REPLICATION.p_estimation_end
    )
    reestimated = estimate_var(
        daily, UPDATE.p_estimation_start, UPDATE.p_estimation_end
    )
    return fixed, reestimated


def load_expected_cv(
    data_dir: Path = DATA_DIR, stem: str = "expected_cv"
) -> pd.DataFrame:
    """
    Load saved CV forecasts.

    Inputs:
        data_dir (Path): the data folder
        stem (str): expected_cv, expected_cv_update or expected_cv_update_reestimated

    Returns (pd.DataFrame): the daily forecasts of continuous variation.
    """
    return pd.read_parquet(Path(data_dir) / f"{stem}.parquet")


def write_update_forecasts(data_dir: Path = DATA_DIR) -> None:
    """
    Write the update's two forecast files (see the module docstring).

    Inputs:
        data_dir (Path): the data folder

    Returns (None): writes expected_cv_update.parquet and expected_cv_update_reestimated.parquet.
    """
    from realized_measures import load_full_p_panel
    from risk_neutral_measures import (
        load_full_risk_neutral_measures,
        load_risk_neutral_measures,
    )

    daily = load_full_p_panel(data_dir).daily
    fixed, reestimated = fixed_and_reestimated_var(daily)
    update_days = load_risk_neutral_measures(data_dir, UPDATE)
    expected_cv(daily, update_days, fixed["coef"]).to_parquet(
        UPDATE.path(data_dir, "expected_cv", "parquet")
    )
    all_days = load_full_risk_neutral_measures(data_dir)
    expected_cv(daily, all_days, reestimated["coef"]).to_parquet(
        Path(data_dir) / "expected_cv_update_reestimated.parquet"
    )
    print(
        f"Update VAR forecasts: fixed VAR ({fixed['first_date']:%Y-%m-%d} to "
        f"{fixed['last_date']:%Y-%m-%d}) and re-estimated ("
        f"{reestimated['first_date']:%Y-%m-%d} to {reestimated['last_date']:%Y-%m-%d})"
    )


if __name__ == "__main__" and sample_from_argv() == UPDATE:
    write_update_forecasts()
elif __name__ == "__main__":
    from realized_measures import load_p_panel
    from risk_neutral_measures import load_risk_neutral_measures

    daily = load_p_panel().daily
    fit = estimate_var(daily)
    ecv = expected_cv(daily, load_risk_neutral_measures(), fit["coef"])
    ecv.to_parquet(EXPECTED_CV_PATH)
    a1 = fit["coef"]
    persistence = a1["A1"][0, 0] + a1["A5"][0, 0] + a1["A22"][0, 0]
    print(
        f"VAR(22) on {fit['first_date']:%Y-%m-%d} to {fit['last_date']:%Y-%m-%d} "
        f"({fit['n_obs']:,} days); CV own persistence {persistence:.3f}; "
        f"expected CV for {len(ecv):,} option days"
    )
