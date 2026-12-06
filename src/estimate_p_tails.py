"""Estimate the statistical (P) jump-tail parameters, an input to Figure 2.

The model and moment conditions are those of the paper's Table 6 (Appendix A.1);
Table 6 itself is not one of our exhibits, so the estimates are written as an
intermediate file for jump_risk_premia.py.

Bollerslev and Todorov (2011, working paper) model each P jump tail beyond a
truncation level as generalized Pareto (GPD) with shape xi and scale sigma, and
let the jump intensity rise linearly with volatility, equation (3.6):

    nu_t(dx) = (alpha_0 + alpha_1 sigma_t^2) nu(x) dx      (separately for each tail).

The parameters theta = (sigma+-, xi+-, a+- = alpha_0 nu_bar(tr), b+- = alpha_1 nu_bar(tr), pi)
solve the exactly identified moment conditions of Appendix A.1, using all 5-minute
returns r_{t,j} beyond a +-0.6% move (the paper's truncation, tr+ = e^0.006 - 1 on
the psi+ scale and tr- = e^0.006 on the psi- scale):

 1-2. GPD likelihood scores of the exceedances u = psi(r) - tr  (per tail): the MLE.
 3.   mean_t [N_t - (1 - pi) a - b CV_t]           = 0,
 4.   mean_t [N_t - (1 - pi) a - b CV_t] CV_{t-1}  = 0,  where N_t = number of exceedances on day t
                                                      (per tail): an IV regression of N_t on CV_t.
 5.   (1 - pi) mean(overnight return^2) - pi mean(RV) = 0:  pi, the overnight share of variance.

Units, as in Table 6: CV_t in daily percent squared (a 1% daily volatility is
CV = 1), so a and b are expected exceedances per day; sigma is reported as
100 sigma.

Standard errors: delta method for exactly identified GMM, Var = G^-1 S G^-1' / T,
with S the Parzen-kernel long-run covariance of the daily moment contributions.
The paper does not state its choice for Table 6. We use Newey and West's (1994)
rule for the Parzen kernel, floor(4 (T/100)^(4/25)): 6 lags for the 1,337 estimation
days of Sep 2003 - Dec 2008. (The paper's 70 lags are for its rank tests on 1990-2008
volatility series. Our 0.6% moves are bunched into a few weeks of late 2008, and
70 lags of mostly empty days add noisy cross-day terms that shrank the standard
error of xi to about half the textbook (1 + xi)/sqrt(n).) The lag count only
enters S, so it changes the standard errors, never the estimates.

Sample (deviation from the paper): the paper estimates on January 1990 - June 2007.
TAQ starts in September 2003, and SPY has only a handful of 0.6% five-minute moves
before July 2007 (the course staff counted 4) against hundreds after, so the tail
cannot be fit on data through June 2007. Following the course instructions we
estimate on September 2003 - December 2008, the overlap with the paper's sample.
Figure 2 therefore has no separate out-of-sample period.

Output: ``_data/p_tail_parameters.csv`` (side, parameter, estimate, std_error;
sigma in decimal units).
"""

from pathlib import Path

import numpy as np
import pandas as pd
from scipy import optimize, stats

from estimate_q_tails import long_run_covariance
from samples import REPLICATION, Sample, sample_from_argv
from settings import config

DATA_DIR = Path(config("DATA_DIR"))
P_TAIL_PATH = DATA_DIR / "p_tail_parameters.csv"
# P-side estimation window (see module docstring and settings.py): all TAQ data in the paper's sample.
P_ESTIMATION_START = pd.Timestamp(config("P_ESTIMATION_START_DATE"))
P_ESTIMATION_END = pd.Timestamp(config("P_ESTIMATION_END_DATE"))

TRUNCATION_MOVE = 0.006  # log move of 0.6% (Appendix A.1)
CV_UNITS = 1e4  # decimal squared returns -> percent squared
SIDES = ("left", "right")
TAIL_PARAMETERS = ("sigma", "xi", "a", "b")


def truncation_level(side, move=TRUNCATION_MOVE):
    """tr on the psi scale for a log move of ``move``: e^move - 1 (right) or e^move (left).

    >>> round(truncation_level("right"), 6), round(truncation_level("left"), 6)
    (0.006018, 1.006018)
    """
    if side == "right":
        return float(np.expm1(move))
    if side == "left":
        return float(np.exp(move))
    raise ValueError(f"side must be 'left' or 'right', got {side!r}")


def exceedances(returns, side, move=TRUNCATION_MOVE):
    """Exceedances u = psi(r) - tr of the log returns beyond the truncation (NaN elsewhere).

    psi+(r) = e^r - 1 for the right tail and psi-(r) = e^-r for the left tail,
    so u > 0 exactly when r > move (right) or r < -move (left).

    >>> np.round(exceedances(np.array([0.01, 0.001, -0.01]), "right"), 6).tolist()
    [0.004032, nan, nan]
    """
    r = np.asarray(returns, dtype=float)
    if side == "right":
        u = np.expm1(r) - truncation_level("right", move)
        beyond = r > move
    else:
        u = np.exp(-r) - truncation_level("left", move)
        beyond = r < -move
    return np.where(beyond, u, np.nan)


def gpd_scores(u, sigma, xi):
    """Scores (phi_1, phi_2) of the GPD log-likelihood in (sigma, xi), Appendix A.1.

    >>> s = gpd_scores(np.array([0.001]), 0.002, 0.3)
    >>> s.shape
    (1, 2)
    """
    u = np.asarray(u, dtype=float)
    z = 1 + xi * u / sigma
    phi1 = -1 / sigma + (xi * u / sigma**2) * (1 + 1 / xi) / z
    phi2 = np.log(z) / xi**2 - (u / sigma) * (1 + 1 / xi) / z
    return np.column_stack([phi1, phi2])


def fit_gpd(u):
    """Maximum likelihood (sigma, xi) of a GPD for exceedances ``u`` > 0 (solves the score equations)."""
    u = np.asarray(u, dtype=float)
    u = u[np.isfinite(u)]
    if len(u) < 10:
        raise ValueError(f"only {len(u)} exceedances; too few to fit a tail")
    xi0, _, sigma0 = stats.genpareto.fit(u, floc=0)

    def negloglik(p):
        sigma, xi = np.exp(p[0]), p[1]
        z = 1 + xi * u / sigma
        if np.any(z <= 0) or abs(xi) < 1e-8:
            return np.inf
        return len(u) * np.log(sigma) + (1 + 1 / xi) * np.log(z).sum()

    res = optimize.minimize(
        negloglik,
        x0=[np.log(sigma0), xi0 if abs(xi0) > 1e-3 else 0.05],
        method="Nelder-Mead",
        options={"xatol": 1e-12, "fatol": 1e-12, "maxiter": 20000},
    )
    return float(np.exp(res.x[0])), float(res.x[1])


def overnight_share(overnight_sq, rv):
    """pi from (1 - pi) mean(overnight^2) - pi mean(RV) = 0.

    >>> overnight_share(np.array([1.0, 1.0]), np.array([3.0, 3.0]))
    0.25
    """
    on, rv = np.mean(overnight_sq), np.mean(rv)
    return float(on / (on + rv))


def jump_intensity(counts, cv, cv_lag, pi):
    """(a, b) from the two count moment conditions (an IV regression of N_t on CV_t).

    Solves mean[N - (1-pi) a - b CV] = 0 and mean[(N - (1-pi) a - b CV) CV_lag] = 0.
    """
    n, cv, z = (np.asarray(x, dtype=float) for x in (counts, cv, cv_lag))
    lhs = np.array([[(1 - pi), cv.mean()], [(1 - pi) * z.mean(), (cv * z).mean()]])
    rhs = np.array([n.mean(), (n * z).mean()])
    a, b = np.linalg.solve(lhs, rhs)
    return float(a), float(b)


def estimation_panel(
    daily, returns, start=P_ESTIMATION_START, end=P_ESTIMATION_END, move=TRUNCATION_MOVE,
    jump_conditioned=False,
):  # fmt: skip
    """Daily inputs to the moments over the window; CV_{t-1} is needed, so a window
    starting on the panel's first day starts on its second.

    ``daily`` and ``returns`` are the P panel's daily and increments tables
    (realized_measures.load_p_panel): daily has date, cv, rv, r_on_sq (decimal);
    returns has date and the 5-minute log return r.

    ``jump_conditioned=True`` is our robustness variant, not the paper's method
    (used by p_tail_sensitivity.py): only moves that are also beyond their jump
    threshold alpha_{t,i} (column ``alpha`` of ``returns``) count as exceedances.

    Returns (panel, exceedances by tail), where panel has cv, cv_lag (percent^2),
    overnight_sq, rv and the daily exceedance counts, and the exceedances are lists
    of (day position, u) per tail.
    """
    d = daily.sort_values("date").set_index("date")
    # CV_{t-1} from the whole panel, before the window is cut, so that a window
    # starting after the panel does (e.g. Jan 2009) keeps its first day
    d = d.assign(cv_lag=d["cv"].shift(1))
    d = d[(d.index >= pd.Timestamp(start)) & (d.index <= pd.Timestamp(end))]
    panel = pd.DataFrame(
        {
            "cv": d["cv"] * CV_UNITS,
            "cv_lag": d["cv_lag"] * CV_UNITS,
            "overnight_sq": d["r_on_sq"] * CV_UNITS,
            "rv": d["rv"] * CV_UNITS,
        }
    )
    # The panel's first day has no CV_{t-1} and is dropped from every moment, not
    # only the count moments that need it (the paper sums the others from t = 1):
    # one day in ~1,300, so it does not matter in practice
    panel = panel.dropna()
    r = returns[returns["date"].isin(panel.index)]
    if jump_conditioned:
        r = r[r["r"].abs() > r["alpha"]]
    exceed = {}
    for side in SIDES:
        u = exceedances(r["r"].to_numpy(), side, move)
        keep = np.isfinite(u)
        exceed[side] = pd.DataFrame({"date": r["date"].to_numpy()[keep], "u": u[keep]})
        panel[f"n_{side}"] = (
            exceed[side]
            .groupby("date")
            .size()
            .reindex(panel.index)
            .fillna(0)
            .astype(int)
        )
    return panel, exceed


def daily_moments(theta, panel, exceed):
    """Daily contributions to the 9 moment conditions (T x 9), ordered as ``parameter_names()``."""
    pi = theta[-1]
    days = panel.index
    cols = []
    for k, side in enumerate(SIDES):
        sigma, xi, a, b = theta[4 * k : 4 * k + 4]
        e = exceed[side]
        scores = pd.DataFrame(gpd_scores(e["u"].to_numpy(), sigma, xi), index=e["date"])
        by_day = scores.groupby(level=0).sum().reindex(days).fillna(0.0).to_numpy()
        resid = (
            panel[f"n_{side}"].to_numpy() - (1 - pi) * a - b * panel["cv"].to_numpy()
        )
        cols += [by_day[:, 0], by_day[:, 1], resid, resid * panel["cv_lag"].to_numpy()]
    cols.append(
        (1 - pi) * panel["overnight_sq"].to_numpy() - pi * panel["rv"].to_numpy()
    )
    return np.column_stack(cols)


def parameter_names():
    return [(side, p) for side in SIDES for p in TAIL_PARAMETERS] + [("both", "pi")]


def solve_p_tails(panel, exceed):
    """Point estimates: closed form for pi, GPD MLE per tail, then the IV regression."""
    pi = overnight_share(panel["overnight_sq"], panel["rv"])
    theta = []
    for side in SIDES:
        sigma, xi = fit_gpd(exceed[side]["u"])
        a, b = jump_intensity(panel[f"n_{side}"], panel["cv"], panel["cv_lag"], pi)
        theta += [sigma, xi, a, b]
    return np.array(theta + [pi])


def newey_west_lags(n_days: int) -> int:
    """
    Newey and West's (1994) rule-of-thumb lag count for a Parzen-kernel long-run covariance.

    Inputs:
        n_days (int): number of daily observations, T

    Returns (int): floor(4 (T / 100)^(4/25)), e.g. 6 for T = 1,337.
    """
    return int(np.floor(4 * (n_days / 100) ** (4 / 25)))


def gmm_covariance(
    theta: np.ndarray,
    panel: pd.DataFrame,
    exceed: dict,
    lags: int | None = None,
    rel_step: float = 1e-6,
    mean_of: np.ndarray | None = None,
) -> np.ndarray:
    """
    Covariance of the exactly identified GMM estimates (sandwich, HAC).

    With ``mean_of``, the sample mean of that daily series is one more parameter,
    with moment x_t - mean, appended last: its covariance with the estimates is
    what a function of both (Table 1's rate, at the mean CV) needs. The k x k block
    of the estimates is the same either way (the Jacobian is block diagonal).

    Inputs:
        theta (np.ndarray): the estimates, in parameter_names() order
        panel (pd.DataFrame): the daily estimation panel
        exceed (dict): each tail's exceedances
        lags (int | None): HAC lags; default the Newey-West rule for the panel's length
        rel_step (float): relative step of the numerical Jacobian
        mean_of (np.ndarray | None): a daily series whose mean is appended as a parameter

    Returns (np.ndarray): k x k covariance in parameter_names() order, or (k + 1) x (k + 1) with mean_of.
    """
    if lags is None:
        lags = newey_west_lags(len(panel))

    def mean_moments(th):
        return daily_moments(th, panel, exceed).mean(axis=0)

    k = len(theta)
    jac = np.empty((k, k))
    for i in range(k):
        step = rel_step * max(abs(theta[i]), 1e-4)
        up, down = theta.copy(), theta.copy()
        up[i] += step
        down[i] -= step
        jac[:, i] = (mean_moments(up) - mean_moments(down)) / (2 * step)
    moments = daily_moments(theta, panel, exceed)
    if mean_of is not None:
        jac = np.block([[jac, np.zeros((k, 1))], [np.zeros((1, k)), -np.ones((1, 1))]])
        moments = np.column_stack([moments, mean_of - mean_of.mean()])
    jac_inv = np.linalg.inv(jac)
    omega = long_run_covariance(moments, lags)
    return jac_inv @ omega @ jac_inv.T / len(panel)


def gmm_standard_errors(
    theta: np.ndarray,
    panel: pd.DataFrame,
    exceed: dict,
    lags: int | None = None,
    rel_step: float = 1e-6,
) -> np.ndarray:
    """
    Standard errors of the exactly identified GMM estimates (gmm_covariance's diagonal).

    Inputs:
        theta (np.ndarray): the estimates, in parameter_names() order
        panel (pd.DataFrame): the daily estimation panel
        exceed (dict): each tail's exceedances
        lags (int | None): HAC lags; default the Newey-West rule for the panel's length
        rel_step (float): relative step of the numerical Jacobian

    Returns (np.ndarray): one standard error per parameter.
    """
    return np.sqrt(np.diag(gmm_covariance(theta, panel, exceed, lags, rel_step)))


def estimate_p_tail_parameters(
    daily, returns, start=P_ESTIMATION_START, end=P_ESTIMATION_END,
    move=TRUNCATION_MOVE, lags=None, standard_errors=True, jump_conditioned=False,
):  # fmt: skip
    """Table 6: estimates (sigma in decimal units here) and standard errors, tidy format.

    ``lags`` (HAC lag count of the standard errors) defaults to the Newey-West rule
    for the window's length.
    """
    panel, exceed = estimation_panel(
        daily, returns, start, end, move, jump_conditioned=jump_conditioned
    )
    if lags is None:
        lags = newey_west_lags(len(panel))
    theta = solve_p_tails(panel, exceed)
    k = len(theta)
    cov_with_mean_cv = (
        gmm_covariance(theta, panel, exceed, lags, mean_of=panel["cv"].to_numpy())
        if standard_errors
        else np.full((k + 1, k + 1), np.nan)
    )
    cov = cov_with_mean_cv[:k, :k]
    se = np.sqrt(np.diag(cov))
    rows = []
    for (side, name), value, error in zip(parameter_names(), theta, se):
        rows.append(
            {"side": side, "parameter": name, "estimate": value, "std_error": error}
        )
    out = pd.DataFrame(rows)
    out.attrs.update(
        {
            "n_days": len(panel),
            "first_date": panel.index.min(),
            "last_date": panel.index.max(),
            "n_exceed_left": len(exceed["left"]),
            "n_exceed_right": len(exceed["right"]),
            "mean_cv": float(panel["cv"].mean()),
            "move": move,
            "hac_lags": lags,
            "covariance": cov,  # in the order of the rows (parameter_names())
            # the same, with mean_cv appended as a last parameter (p_tail_fit.py)
            "covariance_with_mean_cv": cov_with_mean_cv,
        }
    )
    return out


def estimate_p_tails_for(
    sample: Sample, data_dir: Path = DATA_DIR, standard_errors: bool = True
) -> pd.DataFrame:
    """
    The P tail estimates of one sample, on its estimation window.

    Inputs:
        sample (Sample): REPLICATION (the replication panel, Sep 2003 - Dec 2008)
            or UPDATE (the joined panels, Sep 2003 - UPDATE_END_DATE)
        data_dir (Path): the folder of the P panels
        standard_errors (bool): whether to compute the GMM standard errors

    Returns (pd.DataFrame): estimate_p_tail_parameters output, with its attrs.
    """
    from realized_measures import load_full_p_panel, load_p_panel

    panel = (
        load_p_panel(data_dir) if sample == REPLICATION else load_full_p_panel(data_dir)
    )
    return estimate_p_tail_parameters(
        panel.daily,
        panel.increments,
        sample.p_estimation_start,
        sample.p_estimation_end,
        standard_errors=standard_errors,
    )


def params_dict(estimates):
    """{(side, parameter): estimate} from the tidy estimates."""
    return dict(
        zip(zip(estimates["side"], estimates["parameter"]), estimates["estimate"])
    )


def load_p_tail_parameters(
    data_dir: Path = DATA_DIR, sample: Sample = REPLICATION
) -> dict[tuple[str, str], float]:
    """
    Our P tail estimates (sigma in decimal units), by side and parameter.

    Inputs:
        data_dir (Path): the data folder
        sample (Sample): REPLICATION or UPDATE

    Returns (dict[tuple[str, str], float]): {(side, parameter): estimate}.
    """
    t = pd.read_csv(sample.path(data_dir, "p_tail_parameters", "csv"))
    return dict(zip(zip(t["side"], t["parameter"]), t["estimate"]))


if __name__ == "__main__":
    sample = sample_from_argv()
    estimates = estimate_p_tails_for(sample)
    estimates.to_csv(sample.path(DATA_DIR, "p_tail_parameters", "csv"), index=False)
    a = estimates.attrs
    print(
        f"P tails on {a['first_date']:%Y-%m-%d} to {a['last_date']:%Y-%m-%d}, "
        f"{a['n_days']:,} days; exceedances: {a['n_exceed_left']} left, {a['n_exceed_right']} right"
    )
    print(estimates.to_string(index=False, float_format="{:.5f}".format))
