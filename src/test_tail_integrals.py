"""Unit tests for tail_integrals.py, the jump-tail integrals of Appendix A.

They need no data, so they run in GitHub Actions on every push.

1. The closed forms for E[RT^Q(k)] and E[LT^Q(k)] (page 39), including the
   hypergeometric one for the left tail, agree with direct numerical
   integration of the option payoff against the generalized Pareto tail.
2. Table 7's estimates reproduce the Q column of the paper's own Table 1. That
   confirms our reading of the parameters (psi scales, truncation levels,
   annualized units) independently of any data.
3. Inputs outside the region where the tail model applies are rejected.
"""

import numpy as np
import pytest

from tail_integrals import (
    LEFT_MONEYNESS,
    RIGHT_MONEYNESS,
    call_tail_integral,
    jump_rate,
    put_tail_integral,
    tail_integral,
)

# Shapes and scales around and well beyond Table 7's estimates.
GRID = [
    (xi, sigma)
    for xi in (0.03, 0.0793, 0.2581, 0.5, 0.9)
    for sigma in (0.005, 0.0238, 0.0497, 0.2)
]


@pytest.mark.parametrize("xi,sigma", GRID)
def test_call_closed_form_matches_quadrature(xi, sigma):
    for m in RIGHT_MONEYNESS + (1.2, 1.5):
        numeric = tail_integral(
            lambda x, m=m: np.exp(x) - m, "right", np.log(m), xi, sigma
        )
        assert call_tail_integral(m, xi, sigma) == pytest.approx(numeric, rel=1e-8)


@pytest.mark.parametrize("xi,sigma", GRID)
def test_put_closed_form_matches_quadrature(xi, sigma):
    for m in LEFT_MONEYNESS + (0.8, 0.5):
        numeric = tail_integral(
            lambda x, m=m: m - np.exp(x), "left", np.log(m), xi, sigma
        )
        assert put_tail_integral(m, xi, sigma) == pytest.approx(numeric, rel=1e-8)


## Table 7 (xi, sigma, rate) and Table 1's Q column: annual rate of jumps beyond a move
TABLE_7 = {"left": (0.2581, 0.0497, 0.9888), "right": (0.0793, 0.0238, 0.5551)}
TABLE_1_Q = {
    ("right", 0.075): 0.5551,
    ("right", 0.10): 0.2026,
    ("right", 0.20): 0.0069,
    ("left", 0.075): 0.9888,
    ("left", 0.10): 0.5640,
    ("left", 0.20): 0.0862,
}


@pytest.mark.parametrize("key", list(TABLE_1_Q), ids=lambda k: f"{k[0]}-{k[1]}")
def test_table_7_reproduces_table_1_q_column(key):
    """Table 7 is printed to 4 decimals; that rounding moves Table 1's numbers by < 0.0005."""
    side, move = key
    xi, sigma, rate = TABLE_7[side]
    assert jump_rate(move, side, rate, xi, sigma) == pytest.approx(
        TABLE_1_Q[key], abs=5e-4
    )


def test_rejects_inputs_outside_the_tail_model():
    """The GPD only describes jumps beyond the 7.5% truncation level, with a finite mean."""
    with pytest.raises(ValueError):
        call_tail_integral(1.05, 0.1, 0.02)  # a 5% move is inside tr+ = 7.5%
    with pytest.raises(ValueError):
        put_tail_integral(0.95, 0.2, 0.05)
    with pytest.raises(ValueError):
        tail_integral(lambda x: x**2, "left", np.log(0.95), 0.2, 0.05)
    with pytest.raises(ValueError):
        call_tail_integral(1.1, 1.2, 0.02)  # xi >= 1: infinite mean jump
