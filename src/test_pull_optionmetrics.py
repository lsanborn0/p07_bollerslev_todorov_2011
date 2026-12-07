"""
Unit tests for pull_optionmetrics.py: where each sample's files go and what its
option query keeps. No WRDS connection is needed.
"""


from pull_optionmetrics import spx_options_query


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
