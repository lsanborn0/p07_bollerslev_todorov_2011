"""
Unit tests for samples.py: the replication sample and the update.
"""

from pathlib import Path

import pandas as pd

from samples import REPLICATION, UPDATE
from settings import config


def test_replication_keeps_the_existing_file_names() -> None:
    """
    The replication writes the files it always wrote, so its outputs never move.

    Returns (None): asserts; fails the test otherwise.
    """
    directory = Path("/data")
    path = REPLICATION.path(directory, "risk_neutral_measures", "parquet")
    assert path == directory / "risk_neutral_measures.parquet"


def test_update_files_carry_the_update_suffix() -> None:
    """
    The update writes next to the replication, under a suffixed name.

    Returns (None): asserts; fails the test otherwise.
    """
    directory = Path("/data")
    path = UPDATE.path(directory, "risk_neutral_measures", "parquet")
    assert path == directory / "risk_neutral_measures_update.parquet"


def test_update_data_start_the_day_after_the_replication_ends() -> None:
    """
    No gap and no overlap between the two samples' own data.

    Returns (None): asserts; fails the test otherwise.
    """
    assert UPDATE.data_start == REPLICATION.data_end + pd.Timedelta(days=1)
    assert REPLICATION.data_end == pd.Timestamp(config("END_DATE"))
    assert UPDATE.data_end == pd.Timestamp(config("UPDATE_END_DATE"))


def test_replication_estimates_on_the_papers_windows() -> None:
    """
    Q through June 2007 (Table 7), P on September 2003 - December 2008.

    Returns (None): asserts; fails the test otherwise.
    """
    assert REPLICATION.q_estimation_end == pd.Timestamp("2007-06-30")
    assert REPLICATION.p_estimation_start == pd.Timestamp("2003-09-10")
    assert REPLICATION.p_estimation_end == pd.Timestamp("2008-12-31")


def test_update_estimates_on_all_data_through_its_end() -> None:
    """
    The update re-estimates on expanding windows: from the same start, through its end.

    Returns (None): asserts; fails the test otherwise.
    """
    assert UPDATE.q_estimation_end == UPDATE.data_end
    assert UPDATE.p_estimation_start == REPLICATION.p_estimation_start
    assert UPDATE.p_estimation_end == UPDATE.data_end
