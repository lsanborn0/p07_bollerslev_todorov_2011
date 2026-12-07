"""
The P tail estimates of each sample: the replication's unchanged, the update's on
the expanding window (September 2003 - UPDATE_END_DATE, the joined P panels).

Data tests: they skip when the P panels are absent (e.g. in GitHub Actions).
"""

from pathlib import Path

import pandas as pd
import pytest

from samples import UPDATE
from settings import config

DATA_DIR = Path(config("DATA_DIR"))


def require(path: Path) -> None:
    """
    Skip the test when a P panel or estimate has not been built.

    Inputs:
        path (Path): the file the test reads

    Returns (None): skips the test when the file is missing.
    """
    if not path.exists():
        pytest.skip(f"{path.name} not built; run `doit` with WRDS access")


def test_update_estimates_on_the_expanding_window() -> None:
    """
    The update's estimates use September 2003 through UPDATE_END_DATE.

    Returns (None): asserts; fails the test otherwise.
    """
    from estimate_p_tails import estimate_p_tails_for

    require(DATA_DIR / "p_panel_update")
    estimates = estimate_p_tails_for(UPDATE, standard_errors=False)
    assert estimates.attrs["first_date"] <= pd.Timestamp("2003-09-30")
    assert estimates.attrs["last_date"] == UPDATE.p_estimation_end


def test_fixed_var_on_the_joined_panel_is_the_replications() -> None:
    """
    The VAR behind the update's baseline forecasts, fitted on the joined panels over
    the replication's window, has exactly the replication's coefficients.

    Returns (None): asserts; fails the test otherwise.
    """
    import numpy as np

    from realized_measures import load_full_p_panel, load_p_panel
    from var_forecasts import fixed_and_reestimated_var

    require(DATA_DIR / "p_panel")
    require(DATA_DIR / "p_panel_update")
    replication = fixed_and_reestimated_var(load_p_panel().daily)[0]
    fixed, reestimated = fixed_and_reestimated_var(load_full_p_panel().daily)
    for name in ("A0", "A1", "A5", "A22"):
        np.testing.assert_array_equal(fixed["coef"][name], replication["coef"][name])
    assert reestimated["last_date"] == UPDATE.p_estimation_end
