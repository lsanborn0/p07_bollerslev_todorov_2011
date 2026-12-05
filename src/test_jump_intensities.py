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
    jump_intensities,
    plot_jump_intensities_html,
    q_tail_fits,
    table1,
    tail_fits_from_frame,
    tail_fits_to_frame,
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


@pytest.mark.parametrize("side", ["left", "right"])
def test_truncation_level_row_is_the_rate(side):
    """Under Q, tr is the 7.5% move: its intensity and s.e. are the rate's."""
    fit = tail_fit(side, *TABLE_7[side])
    row = jump_intensities(fit, [0.075]).iloc[0]
    assert row["intensity"] == pytest.approx(fit.rate, rel=1e-12)
    assert row["std_error"] == pytest.approx(np.sqrt(fit.cov[2, 2]), rel=1e-12)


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


def test_table1_rows_and_missing_p_column():
    fits = {"Q": {s: tail_fit(s, *TABLE_7[s]) for s in ("left", "right")}}
    table = table1(fits)
    assert len(table) == 12
    assert table["measure"].tolist() == ["Q"] * 6 + ["P"] * 6
    assert table["jump_size"].tolist()[:6] == [
        "> 7.5%",
        "> 10%",
        "> 20%",
        "< -7.5%",
        "< -10%",
        "< -20%",
    ]
    assert table.loc[table["measure"] == "Q", "intensity"].notna().all()
    assert table.loc[table["measure"] == "P", "intensity"].isna().all()
    assert table.loc[table["measure"] == "P", "paper"].tolist() == [
        0.0098,
        0.0050,
        0.0010,
        0.0036,
        0.0017,
        0.0002,
    ]


def test_html_chart_shows_ours_and_the_papers_under_q_and_p():
    """The site's chart: in each panel, ours and the paper's under Q and P, on a log axis."""
    fits = {"Q": {s: tail_fit(s, *TABLE_7[s]) for s in ("left", "right")}}
    fig = plot_jump_intensities_html(table1(fits))
    assert len(fig.data) == 8  # 2 panels x 2 measures x (ours, paper)
    assert {trace.name for trace in fig.data} == {
        "Ours, under Q",
        "Paper, under Q (Table 1)",
        "Ours, under P",
        "Paper, under P (Table 1)",
    }
    assert fig.layout.yaxis.type == "log"


def test_tail_fit_file_format_round_trip():
    """The format in which step 5 should save the P tail fit."""
    fits = {side: tail_fit(side, *P_LIKE[side]) for side in ("left", "right")}
    frame = tail_fits_to_frame(fits)
    assert list(frame.columns) == [
        "side",
        "parameter",
        "estimate",
        "tr",
        "cov_xi",
        "cov_sigma",
        "cov_rate",
    ]
    back = tail_fits_from_frame(frame)
    for side, fit in fits.items():
        for name in ("xi", "sigma", "rate", "tr"):
            assert getattr(back[side], name) == getattr(fit, name)
        assert np.array_equal(back[side].cov, fit.cov)
