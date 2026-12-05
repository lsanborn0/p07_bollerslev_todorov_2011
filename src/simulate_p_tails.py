"""
Monte Carlo of the P tail estimator: why the 0.6% cutoff thins the tail in 2008.

The paper fits a generalized Pareto distribution (GPD) to every 5-minute move
beyond 0.6% (Appendix A.1), and chose 0.6% because it exceeds every jump
threshold alpha_{t,i} in its sample, so that every such move is a jump (p. 2201).
In our 2003-2008 sample that fails in the crisis: alpha_{t,i} exceeds 0.6% on
many increments, so ordinary (diffusive) moves enter the fit.

This simulation gives the jumps the paper's own tails (Table A.I) and asks what
the estimator recovers, with volatility following either our calm pre-July-2007
path or our full September 2003 - December 2008 path. Each simulated day has
80 five-minute log returns:

- diffusion: normal, with variance CV_t * TOD_i / 80, from our daily CV path and
  time-of-day factor (TOD has mean 1, so the day's diffusive variance is CV_t);
- jumps, per tail: Poisson counts in random bars, with sizes from the GPD on the
  paper's psi scale. Jumps are drawn from a floor of 0.5%, below the 0.6% cutoff,
  so that diffusion can carry a jump across the cutoff in both directions (with
  jumps only beyond 0.6%, it could push them below but never above, which thins
  the moves just past the cutoff and biases xi down). Below the cutoff the same
  GPD is extended by threshold stability, so beyond 0.6% the jumps keep the
  paper's tail and rate: (1 - pi) a + b CV_t a day (CV_t in daily percent
  squared, as in Table A.I).
"""

from pathlib import Path

import numpy as np
import pandas as pd

from estimate_p_tails import (
    CV_UNITS,
    TRUNCATION_MOVE,
    exceedances,
    fit_gpd,
    truncation_level,
)
from realized_measures import bipower_alpha_bar, jump_thresholds, time_of_day_factor
from settings import config

DATA_DIR = Path(config("DATA_DIR"))
SIMULATION_PATH = DATA_DIR / "p_tail_simulation.parquet"

SIDES = ("left", "right")
N_INCREMENTS = 80
METHODS = ("paper", "jump_conditioned")

# The paper's P tails (Table A.I, JF p. 2202): sigma on the psi scale (the table
# reports 100 sigma); a = alpha_0 nu(tr) and b = alpha_1 nu(tr), in jumps beyond
# 0.6% per day, with CV in daily percent squared; pi = E(pi_t).
PAPER_TAILS = {
    "left": {"xi": 0.3865, "sigma": 0.001709, "a": 0.0084, "b": 0.0333},
    "right": {"xi": 0.4361, "sigma": 0.001740, "a": 0.0002, "b": 0.0361},
}
PAPER_PI = 0.2076
CALM_END = pd.Timestamp(
    "2007-06-30"
)  # the paper's estimation end; few 0.6% moves before
CALM_DAYS = 10_000  # the calm path is tiled to about this many days
N_REPLICATIONS = 50
SEED = 32800
# Jumps are drawn from here up (see the module docstring); added after the reviewer
# (PR #9) showed that drawing them only beyond 0.6% biased xi down by design.
JUMP_FLOOR_MOVE = 0.005


def gpd_jumps(
    n: int,
    side: str,
    xi: float,
    sigma: float,
    rng: np.random.Generator,
    move: float = TRUNCATION_MOVE,
) -> np.ndarray:
    """
    Log jumps beyond the move whose excess on the psi scale is GPD(xi, sigma).

    The paper measures a jump x on the psi scale: psi+(x) = e^x - 1 for the right
    tail and psi-(x) = e^-x for the left (Appendix A.1). A draw u > 0 from the GPD
    gives psi = tr + u, which is inverted back to the log jump x.

    Inputs:
        n (int): number of jumps
        side (str): "left" or "right"
        xi (float): GPD shape (tail index)
        sigma (float): GPD scale, psi units
        rng (np.random.Generator): random number generator
        move (float): where the jumps start, as a log move (default the 0.6% cutoff)

    Returns (np.ndarray): n log jumps, all beyond +-move on the given side.
    """
    u = sigma / xi * ((1 - rng.uniform(size=n)) ** (-xi) - 1)
    psi = truncation_level(side, move) + u
    return np.log1p(psi) if side == "right" else -np.log(psi)


def extend_tail(tail: dict[str, float], side: str, move: float) -> dict[str, float]:
    """
    The same GPD tail, from a lower move up: beyond the 0.6% cutoff it is unchanged.

    Threshold stability: if the excess over tr is GPD(xi, sigma), the excess over a
    lower tr' = tr - d is GPD(xi, sigma - xi d), and the share of those jumps that
    also pass tr is (1 + xi d / (sigma - xi d))^(-1/xi), so the rates a and b are
    divided by it.

    Inputs:
        tail (dict[str, float]): xi, sigma (psi scale), a, b, as beyond the 0.6% cutoff
        side (str): "left" or "right"
        move (float): the lower move the jumps start from

    Returns (dict[str, float]): xi, sigma, a, b of the jumps beyond move.
    """
    d = truncation_level(side, TRUNCATION_MOVE) - truncation_level(side, move)
    sigma = tail["sigma"] - tail["xi"] * d
    beyond_cutoff = (1 + tail["xi"] * d / sigma) ** (-1 / tail["xi"])
    return {
        "xi": tail["xi"],
        "sigma": sigma,
        "a": tail["a"] / beyond_cutoff,
        "b": tail["b"] / beyond_cutoff,
    }


def simulate_returns(
    cv: np.ndarray,
    tod: np.ndarray,
    tails: dict[str, dict[str, float]],
    pi: float,
    rng: np.random.Generator,
    diffusion: bool = True,
) -> np.ndarray:
    """
    Simulated 5-minute log returns: diffusion scaled by CV_t and TOD_i, plus tail jumps.

    Inputs:
        cv (np.ndarray): daily continuous variation CV_t (decimal), one per day
        tod (np.ndarray): time-of-day factor TOD_i, length 80, mean 1
        tails (dict[str, dict[str, float]]): per side, xi, sigma (psi scale), a, b
        pi (float): the share of variance that accrues overnight
        rng (np.random.Generator): random number generator
        diffusion (bool): False leaves out the diffusive part (jumps only); CV_t
            still drives the jump intensity

    Returns (np.ndarray): days x 80 log returns.
    """
    variance = np.outer(cv, tod) / N_INCREMENTS
    r = np.sqrt(variance) * rng.standard_normal(variance.shape)
    if not diffusion:
        r = np.zeros_like(r)
    for side in SIDES:
        tail = extend_tail(tails[side], side, JUMP_FLOOR_MOVE)
        rate = (1 - pi) * tail["a"] + tail["b"] * cv * CV_UNITS
        counts = rng.poisson(rate)
        days = np.repeat(np.arange(len(cv)), counts)
        bars = rng.integers(0, N_INCREMENTS, size=len(days))
        jumps = gpd_jumps(
            len(days), side, tail["xi"], tail["sigma"], rng, JUMP_FLOOR_MOVE
        )
        np.add.at(r, (days, bars), jumps)
    return r


def fit_tail(
    r: np.ndarray, side: str, alpha: np.ndarray | None = None
) -> tuple[float, int]:
    """
    The GPD tail index of the moves beyond 0.6%, by the paper's method or the variant.

    The paper's method (Appendix A.1) fits every move beyond the cutoff. The
    jump-conditioned variant (our robustness check) fits only the moves that are
    also beyond their jump threshold alpha_{t,i}, i.e. flagged as jumps.

    Inputs:
        r (np.ndarray): days x 80 log returns
        side (str): "left" or "right"
        alpha (np.ndarray | None): days x 80 jump thresholds; None for the paper's method

    Returns (tuple[float, int]): the estimated xi and the number of moves fitted.
    """
    u = exceedances(r.ravel(), side)
    if alpha is not None:
        u = np.where(np.abs(r.ravel()) > alpha.ravel(), u, np.nan)
    u = u[np.isfinite(u)]
    _, xi = fit_gpd(u)
    return xi, len(u)


def run_simulation(
    paths: dict[str, np.ndarray],
    tod: np.ndarray,
    tails: dict[str, dict[str, float]],
    pi: float,
    n_replications: int,
    seed: int,
    diffusion_off: tuple[str, ...] = (),
) -> pd.DataFrame:
    """
    Simulate each volatility path n_replications times and estimate both tails.

    Each replication goes through the same steps as our data: alpha-bar, TOD and
    the jump thresholds alpha_{t,i} are re-estimated from the simulated returns
    (realized_measures.py), then the tail index is fitted by the paper's method
    and by the jump-conditioned variant.

    Inputs:
        paths (dict[str, np.ndarray]): run name -> daily CV path (decimal)
        tod (np.ndarray): time-of-day factor used to simulate, length 80
        tails (dict[str, dict[str, float]]): per side, xi, sigma (psi scale), a, b
        pi (float): the share of variance that accrues overnight
        n_replications (int): simulated samples per path
        seed (int): seed of the random number generator
        diffusion_off (tuple[str, ...]): runs simulated with jumps only; with no
            diffusion there are no jump thresholds, so only the paper's method is fitted

    Returns (pd.DataFrame): run, method, side, replication, xi, n_fitted and
    n_true_jumps, the expected number of true jumps beyond 0.6% on the path.
    """
    rng = np.random.default_rng(seed)
    rows = []
    for run, cv in paths.items():
        n_true = {
            side: float(
                ((1 - pi) * tails[side]["a"] + tails[side]["b"] * cv * CV_UNITS).sum()
            )
            for side in SIDES
        }
        diffusion = run not in diffusion_off
        methods = METHODS if diffusion else ("paper",)
        for replication in range(n_replications):
            r = simulate_returns(cv, tod, tails, pi, rng, diffusion=diffusion)
            if diffusion:
                alpha_bar = bipower_alpha_bar(r)
                tod_hat = time_of_day_factor(r, alpha_bar)
                alpha, _ = jump_thresholds(r, tod_hat, alpha_bar)
            for method in methods:
                threshold = alpha if method == "jump_conditioned" else None
                for side in SIDES:
                    xi, n = fit_tail(r, side, alpha=threshold)
                    rows.append((run, method, side, replication, xi, n, n_true[side]))
    columns = ["run", "method", "side", "replication", "xi", "n_fitted", "n_true_jumps"]
    return pd.DataFrame(rows, columns=columns)


def volatility_paths(daily: pd.DataFrame) -> dict[str, np.ndarray]:
    """
    The two volatility paths of the simulation, from our daily CV.

    Inputs:
        daily (pd.DataFrame): the P panel's daily table, in the P estimation window

    Returns (dict[str, np.ndarray]): "calm" (the days through June 2007, tiled to
    about CALM_DAYS days) and "our_path" (every day), daily CV in decimal.
    """
    cv = daily.sort_values("date")
    calm = cv.loc[cv["date"] <= CALM_END, "cv"].to_numpy()
    n_tiles = int(np.ceil(CALM_DAYS / len(calm)))
    return {"calm": np.tile(calm, n_tiles), "our_path": cv["cv"].to_numpy()}


if __name__ == "__main__":
    from realized_measures import (
        P_ESTIMATION_END_DATE,
        P_ESTIMATION_START_DATE,
        in_window,
        load_p_panel,
    )

    panel = load_p_panel()
    daily = panel.daily[
        in_window(
            panel.daily["date"],
            pd.Timestamp(P_ESTIMATION_START_DATE),
            pd.Timestamp(P_ESTIMATION_END_DATE),
        )
    ]
    paths = volatility_paths(daily)
    # Added after the first run: the calm path with jumps only separates the
    # small-sample bias of the fit from the blur that diffusion adds to the jumps.
    paths["calm_no_diffusion"] = paths["calm"]
    results = run_simulation(
        paths,
        tod=panel.tod.sort_values("bar")["tod"].to_numpy(),
        tails=PAPER_TAILS,
        pi=PAPER_PI,
        n_replications=N_REPLICATIONS,
        seed=SEED,
        diffusion_off=("calm_no_diffusion",),
    )
    results.to_parquet(SIMULATION_PATH, index=False)
    print(results.groupby(["run", "method", "side"])[["xi", "n_fitted"]].median())
