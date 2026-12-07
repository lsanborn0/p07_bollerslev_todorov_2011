"""Monte Carlo check of the risk-neutral tail estimator (Table V of the paper).

Bollerslev and Todorov (2011), Section VI.C, simulate option prices from four
models in which the true risk-neutral jump tails are known, apply the estimator
of Section II.A to those prices, and compare the estimates with the truth. No
market data is used here.

The tail measures (Eqs. 17-18), with k = ln(K / F):

    LT(k) ~= P(K) / (tau F)   (puts, K = 0.9 F)
    RT(k) ~= C(K) / (tau F)   (calls, K = 1.1 F)

where tau = T - t is the time to maturity, F is the forward price, and P(K), C(K)
are the undiscounted prices of a put and a call with strike K. These are the
*estimates*: they are computed from option prices, which contain some diffusive
volatility as well as jumps, so they are biased when tau > 0.

The "true" values are what the estimates converge to as tau -> 0, when only a
jump can move the price far enough to reach the strike:

    LT_true = E[ (1 / tau) * int_t^T  int (e^k - e^x)^+ nu_s(dx) ds ]

and the same with (e^x - e^k)^+ for RT. Here nu_s(dx) is the risk-neutral jump
intensity (the rate at which jumps of size dx arrive at time s) and the integrand
is the payoff of the option if a jump of size x occurs. In words: the true tail
measure is the average rate of jumps, weighted by how far each jump takes the
price past the strike. It depends only on the jump measure, not on the diffusion.
In Models B-D the intensity is proportional to the variance, so the true value is
the expected variance times a fixed integral over jump sizes.

Models (Eqs. 34-36; parameters are the paper's):
  A  Merton: constant volatility 14%, Poisson jumps, normal log sizes.
  B  Square-root variance, normal jumps, jump intensity proportional to variance.
  C  As B, with tempered-stable jump sizes, alpha = 0.
  D  As B, with tempered-stable jump sizes, alpha = 0.5.
Variance follows d(sigma^2) = kappa (theta - sigma^2) dt + eta sigma dW. The
day-to-day variance path is simulated under P; option prices use the Q
parameters (kappa_q, theta_q and the Q jump measure).

Conventions and assumptions (the paper does not state all of these):
  * Time is trading time: the maturity and the divisor in Eqs. 17-18 are both
    tau = 15/252. With this, Model A reproduces the paper's medians 0.0496 and
    0.0238 exactly; mixing calendar-time pricing with business-time division does
    not.
  * The true value of B-D uses E_P[sigma^2] = theta_p, which the paper defines
    as the P mean of sigma^2 (footnote 32). As tau -> 0 the Q expectation of
    sigma_s^2 tends to sigma_t^2, whose average over days is theta_p. The jump
    measure is the Q one.
  * The two Brownian motions (price and variance) are independent. The paper
    states no correlation.
  * Strikes: a fine grid of K/F in steps of 0.0125 that contains 0.9 and 1.1
    exactly, so interpolation of implied volatility is exact at those strikes.
  * Our choice: the paper does not describe how it computed the option prices
    (its acknowledgments thank Nicola Fusari for the "option pricing codes" used
    in the simulations). We use Fourier inversion (Lewis, 2001) of the characteristic
    function exp(A(tau) + B(tau) sigma^2), which exists in closed form for B-D
    because the jump intensity is linear in the variance. The test file checks the
    prices against the Merton closed form, a numerical ODE solution and a
    brute-force simulation.
  * The same seed (32800) drives the variance path of every model.

Output: ``_output/table5.csv`` and ``_output/table5.tex``. Run
``python table5_monte_carlo.py``.
"""

from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import integrate, special, stats

from risk_neutral_measures import (
    black_forward_price,
    implied_vol_from_forward_price,
    interpolate_iv,
)
from settings import config

OUTPUT_DIR = Path(config("OUTPUT_DIR"))

SEED = 32800
N_DAYS = 5000
DAY = 1 / 252  # one trading day, in years
TAU = 15 / 252  # time to maturity, and the divisor in Eqs. 17-18
LEFT_MONEYNESS = 0.9
RIGHT_MONEYNESS = 1.1
# Fine strike grid of K/F containing 0.9 and 1.1 exactly (puts below 1, calls above).
PUT_GRID = np.round(0.8 + 0.0125 * np.arange(16), 4)  # 0.8000 ... 0.9875
CALL_GRID = np.round(1.0125 + 0.0125 * np.arange(16), 4)  # 1.0125 ... 1.2000

# Table V as printed in the paper (T - t = 15 days, k = 0.9 and 1.1, 5,000 days).
PAPER_TABLE_V = pd.DataFrame(
    {
        "lt_true": [0.0484, 0.0418, 0.0407, 0.0380],
        "lt_median": [0.0496, 0.0437, 0.0406, 0.0408],
        "lt_mad": [np.nan, 0.0072, 0.0056, 0.0070],
        "rt_true": [0.0201, 0.0173, 0.0112, 0.0101],
        "rt_median": [0.0238, 0.0205, 0.0128, 0.0139],
        "rt_mad": [np.nan, 0.0039, 0.0021, 0.0032],
    },
    index=pd.Index(["A", "B", "C", "D"], name="model"),
)

########################################################
## Jump measures (per unit of variance, or per year in Model A)
########################################################


@dataclass(frozen=True)
class NormalJumps:
    """Compound Poisson jumps with normal log sizes: nu(x) = intensity * N(x; mean, sd^2)."""

    intensity: float
    mean: float
    sd: float

    def density(self, x):
        """The jump intensity nu(x) at log jump size ``x`` (a normal density times the intensity)."""
        return self.intensity * stats.norm.pdf(x, self.mean, self.sd)

    def psi(self, u):
        """int (e^{iux} - 1) nu(x) dx, for complex u."""
        u = np.asarray(u, dtype=complex)
        return self.intensity * (
            np.exp(1j * u * self.mean - 0.5 * self.sd**2 * u**2) - 1
        )

    @property
    def kbar(self):
        """int (e^x - 1) nu(x) dx, the compensator of the jump part of the price."""
        return float(self.psi(-1j).real)


@dataclass(frozen=True)
class TemperedStableJumps:
    """nu(x) = (c_minus e^{-m|x|} 1{x<0} + c_plus e^{-n x} 1{x>0}) / |x|^{alpha+1}."""

    c_minus: float
    c_plus: float
    m: float
    n: float
    alpha: float

    def density(self, x):
        """The jump intensity nu(x) at log jump size ``x``, with separate rates for falls and rises."""
        x = np.asarray(x, dtype=float)
        # exp(-rate * |x|) with the sign folded in avoids overflow in the unused branch.
        side = np.where(
            x < 0,
            self.c_minus * np.exp(-self.m * np.abs(x)),
            self.c_plus * np.exp(-self.n * np.abs(x)),
        )
        return side / np.abs(x) ** (self.alpha + 1)

    def _half(self, c, rate, s):
        """int_0^inf (e^{s x} - 1) c e^{-rate x} x^{-alpha-1} dx, for Re(rate - s) > 0."""
        s = np.asarray(s, dtype=complex)
        if self.alpha == 0:
            return -c * np.log(1 - s / rate)
        gamma = special.gamma(-self.alpha)
        return c * gamma * ((rate - s) ** self.alpha - rate**self.alpha)

    def psi(self, u):
        """int (e^{iux} - 1) nu(x) dx, for complex u: the rise and fall halves added."""
        u = np.asarray(u, dtype=complex)
        return self._half(self.c_plus, self.n, 1j * u) + self._half(
            self.c_minus, self.m, -1j * u
        )

    @property
    def kbar(self):
        """int (e^x - 1) nu(x) dx, the compensator of the jump part of the price."""
        return float(self.psi(-1j).real)


@dataclass(frozen=True)
class Model:
    """One of the paper's four simulation models (A-D) and its parameters.

    ``jumps`` is the risk-neutral jump measure (per unit of variance for B-D);
    ``sigma`` is Model A's constant volatility; ``kappa``, ``theta`` and ``eta`` are the
    square-root variance parameters under P (``_p``) and Q (``_q``) for B-D.
    """

    name: str
    jumps: object
    stochastic_vol: bool
    sigma: float = 0.0  # constant volatility (Model A)
    kappa_p: float = 0.0
    theta_p: float = 0.0
    kappa_q: float = 0.0
    theta_q: float = 0.0
    eta: float = 0.0

    @property
    def driver_mean(self):
        """E_P of the process that scales the jump intensity (1 for Model A)."""
        return self.theta_p if self.stochastic_vol else 1.0


def _make_models():
    """The four models with the paper's parameters (Eqs. 34-36), keyed by letter."""
    theta_p, theta_q = 0.13**2, 0.14**2
    sv = {
        "kappa_p": 5.04,
        "theta_p": theta_p,
        "kappa_q": 4.3457,
        "theta_q": theta_q,
        "eta": 0.1,
    }
    return {
        "A": Model("A", NormalJumps(2.0, -0.05, 0.13), False, sigma=0.14),
        "B": Model("B", NormalJumps(2 / theta_q, -0.05, 0.13), True, **sv),
        "C": Model(
            "C",
            TemperedStableJumps(0.36 / theta_p, 0.36 / theta_p, 3.0, 8.1313, 0.0),
            True,
            **sv,
        ),
        "D": Model(
            "D",
            TemperedStableJumps(0.2053 / theta_p, 0.2053 / theta_p, 3.0, 9.1990, 0.5),
            True,
            **sv,
        ),
    }


MODELS = _make_models()

########################################################
## True tail measures
########################################################


def true_tail_measures(model, left=LEFT_MONEYNESS, right=RIGHT_MONEYNESS):
    """(LT, RT): the small-tau limits, E[driver] * int (e^k - e^x)^+ nu(x) dx."""
    kl, kr = np.log(left), np.log(right)
    lt, _ = integrate.quad(
        lambda x: (left - np.exp(x)) * model.jumps.density(x), -np.inf, kl
    )
    # The integrand decays like e^{-(n-1)x}; 60 is far past any visible mass.
    rt, _ = integrate.quad(
        lambda x: (np.exp(x) - right) * model.jumps.density(x), kr, 60.0
    )
    return model.driver_mean * lt, model.driver_mean * rt


########################################################
## Option prices
########################################################


def merton_forward_price(strike, tau, cp_flag, model=MODELS["A"], terms=80):
    """Closed-form Merton price of an undiscounted option on a forward of 1."""
    jumps = model.jumps
    kappa = np.exp(jumps.mean + 0.5 * jumps.sd**2) - 1
    strike = np.atleast_1d(np.asarray(strike, dtype=float))
    total = np.zeros_like(strike)
    for n in range(terms):
        weight = stats.poisson.pmf(n, jumps.intensity * tau)
        forward_n = np.exp(
            n * jumps.mean + 0.5 * n * jumps.sd**2 - kappa * jumps.intensity * tau
        )
        vol = np.sqrt((model.sigma**2 * tau + n * jumps.sd**2) / tau)
        total += weight * black_forward_price(forward_n, strike, vol, tau, cp_flag)
    return total


def log_forward_cf(model, u, v0, tau):
    """E_Q exp(i u ln(F_T / F_0)) for complex u, given the current variance v0.

    Models B-D are affine: exp(A + B v0). Model A has constant variance.
    """
    u = np.asarray(u, dtype=complex)
    jumps = model.jumps
    kbar = jumps.kbar
    if not model.stochastic_vol:
        exponent = (
            -1j * u * (0.5 * model.sigma**2 + kbar)
            - 0.5 * model.sigma**2 * u**2
            + jumps.psi(u)
        )
        return np.exp(tau * exponent)
    kappa, theta, eta = model.kappa_q, model.theta_q, model.eta
    c = -1j * u * (0.5 + kbar) - 0.5 * u**2 + jumps.psi(u)
    gam = np.sqrt(kappa**2 - 2 * eta**2 * c)
    g = (kappa - gam) / (kappa + gam)
    decay = np.exp(-gam * tau)
    b = (kappa - gam) / eta**2 * (1 - decay) / (1 - g * decay)
    a = (
        kappa
        * theta
        * (
            (kappa - gam) / eta**2 * tau
            - 2 / eta**2 * np.log((1 - g * decay) / (1 - g))
        )
    )
    return np.exp(a + b * np.asarray(v0))  # v0 of shape (days, 1) broadcasts against u


def _quadrature(tau=TAU, order=64):
    """Composite Gauss-Legendre nodes and weights on [0, upper].

    The integrand decays like exp(-sigma^2 tau u^2 / 2), so the upper limit grows as
    tau shrinks; panels are 10 wide.
    """
    upper = 500.0 * max(1.0, np.sqrt(TAU / tau))
    panels = round(upper / 10)
    x, w = np.polynomial.legendre.leggauss(order)
    edges = np.linspace(0, upper, panels + 1)
    half = np.diff(edges) / 2
    mid = (edges[:-1] + edges[1:]) / 2
    nodes = (mid[:, None] + half[:, None] * x[None, :]).ravel()
    weights = (half[:, None] * w[None, :]).ravel()
    return nodes, weights


def fourier_call_prices(model, moneyness, v0, tau=TAU, chunk=500):
    """Undiscounted call prices on a forward of 1 at strikes ``moneyness``, per variance in ``v0``.

    Lewis (2001): C = 1 - sqrt(K)/pi * int_0^inf Re[e^{iu ln(1/K)} phi(u - i/2)] / (u^2 + 1/4) du.
    Returns an array of shape (len(v0), len(moneyness)).
    """
    k = np.asarray(moneyness, dtype=float)
    nodes, weights = _quadrature(tau)
    phase = np.exp(1j * np.outer(nodes, -np.log(k)))  # (nodes, strikes)
    scale = weights / (nodes**2 + 0.25)
    v0 = np.atleast_1d(np.asarray(v0, dtype=float))
    out = np.empty((len(v0), len(k)))
    for start in range(0, len(v0), chunk):
        part = v0[start : start + chunk]
        if model.stochastic_vol:
            cf = log_forward_cf(model, nodes - 0.5j, part[:, None], tau)
        else:
            cf = np.broadcast_to(
                log_forward_cf(model, nodes - 0.5j, 0.0, tau), (len(part), len(nodes))
            )
        integral = ((cf * scale) @ phase).real
        out[start : start + chunk] = 1 - np.sqrt(k) / np.pi * integral
    return out


def otm_forward_prices(model, v0, tau=TAU):
    """OTM prices on the strike grids: puts at PUT_GRID, calls at CALL_GRID (shape days x strikes)."""
    strikes = np.concatenate([PUT_GRID, CALL_GRID])
    calls = fourier_call_prices(model, strikes, v0, tau)
    puts = calls[:, : len(PUT_GRID)] - 1 + PUT_GRID  # parity on a forward of 1
    return puts, calls[:, len(PUT_GRID) :]


########################################################
## Variance path and the estimator
########################################################


def simulate_variance(model, n_days=N_DAYS, seed=SEED):
    """Daily variance path under P: exact square-root transitions from a stationary start."""
    kappa, theta, eta = model.kappa_p, model.theta_p, model.eta
    rng = np.random.default_rng(seed)
    v = np.empty(n_days)
    v[0] = rng.gamma(2 * kappa * theta / eta**2, eta**2 / (2 * kappa))
    c = eta**2 * (1 - np.exp(-kappa * DAY)) / (4 * kappa)
    df = 4 * kappa * theta / eta**2
    for t in range(1, n_days):
        v[t] = c * rng.noncentral_chisquare(df, v[t - 1] * np.exp(-kappa * DAY) / c)
    return v


def estimate_tail_measures(puts, calls, tau=TAU):
    """Paper's estimator on forward prices of a forward of 1: implied vols, interpolate, reprice.

    ``puts`` and ``calls`` have shape (days, strikes) on PUT_GRID and CALL_GRID.
    """

    def one_side(prices, grid, target, cp_flag):
        days = prices.shape[0]
        strikes = np.tile(grid, days)
        iv = implied_vol_from_forward_price(1.0, strikes, prices.ravel(), tau, cp_flag)
        iv = iv.reshape(days, -1)
        sigma = np.array(
            [
                interpolate_iv(grid[np.isfinite(r)], r[np.isfinite(r)], target)
                for r in iv
            ]
        )
        return black_forward_price(1.0, target, sigma, tau, cp_flag) / tau

    lt = one_side(puts, PUT_GRID, LEFT_MONEYNESS, "P")
    rt = one_side(calls, CALL_GRID, RIGHT_MONEYNESS, "C")
    return lt, rt


def simulate_model(model, n_days=N_DAYS, seed=SEED):
    """Daily estimates (lt, rt) and the variance path for one model."""
    if model.stochastic_vol:
        v0 = simulate_variance(model, n_days, seed)
    else:
        v0 = np.full(n_days, model.sigma**2)
    if model.stochastic_vol:
        puts, calls = otm_forward_prices(model, v0)
    else:  # one day's prices repeated; Model A has no randomness
        puts, calls = otm_forward_prices(model, v0[:1])
        puts, calls = np.repeat(puts, n_days, 0), np.repeat(calls, n_days, 0)
    lt, rt = estimate_tail_measures(puts, calls)
    return pd.DataFrame({"variance": v0, "lt": lt, "rt": rt})


def mad(x):
    """Median absolute deviation about the median."""
    x = np.asarray(x)
    return float(np.median(np.abs(x - np.median(x))))


def table5(n_days=N_DAYS, seed=SEED):
    """Table V: for each model, the true LT and RT and the median and MAD of the estimates.

    The MAD is left missing for Model A, whose estimates do not vary from day to day.
    Returns (pd.DataFrame): one row per model, indexed by ``model``.
    """
    rows = {}
    for name, model in MODELS.items():
        est = simulate_model(model, n_days, seed)
        lt_true, rt_true = true_tail_measures(model)
        rows[name] = {
            "lt_true": lt_true,
            "lt_median": est["lt"].median(),
            "lt_mad": np.nan if not model.stochastic_vol else mad(est["lt"]),
            "rt_true": rt_true,
            "rt_median": est["rt"].median(),
            "rt_mad": np.nan if not model.stochastic_vol else mad(est["rt"]),
        }
    return pd.DataFrame.from_dict(rows, orient="index").rename_axis("model")


MODEL_A_NOTE = (
    "Model A has constant variance, so every day's estimate is identical and "
    "its MAD is exactly zero (paper, footnote 48)."
)


def to_latex(table):
    """The ``table5`` output as a LaTeX tabular (four decimals, a footnote on Model A's MAD)."""

    def fmt(x):
        return "--" if pd.isna(x) else f"{x:.4f}"

    lines = [
        r"\begin{tabular}{lcccccc}",
        r"\hline",
        r" & \multicolumn{3}{c}{$LT^{\mathbb{Q}}_t$} & \multicolumn{3}{c}{$RT^{\mathbb{Q}}_t$} \\",
        r"Model & True & Median & MAD & True & Median & MAD \\",
        r"\hline",
    ]
    for name, r in table.iterrows():
        cells = [r.lt_true, r.lt_median, r.lt_mad, r.rt_true, r.rt_median, r.rt_mad]
        lines.append(f"Model {name} & " + " & ".join(fmt(c) for c in cells) + r" \\")
    lines += [
        r"\hline",
        rf"\multicolumn{{7}}{{l}}{{\footnotesize {MODEL_A_NOTE}}} \\",
        r"\end{tabular}",
    ]
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    result = table5()
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    result.to_csv(OUTPUT_DIR / "table5.csv", float_format="%.6f")
    (OUTPUT_DIR / "table5.tex").write_text(to_latex(result))
    print(result.round(4).to_string())
    print("\nPaper:")
    print(PAPER_TABLE_V.round(4).to_string())
