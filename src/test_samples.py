"""
Unit tests for samples.py: the replication sample and the update.
"""

from pathlib import Path

import pandas as pd
import pytest

from samples import REPLICATION, UPDATE, join_samples, sample_from_argv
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


def test_scripts_build_the_update_only_when_asked() -> None:
    """
    ``python script.py`` builds the replication; ``python script.py update`` the update.

    Returns (None): asserts; fails the test otherwise.
    """
    assert sample_from_argv(["script.py"]) == REPLICATION
    assert sample_from_argv(["script.py", "update"]) == UPDATE
    assert sample_from_argv(["script.py", "--DATA_DIR=/x"]) == REPLICATION


def test_joining_the_samples_gives_one_dated_series() -> None:
    """
    The replication and the update join into one series, in date order.

    Returns (None): asserts; fails the test otherwise.
    """
    replication = pd.DataFrame(
        {"date": pd.to_datetime(["2008-12-30", "2008-12-31"]), "x": [1, 2]}
    )
    update = pd.DataFrame({"date": pd.to_datetime(["2009-01-02"]), "x": [3]})
    joined = join_samples(replication, update)
    assert joined["x"].tolist() == [1, 2, 3]
    assert joined.index.tolist() == [0, 1, 2]


def test_joining_refuses_overlapping_dates() -> None:
    """
    A date in both samples is an error, not a silent duplicate.

    Returns (None): asserts; fails the test otherwise.
    """
    replication = pd.DataFrame({"date": pd.to_datetime(["2008-12-31"]), "x": [1]})
    update = pd.DataFrame(
        {"date": pd.to_datetime(["2008-12-31", "2009-01-02"]), "x": [2, 3]}
    )
    with pytest.raises(ValueError, match="2008-12-31"):
        join_samples(replication, update)
