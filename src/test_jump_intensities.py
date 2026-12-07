"""Unit tests for Table 1's jump intensities (jump_intensities.py).

Small synthetic inputs with known answers, so they need no WRDS data and run
in GitHub Actions on every push. (That Table 7's printed estimates reproduce
Table 1's printed Q column is checked in test_tail_integrals.py; the
validation code has its own tests in test_tail_extrapolation.py.)
"""

import numpy as np
import pandas as pd
import pytest

from estimate_q_tails import estimate_q_tail_parameters
from jump_intensities import (
    JUMP_SIZES,
    TailFit,
    intensity_gradient,
    q_tail_fits,
    table1,
)
from tail_integrals import TRUNCATION, jump_rate
from test_q_tails import TABLE_7, synthetic_panel

# Table 6's P tails (shape, scale and truncation; the rate is made up).
P_LIKE = {
    "left": (0.3865, 0.001709, 0.9, np.exp(0.006)),
    "right": (0.4361, 0.001740, 1.2, np.exp(0.006) - 1),
}


def tail_fit(side, xi, sigma, rate, tr=None, cov=None):
    tr = TRUNCATION[side] if tr is None else tr
    cov = np.diag([0.02, 0.002, 0.05]) ** 2 if cov is None else cov
    return TailFit(side, xi, sigma, rate, tr, cov)


FITS = [
    tail_fit("left", *TABLE_7["left"]),
    tail_fit("right", *TABLE_7["right"]),
    tail_fit("left", *P_LIKE["left"]),
    tail_fit("right", *P_LIKE["right"]),
]


## Intensities and their standard errors


@pytest.mark.parametrize("fit", FITS, ids=lambda f: f"{f.side}-tr{f.tr:.3f}")
def test_gradient_matches_finite_differences(fit):
    theta = np.array([fit.xi, fit.sigma, fit.rate])
    for move in (*JUMP_SIZES, 0.3):
        numeric = np.empty(3)
        for i in range(3):
            step = 1e-6 * theta[i]
            up, down = theta.copy(), theta.copy()
            up[i] += step
            down[i] -= step
            args = (move, fit.side)
            numeric[i] = (
                jump_rate(*args, up[2], up[0], up[1], fit.tr)
                - jump_rate(*args, down[2], down[0], down[1], fit.tr)
            ) / (2 * step)
        assert intensity_gradient(move, fit) == pytest.approx(numeric, rel=1e-6)


def test_q_tail_fits_agree_with_table_7():
    """Table 1 refits Table 7 with the same window, lags and parameter order.

    So the estimates, the standard errors and the +-7.5% rows all agree with Table 7's.
    """
    rng = np.random.default_rng(4)
    dates = pd.bdate_range("2000-01-03", periods=300)
    measures = pd.concat(
        [synthetic_panel(TABLE_7[s], s, dates, rng) for s in ("left", "right")],
        ignore_index=True,
    )
    fits = q_tail_fits(measures, lags=5)
    table7 = estimate_q_tail_parameters(measures, lags=5).set_index(
        ["side", "parameter"]
    )
    for side, fit in fits.items():
        se = np.sqrt(np.diag(fit.cov))
        for i, name in enumerate(("xi", "sigma", "rate")):
            assert getattr(fit, name) == table7.loc[(side, name), "estimate"]
            assert se[i] == pytest.approx(table7.loc[(side, name), "std_error"])
    rows = table1({"Q": fits}).set_index(["measure", "side", "move"])
    for side in ("left", "right"):
        assert rows.loc[("Q", side, 0.075), "intensity"] == pytest.approx(
            table7.loc[(side, "rate"), "estimate"]
        )
        assert rows.loc[("Q", side, 0.075), "std_error"] == pytest.approx(
            table7.loc[(side, "rate"), "std_error"]
        )


