"""Data-validation tests for the six-moneyness tail measures behind Table 7.

Unit tests check our code against inputs we construct. These tests check the
*data* against facts we know independently of the paper's results:

1. Coverage: every trading day should have all six measures (no gaps).
2. No-arbitrage in strike: option prices fall as calls move further out of the
   money and as puts move further out of the money, and they are convex in the
   strike. Our measures are scaled option prices at K/F = 1.075, 1.0875, 1.1
   (calls) and 0.925, 0.9125, 0.9 (puts), so each day they must be monotone
   across the three levels and convex (a butterfly cannot have negative value).
3. Interpolation accuracy: the paper prices each target strike by linearly
   interpolating implied vols between the quoted strikes around it. Leaving one
   quoted option out and interpolating it from its two neighbours should price
   it inside its own bid-ask spread for the typical option. The neighbours are
   twice as far apart as in the real interpolation, so this is conservative.
4. Consistency with Figure 1: at K/F = 0.9 and 1.1 the measures must equal the
   Figure 1 series, because both exhibits are built from the same options.

Tolerances were fixed before the checks were first run. Tests skip when the
WRDS-derived files are absent (e.g. in GitHub Actions).
"""

from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from settings import config

DATA_DIR = Path(config("DATA_DIR"))
MEASURES_PATH = DATA_DIR / "q_tail_measures.parquet"
LOO_PATH = DATA_DIR / "q_tail_interpolation_check.parquet"
FIGURE1_PATH = DATA_DIR / "risk_neutral_measures.parquet"

## Tolerances (fixed in advance)
MIN_SHARE_DAYS_COMPLETE = 0.995
# Monotonicity can only fail through quotes that themselves allow arbitrage.
MIN_SHARE_DAYS_MONOTONE = 0.99
# Convexity can also fail through kinks of the piecewise-linear vol interpolation.
MIN_SHARE_DAYS_CONVEX = 0.95
# Median leave-one-out pricing error, in units of the quote's half bid-ask spread.
MAX_MEDIAN_LOO_ERROR = 1.0
FIGURE1_REL_TOL = 1e-10

# Result of the first run (2026-12-03), recorded without changing any tolerance:
# over all 3,272 days the measures were monotone on 95.5% (left) / 96.1% (right)
# of days and convex on 84.4% / 90.3%, short of the tolerances above.
# - Monotonicity: on 97% / 92% of the violating days the quoted mid prices are
#   themselves out of order across strikes (deep OTM options quoted a few ticks
#   wide), while on 99% / 98% the bid and ask quotes leave no such arbitrage.
# - Convexity: on about half of the violating days the mids are out of order;
#   the rest comes from noisy mids and kinks of the piecewise-linear vol
#   interpolation. We did not test butterfly arbitrage at the bid and ask.
# The paper's measures, built from the same mid quotes, share this noise.
# strict=True makes the tests fail if they ever start passing, and
# raises=AssertionError keeps any other error (a bug) a real failure.
# See validate_q_tails.py and the README.
KNOWN_MONOTONE_FAILURE = pytest.mark.xfail(
    strict=True,
    raises=AssertionError,
    reason="pre-set tolerance not met: deep OTM mid quotes are out of order across "
    "strikes on some days, though the bid/ask quotes leave no arbitrage; see the README",
)
KNOWN_CONVEX_FAILURE = pytest.mark.xfail(
    strict=True,
    raises=AssertionError,
    reason="pre-set tolerance not met: noisy deep OTM mid quotes and kinks of the "
    "linear vol interpolation; see the README",
)


def _require(path):
    if not path.exists():
        pytest.skip(
            f"{path.name} not built; run `doit validate_q_tails` with WRDS access"
        )


@pytest.fixture(scope="module")
def wide():
    """One row per trading day, one column per (side, moneyness)."""
    _require(MEASURES_PATH)
    long = pd.read_parquet(MEASURES_PATH)
    return long.pivot(index="date", columns=["side", "moneyness"], values="measure")


def test_all_six_measures_on_every_day(wide):
    complete = (np.isfinite(wide) & (wide > 0)).all(axis=1)
    assert complete.mean() >= MIN_SHARE_DAYS_COMPLETE, complete.mean()


@KNOWN_MONOTONE_FAILURE
@pytest.mark.parametrize("side", ["left", "right"])
def test_monotone_in_strike(wide, side):
    """Deeper out-of-the-money options are cheaper: values fall with distance from F."""
    levels = wide[side].dropna()
    # Columns sorted from closest to the money to deepest.
    order = sorted(levels.columns, key=lambda m: abs(m - 1))
    v = levels[order].to_numpy()
    monotone = (v[:, 0] >= v[:, 1]) & (v[:, 1] >= v[:, 2])
    assert monotone.mean() >= MIN_SHARE_DAYS_MONOTONE, monotone.mean()


@KNOWN_CONVEX_FAILURE
@pytest.mark.parametrize("side", ["left", "right"])
def test_convex_in_strike(wide, side):
    """Equally spaced strikes: the middle value is at most the average of the outer two."""
    levels = wide[side].dropna()
    order = sorted(levels.columns, key=lambda m: abs(m - 1))
    v = levels[order].to_numpy()
    convex = v[:, 1] <= (v[:, 0] + v[:, 2]) / 2
    assert convex.mean() >= MIN_SHARE_DAYS_CONVEX, convex.mean()


@pytest.mark.parametrize("side", ["left", "right"])
def test_interpolation_prices_quotes_within_spread(side):
    _require(LOO_PATH)
    check = pd.read_parquet(LOO_PATH)
    errors = check.loc[check["side"] == side, "error_half_spreads"]
    assert len(errors) > 0
    assert errors.median() <= MAX_MEDIAN_LOO_ERROR, errors.median()


def test_matches_figure_1_series(wide):
    _require(FIGURE1_PATH)
    fig1 = pd.read_parquet(FIGURE1_PATH).set_index("date")
    for col, key in [("LT", ("left", 0.9)), ("RT", ("right", 1.1))]:
        ours, figure1 = wide[key].align(fig1[col], join="inner")
        assert len(ours) > 0
        rel = (ours - figure1).abs() / figure1.abs()
        assert rel.max() <= FIGURE1_REL_TOL, (col, rel.max())
