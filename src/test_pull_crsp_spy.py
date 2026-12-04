"""
Unit tests for turning CRSP daily SPY records into the dividend table the P panel uses.
"""

import pandas as pd

from pull_crsp_spy import dividends_from_crsp


def test_dividends_are_the_ex_dates_with_their_total_cash_amount() -> None:
    """
    Dividends are CRSP's ex-dates, with ordinary and non-ordinary amounts summed.

    Returns (None): asserts; fails the test otherwise.
    """
    crsp = pd.DataFrame(
        {
            "date": pd.to_datetime(["2005-03-17", "2005-03-18", "2005-12-16"]),
            "orddivamt": [0.0, 0.467, 0.5],
            "nonorddivamt": [0.0, 0.0, 0.1],
        }
    )
    out = dividends_from_crsp(crsp)
    assert out["date"].tolist() == [
        pd.Timestamp("2005-03-18"),
        pd.Timestamp("2005-12-16"),
    ]
    assert out["dividend"].tolist() == [0.467, 0.6]
