"""Jump-tail integrals under the generalized Pareto tail model (Appendix A).

Bollerslev and Todorov (2011, working paper, Appendix A) model each jump tail
of the Levy density with a generalized Pareto distribution (GPD) beyond a
truncation level ``tr``. Log jump sizes x are first mapped to a "psi scale":

    right tail:  y = psi+(x) = e^x - 1    (the percentage price rise),  tr+ > 0
    left tail:   y = psi-(x) = e^(-x)     (1 / gross return after a fall), tr- > 1

For y beyond the truncation level, the tail intensity (expected number of
jumps per year at least that large) is, by (A.2)-(A.3),

    nu_bar(y) = nu_bar(tr) * (1 + xi * (y - tr) / sigma) ** (-1 / xi),

with tail shape ``xi`` (larger = fatter tail), scale ``sigma`` (in psi units)
and level nu_bar(tr). Under Q the level is averaged over time, so the paper's
third parameter is ``rate`` = alpha * nu_bar(tr): the average annualized rate
of jumps beyond the truncation level (Table 7, and the +-7.5% rows of Table 1).

The option-implied tail measures (2.4)-(2.5) then have the closed-form
expectations used in the exactly identified GMM for Table 7 (page 39):

    E[RT^Q(k)] = rate * sigma / (1 - xi) * (1 + xi / sigma * (e^k - 1 - tr+)) ** (1 - 1/xi)
    E[LT^Q(k)] = rate * xi / (xi + 1) * e^(k (1 + 1/xi)) * (xi / sigma) ** (-1/xi)
                 * 2F1(1 + 1/xi, 1/xi; 2 + 1/xi; (tr- xi/sigma - 1) / (e^(-k) xi/sigma))

where k = ln(K / F) and 2F1 is the Gauss hypergeometric function. The right
tail needs 0 < tr+ <= e^k - 1 and the left tail 1 < tr- <= e^(-k): the
option must be at least as far out of the money as the truncation level.

``tail_integral`` computes the general integral of any function of the jump
size against the GPD tail by numerical quadrature. The tests use it to check
the closed forms, and it also gives the other Appendix A integrals (e.g. the
x^2 terms behind Table 2) without writing out every closed form.

Inputs: ``call_tail_integral``, ``put_tail_integral`` and
``expected_tail_measure`` take moneyness as K / F (e.g. 0.9); ``tail_integral``
takes the log jump size k = ln(K / F) (e.g. np.log(0.9)); ``psi`` and
``jump_rate`` take a percentage move (0.10 = a 10% rise or fall); and
``gpd_survival`` takes a value y on the psi scale. All of them require
0 < xi < 1 (a positive tail index with a finite mean, as in Table 7).
"""

import numpy as np
from scipy import integrate, special

## Paper constants (Appendix A.2, page 39)
# Truncation levels: the closest-to-the-money options used, K/F = 0.925 and 1.075.
LEFT_TRUNCATION = 1 / (1 - 0.075)  # tr- on the psi- scale: a fall of 7.5% or more
RIGHT_TRUNCATION = 0.075  # tr+ on the psi+ scale: a rise of 7.5% or more
# Moneyness levels K/F of the three moments used for each tail.
LEFT_MONEYNESS = (0.9250, 0.9125, 0.9000)
RIGHT_MONEYNESS = (1.0750, 1.0875, 1.1000)
TRUNCATION = {"left": LEFT_TRUNCATION, "right": RIGHT_TRUNCATION}
MONEYNESS = {"left": LEFT_MONEYNESS, "right": RIGHT_MONEYNESS}


def _check_shape(xi, sigma):
    if not 0 < xi < 1:
        raise ValueError(f"tail shape xi must be in (0, 1), got {xi}")
    if not sigma > 0:
        raise ValueError(f"tail scale sigma must be positive, got {sigma}")


def gpd_survival(y, tr, xi, sigma):
    """Share of the jumps beyond ``tr`` that are also beyond ``y``: nu_bar(y) / nu_bar(tr).

    This is the GPD survival function of the exceedance y - tr, equation (A.3).

    >>> round(float(gpd_survival(0.075, 0.075, 0.1, 0.02)), 6)  # at the truncation level
    1.0
    >>> round(float(gpd_survival(0.10, 0.075, 0.0793, 0.0238)), 4)
    0.3646
    """
    _check_shape(xi, sigma)
    y = np.asarray(y, dtype=float)
    if np.any(y < tr):
        raise ValueError("y must be at or beyond the truncation level tr")
    return (1 + xi * (y - tr) / sigma) ** (-1 / xi)


def psi(move, side):
    """Map a percentage price move (0.10 = 10%) to the psi scale of its tail.

    A rise of 10% is y = 0.10 on the right tail; a fall of 10% is
    y = 1 / (1 - 0.10) on the left tail.

    >>> psi(0.075, "right"), round(psi(0.075, "left"), 6)
    (0.075, 1.081081)
    """
    if side == "right":
        return move
    if side == "left":
        return 1 / (1 - move)
    raise ValueError(f"side must be 'left' or 'right', got {side!r}")


def jump_rate(move, side, rate, xi, sigma, tr=None):
    """Annualized rate of jumps larger than ``move`` (e.g. 0.10) in the given tail.

    With Table 7's estimates this reproduces the Q column of Table 1, e.g. the
    rate of falls larger than 10%:

    >>> round(float(jump_rate(0.10, "left", 0.9888, 0.2581, 0.0497)), 4)
    0.564
    """
    tr = TRUNCATION[side] if tr is None else tr
    return rate * gpd_survival(psi(move, side), tr, xi, sigma)


def call_tail_integral(moneyness, xi, sigma, tr=RIGHT_TRUNCATION):
    """Integral of (e^x - K/F)^+ against the right-tail Levy density, per unit nu_bar(tr+).

    Closed form from Appendix A (page 35). Requires K/F - 1 >= tr.

    >>> round(float(call_tail_integral(1.075, 0.0793, 0.0238)), 6)  # = sigma / (1 - xi)
    0.02585
    """
    _check_shape(xi, sigma)
    excess = np.asarray(moneyness, dtype=float) - 1 - tr
    if np.any(excess < -1e-12):
        raise ValueError("call moneyness must satisfy K/F - 1 >= tr+")
    excess = np.maximum(excess, 0.0)
    return sigma / (1 - xi) * (1 + xi * excess / sigma) ** (1 - 1 / xi)


def put_tail_integral(moneyness, xi, sigma, tr=LEFT_TRUNCATION):
    """Integral of (K/F - e^x)^+ against the left-tail Levy density, per unit nu_bar(tr-).

    Closed form from Appendix A (pages 35 and 39), with the Gauss hypergeometric
    function 2F1. Requires 1 < tr <= F/K. Writing e^k = K/F, the argument of 2F1
    simplifies to (tr - sigma/xi) * K/F, which is always below 1.

    >>> round(float(put_tail_integral(0.9, 0.2581, 0.0497)), 6)
    0.030413
    """
    _check_shape(xi, sigma)
    m = np.asarray(moneyness, dtype=float)
    if not tr > 1:
        raise ValueError("left truncation level tr- must exceed 1")
    if np.any(1 / m < tr - 1e-12):
        raise ValueError("put moneyness must satisfy F/K >= tr-")
    a = 1 / xi
    z = (tr - sigma / xi) * m
    log_prefactor = np.log(xi / (xi + 1)) + (1 + a) * np.log(m) - a * np.log(xi / sigma)
    return np.exp(log_prefactor) * special.hyp2f1(1 + a, a, 2 + a, z)


def expected_tail_measure(moneyness, side, rate, xi, sigma, tr=None):
    """Model-implied E[RT^Q(k)] (side='right') or E[LT^Q(k)] (side='left'), page 39.

    ``rate`` is alpha * nu_bar(tr), the third parameter of Table 7.

    >>> round(float(expected_tail_measure(1.1, "right", 0.5551, 0.0793, 0.0238)), 6)
    0.005668
    """
    tr = TRUNCATION[side] if tr is None else tr
    if side == "right":
        return rate * call_tail_integral(moneyness, xi, sigma, tr)
    if side == "left":
        return rate * put_tail_integral(moneyness, xi, sigma, tr)
    raise ValueError(f"side must be 'left' or 'right', got {side!r}")


def _minus_log(y):
    return -np.log(y)


def tail_integral(func, side, k, xi, sigma, tr=None):
    """Integral of func(x) over the jumps beyond log-size k, per unit nu_bar(tr), by quadrature.

    ``func`` takes the log jump size x. The region is x > k for the right tail
    and x < k for the left tail, and must lie inside the GPD part of the tail
    (e^k - 1 >= tr+, or e^(-k) >= tr-). The integral is taken on the psi
    scale against the GPD density (1/sigma) (1 + xi (y - tr)/sigma)^(-1/xi - 1).

    For example, the integral of (e^x - K/F)^+ matches the closed form:

    >>> k = np.log(1.1)
    >>> num = tail_integral(lambda x: np.exp(x) - 1.1, "right", k, 0.0793, 0.0238)
    >>> bool(np.isclose(num, call_tail_integral(1.1, 0.0793, 0.0238), rtol=1e-8))
    True
    """
    _check_shape(xi, sigma)
    tr = TRUNCATION[side] if tr is None else tr
    if side == "right":
        start = np.expm1(k)
        to_log_jump = np.log1p  # y = e^x - 1  ->  x = log(1 + y)
    elif side == "left":
        start = np.exp(-k)
        to_log_jump = _minus_log  # y = e^(-x)  ->  x = -log(y)
    else:
        raise ValueError(f"side must be 'left' or 'right', got {side!r}")
    if start < tr - 1e-12:
        raise ValueError("the integration region must lie beyond the truncation level")
    start = max(start, tr)

    def integrand(y):
        density = (1 + xi * (y - tr) / sigma) ** (-1 / xi - 1) / sigma
        return func(to_log_jump(y)) * density

    value, _ = integrate.quad(
        integrand, start, np.inf, epsabs=0, epsrel=1e-11, limit=500
    )
    return value
