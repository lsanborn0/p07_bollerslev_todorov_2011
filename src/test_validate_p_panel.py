"""
Unit tests for the P-panel validation helpers (synthetic inputs).
"""

from datetime import date, datetime

import numpy as np
import pandas as pd
import polars as pl

from validate_p_panel import daily_close_returns


def test_taq_returns_use_the_price_at_the_nyse_close_and_align_with_crsp():
    # 2003-11-26 closes at 16:00, 2003-11-28 (day after Thanksgiving) at 13:00.
    bars = pl.DataFrame(
        {
            "date": [date(2003, 11, 26)] * 2 + [date(2003, 11, 28)] * 2,
            "timestamp": [
                datetime(2003, 11, 26, 16, 0),
                datetime(2003, 11, 26, 16, 15),
                datetime(2003, 11, 28, 13, 0),
                datetime(2003, 11, 28, 13, 15),
            ],
            "close": [100.0, 999.0, 101.0, 999.0],
        }
    )
    crsp = pd.DataFrame(
        {"date": pd.to_datetime(["2003-11-26", "2003-11-28"]), "retx": [0.002, 0.0101]}
    )
    out = daily_close_returns(bars, crsp)
    assert out["date"].to_list() == [date(2003, 11, 28)]
    np.testing.assert_allclose(out["r_taq"].to_numpy(), [0.01])
    np.testing.assert_allclose(out["r_crsp"].to_numpy(), [0.0101])
