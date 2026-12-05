"""
Figure 2's premia for the update: the out-of-sample baseline (the replication's
parameters held fixed) and the robustness line (every parameter re-estimated
through UPDATE_END_DATE).

Data tests: they skip until the update's option data and forecasts are built.
"""

from pathlib import Path

import pandas as pd
import pytest

from samples import UPDATE
from settings import config

DATA_DIR = Path(config("DATA_DIR"))


def require(path: Path) -> None:
    """
    Skip the test when an input of the update has not been built.

    Inputs:
        path (Path): the file the test reads

    Returns (None): skips the test when the file is missing.
    """
    if not path.exists():
        pytest.skip(f"{path.name} not built; run `doit update` with WRDS access")


@pytest.fixture(scope="module")
def premia() -> tuple[pd.DataFrame, pd.DataFrame]:
    """
    The update's premia, computed from the files on disk.

    Returns (tuple[pd.DataFrame, pd.DataFrame]): (baseline, re-estimated).
    """
    from jump_risk_premia import update_premia

    for name in ("expected_cv_update", "expected_cv_update_reestimated"):
        require(DATA_DIR / f"{name}.parquet")
    require(DATA_DIR / "risk_neutral_measures_update.parquet")
    return update_premia()


def test_baseline_keeps_the_replications_premia_before_the_update(
    premia: tuple[pd.DataFrame, pd.DataFrame],
) -> None:
    """
    With the parameters fixed, joining the samples leaves 1996-2008 as the replication had it.

    Inputs:
        premia (tuple[pd.DataFrame, pd.DataFrame]): (baseline, re-estimated)

    Returns (None): asserts; fails the test otherwise.
    """
    from jump_risk_premia import full_span_baseline, load_jump_risk_premia

    replication = load_jump_risk_premia()
    joined = full_span_baseline()
    before = joined[joined["date"] < UPDATE.data_start].reset_index(drop=True)
    pd.testing.assert_frame_equal(before, replication, rtol=1e-12)


def test_baseline_file_holds_the_update_days_only(
    premia: tuple[pd.DataFrame, pd.DataFrame],
) -> None:
    """
    The baseline's rows run from the update's first option day, each with its
    22-day average (the window reaches back into December 2008).

    Inputs:
        premia (tuple[pd.DataFrame, pd.DataFrame]): (baseline, re-estimated)

    Returns (None): asserts; fails the test otherwise.
    """
    baseline, _ = premia
    assert baseline["date"].min() >= UPDATE.data_start
    assert baseline["date"].min() < UPDATE.data_start + pd.Timedelta(days=7)
    assert baseline["erp_ma22"].notna().all()


def test_reestimated_premia_cover_the_whole_span(
    premia: tuple[pd.DataFrame, pd.DataFrame],
) -> None:
    """
    The robustness line covers January 1996 through the update's end (options-only
    before the P panel starts).

    Inputs:
        premia (tuple[pd.DataFrame, pd.DataFrame]): (baseline, re-estimated)

    Returns (None): asserts; fails the test otherwise.
    """
    _, reestimated = premia
    assert reestimated["date"].min() < pd.Timestamp("1996-02-01")
    assert reestimated["date"].max() <= UPDATE.data_end
    assert reestimated["date"].max() > UPDATE.data_end - pd.Timedelta(days=7)
