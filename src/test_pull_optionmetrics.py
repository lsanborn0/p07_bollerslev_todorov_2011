"""
Unit tests for pull_optionmetrics.py: where each sample's files go and what its
option query keeps. No WRDS connection is needed.
"""

from pathlib import Path

from pull_optionmetrics import option_file_path, option_years, spx_options_query
from samples import REPLICATION, UPDATE


def test_replication_files_keep_their_place() -> None:
    """
    The replication's yearly option files stay where the pipeline has them.

    Returns (None): asserts; fails the test otherwise.
    """
    directory = Path("/data")
    assert option_file_path(1996, directory) == (
        directory / "optionmetrics" / "spx_options_1996.parquet"
    )
    assert option_file_path(1996, directory, REPLICATION) == option_file_path(
        1996, directory
    )


def test_update_pulls_its_own_years_into_its_own_folder() -> None:
    """
    The update pulls 2009 through the year of UPDATE_END_DATE, into optionmetrics_update.

    Returns (None): asserts; fails the test otherwise.
    """
    years = option_years(UPDATE.data_start, UPDATE.data_end)
    assert years[0] == 2009 and years[-1] == UPDATE.data_end.year
    assert option_file_path(2010, Path("/data"), UPDATE) == (
        Path("/data") / "optionmetrics_update" / "spx_options_2010.parquet"
    )


def test_update_query_keeps_only_standard_monthly_options() -> None:
    """
    The update's query keeps only AM-settled options with no expiry indicator
    (the cleaning step's own rule), as SPXW weeklies and dailies dominate after
    2015; the replication's query is unchanged and keeps every expiry.

    Returns (None): asserts; fails the test otherwise.
    """
    rule = "expiry_indicator IS NULL AND am_settlement = 1"
    update = spx_options_query(
        2024, "2024-01-01", "2024-12-31", standard_monthly_only=True
    )
    replication = spx_options_query(2008, "2008-01-01", "2008-12-31")
    assert rule in " ".join(update.split())
    assert "expiry_indicator IS NULL" not in replication
    assert "optionm.opprcd2024" in update and "'2024-01-01' AND '2024-12-31'" in update
