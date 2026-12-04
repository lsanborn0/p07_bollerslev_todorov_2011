"""Data-validation test for Table 1: do deeper out-of-the-money options agree with the fitted Q tails?

Table 7's GMM fits the generalized Pareto tails to options 7.5% to 10% out of
the money (K/F = 0.925 to 0.9 and 1.075 to 1.1). Table 1's rows for 20% moves
are therefore an extrapolation. Options further out of the money (K/F = 0.85
and 0.80 for puts, 1.15 and 1.20 for calls) are data the fit never used, so
they give an independent check of that extrapolation.

The check compares shapes, not levels. Under the paper's model (2.6) the jump
tail's level varies over time but its shape does not, so on any set of days

    mean LT(m) / mean LT(ref)  =  I(m) / I(ref),

where I is the tail integral of tail_integrals.py at the fitted (xi, sigma)
and ref is the deepest level used in the fit (K/F = 0.9 for puts, 1.1 for
calls). The observed ratio (left-hand side) uses the days in Table 7's window
(January 1996 to June 2007) whose quotes reach K/F = m; the fitted ratio
(right-hand side) comes from our Table 7 fit. Restricting to those days does
not bias the comparison under the model, because the shape does not vary with
the level. In the data it can: deep options are only quoted when they are
worth at least a tick.

The check levels and tolerances were fixed before the check was first run;
they live in validation_tolerances.py, which validate_tail_extrapolation.py
also reads. Tests skip when the WRDS-derived files are absent (e.g. in GitHub
Actions).
"""

from pathlib import Path

import pytest

from settings import config
from validation_tolerances import (  # fixed in advance; see that module
    DEEP_MONEYNESS,
    MIN_DAYS_REACHED,
    extrapolation_tolerance,
)

DATA_DIR = Path(config("DATA_DIR"))
MEASURES_PATH = DATA_DIR / "q_tail_measures.parquet"
DEEP_PATH = DATA_DIR / "q_tail_deep_measures.parquet"

CHECKS = [
    pytest.param(side, m, id=f"{side}-{m}")
    for side, levels in DEEP_MONEYNESS.items()
    for m in levels
]


def _require(path):
    if not path.exists():
        pytest.skip(
            f"{path.name} not built; run `doit validate_tail_extrapolation` with WRDS access"
        )


@pytest.fixture(scope="module")
def check():
    _require(MEASURES_PATH)
    _require(DEEP_PATH)
    from jump_intensities import q_tail_fits
    from q_tail_measures import load_q_tail_measures
    from validate_tail_extrapolation import (
        extrapolation_check,
        load_deep_tail_measures,
    )

    fits = q_tail_fits(load_q_tail_measures())
    table = extrapolation_check(load_deep_tail_measures(), fits)
    return table.set_index(["side", "moneyness"])


@pytest.mark.parametrize("side,level", CHECKS)
def test_deeper_options_match_the_fitted_tail(check, side, level):
    row = check.loc[(side, level)]
    if row["n_days"] < MIN_DAYS_REACHED:
        pytest.skip(
            f"quotes reach K/F = {level} on only {row['n_days']} days "
            f"(< {MIN_DAYS_REACHED})"
        )
    gap = abs(row["observed_ratio"] - row["model_ratio"])
    assert gap <= extrapolation_tolerance(row), (
        row["observed_ratio"],
        row["model_ratio"],
        extrapolation_tolerance(row),
    )
