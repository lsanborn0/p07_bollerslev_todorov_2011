"""
Did the paper's results hold up after its sample? Tests on the update.

Each test states one of the paper's findings (Journal of Finance, 2011) and
checks it on the data after the paper's sample: options and SPY, January 2009 -
August 2025 (UPDATE_END_DATE, the last OptionMetrics date on WRDS).

- Figure 1 and Figure 2 use the update period only. Figure 2 is the paper's
  out-of-sample convention: the tail parameters stay fixed at the replication's
  (Q: Table 7, January 1996 - June 2007; P: September 2003 - December 2008).
- Tables 7 and 1 are re-estimated on all data through the update's end
  (Q: January 1996 - August 2025; P: September 2003 - August 2025).

The tolerances are the replication's where one exists, and were fixed before
any update exhibit was computed. Two things were seen before: Figure 6's shape
on 2009-2025 (test_p_update.py) and the P tail shape xi on 2003-2025 (the P
sensitivity figures), so xi under P is reported only, never tested here.
A failure is a finding, recorded with an xfail and in the README; the
tolerances are not changed. Tests skip when the update files are absent
(e.g. in GitHub Actions).
"""

from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from estimate_q_tails import PAPER_TABLE_7
from jump_intensities import JUMP_SIZES
from settings import config

DATA_DIR = Path(config("DATA_DIR"))
OUTPUT_DIR = Path(config("OUTPUT_DIR"))
MEASURES_PATH = DATA_DIR / "risk_neutral_measures_update.parquet"
PREMIA_PATH = DATA_DIR / "jump_risk_premia_update.parquet"
TABLE7_PATH = OUTPUT_DIR / "table7_q_tail_parameters_update.csv"
TABLE1_PATH = OUTPUT_DIR / "table1_jump_intensities_update.csv"

## Tolerances (fixed in advance)
# Figure 1: "the left tail substantially exceeds that of the right" (p. 2183).
MIN_SHARE_LEFT_ABOVE_RIGHT = 0.75
# Spikes in market turmoil: in each event window, the highest daily value is
# above this quantile of the daily values over the whole update. Daily, not the
# 22-day average: Feb 2018 and Aug 2024 lasted days, and a 22-day average
# flattens them below a bar set by long stressed stretches (2009, 2011, 2020,
# 2022). Changed before the tests were committed or any update data computed.
SPIKE_QUANTILE = 0.90
EVENT_WINDOWS = {
    "Feb 2018 (volatility spike)": ("2018-02-01", "2018-02-28"),
    "Mar 2020 (COVID crash)": ("2020-02-20", "2020-04-30"),
    "Aug 2024 (carry-trade unwind)": ("2024-08-01", "2024-08-31"),
}
# Table 7's rule: within N_SE paper standard errors or REL_TOL of the paper's
# value, whichever is wider.
N_SE = 3
REL_TOL = 0.25
# Table 1's rules (test_table1_replication.py).
MIN_Q_TO_P_RATIO_FALLS = 10
P_SYMMETRY_N_SE = 2
# Figure 2's rule (test_figure2_replication.py): the P part is small next to Q.
MAX_P_TO_Q_SHARE = 0.10


def require(path: Path) -> None:
    """
    Skip the test when an output of the update has not been built.

    Inputs:
        path (Path): the file the test reads

    Returns (None): skips the test when the file is missing.
    """
    if not path.exists():
        pytest.skip(f"{path.name} not built; run `doit update` with WRDS access")


def window(df: pd.DataFrame, start: str, end: str) -> pd.DataFrame:
    """
    The rows of a dated frame between two dates, inclusive.

    Inputs:
        df (pd.DataFrame): a frame with a ``date`` column
        start (str): first date
        end (str): last date

    Returns (pd.DataFrame): the rows with start <= date <= end.
    """
    return df[(df["date"] >= pd.Timestamp(start)) & (df["date"] <= pd.Timestamp(end))]


@pytest.fixture(scope="module")
def measures() -> pd.DataFrame:
    """
    The daily option-implied measures of the update.

    Returns (pd.DataFrame): one row per option day, January 2009 - August 2025.
    """
    require(MEASURES_PATH)
    return pd.read_parquet(MEASURES_PATH).sort_values("date").reset_index(drop=True)


@pytest.fixture(scope="module")
def premia() -> pd.DataFrame:
    """
    The jump risk premia of the update, with the replication's fixed parameters.

    Returns (pd.DataFrame): one row per option day, January 2009 - August 2025.
    """
    require(PREMIA_PATH)
    return pd.read_parquet(PREMIA_PATH).sort_values("date").reset_index(drop=True)


@pytest.fixture(scope="module")
def table7() -> pd.DataFrame:
    """
    Table 7 re-estimated on January 1996 - August 2025.

    Returns (pd.DataFrame): estimate and std_error indexed by (side, parameter).
    """
    require(TABLE7_PATH)
    return pd.read_csv(TABLE7_PATH).set_index(["side", "parameter"])


@pytest.fixture(scope="module")
def table1() -> pd.DataFrame:
    """
    Table 1 re-estimated (Q and P through August 2025).

    Returns (pd.DataFrame): intensity and std_error indexed by (measure, side, move).
    """
    require(TABLE1_PATH)
    return pd.read_csv(TABLE1_PATH).set_index(["measure", "side", "move"])


## Figure 1: the tail measures, 2009 - August 2025


def test_left_tail_exceeds_right_tail(measures: pd.DataFrame) -> None:
    """
    Figure 1 (p. 2183): LT^Q is above RT^Q on at least 75% of days.

    Inputs:
        measures (pd.DataFrame): the daily measures of the update

    Returns (None): asserts; fails the test otherwise.
    """
    share = (measures["LT"] > measures["RT"]).mean()
    assert share >= MIN_SHARE_LEFT_ABOVE_RIGHT, share


@pytest.mark.parametrize("event", list(EVENT_WINDOWS))
def test_left_tail_spikes_in_market_turmoil(measures: pd.DataFrame, event: str) -> None:
    """
    Figure 1: in each event, the highest daily LT^Q is above its 90th percentile.

    Inputs:
        measures (pd.DataFrame): the daily measures of the update
        event (str): the name of the event window

    Returns (None): asserts; fails the test otherwise.
    """
    threshold = measures["LT"].quantile(SPIKE_QUANTILE)
    peak = window(measures, *EVENT_WINDOWS[event])["LT"].max()
    assert peak > threshold, (event, peak, threshold)


## Table 7 re-estimated, January 1996 - August 2025


def test_left_tail_fatter_than_right_under_q(table7: pd.DataFrame) -> None:
    """
    Table 7: the left tail has the higher jump rate and the larger shape xi.

    Inputs:
        table7 (pd.DataFrame): Table 7 re-estimated

    Returns (None): asserts; fails the test otherwise.
    """
    est = table7["estimate"]
    assert est[("left", "rate")] > est[("right", "rate")], est
    assert est[("left", "xi")] > est[("right", "xi")], est


# Known failure, recorded on the first run of the update (2026-12-05; tolerance
# unchanged): re-estimated through August 2025, both Q tails are fatter than the
# paper's, left xi 0.375 vs. 0.258 (allowed +-0.084), right 0.170 vs. 0.079 (+-0.044).
# The asymmetry holds (test_left_tail_fatter_than_right_under_q); the fixed shape of
# eq. (19) does not. strict=True makes the test fail if it starts passing. See the
# README, "Update".
@pytest.mark.xfail(
    strict=True,
    raises=AssertionError,
    reason="Q tail shape re-estimated through Aug 2025 is fatter than the paper's",
)
@pytest.mark.parametrize("side", ["left", "right"])
def test_tail_shape_stable_since_the_paper(table7: pd.DataFrame, side: str) -> None:
    """
    Eq. (19) holds the tail shape fixed over time: the re-estimated xi is within
    3 of the paper's standard errors or 25% of its value, whichever is wider.

    Inputs:
        table7 (pd.DataFrame): Table 7 re-estimated
        side (str): "left" or "right"

    Returns (None): asserts; fails the test otherwise.
    """
    paper, paper_se = PAPER_TABLE_7[(side, "xi")]
    ours = table7.loc[(side, "xi"), "estimate"]
    tolerance = max(N_SE * paper_se, REL_TOL * abs(paper))
    assert abs(ours - paper) <= tolerance, (side, ours, paper, tolerance)


## Table 1 re-estimated


def test_falls_more_likely_than_rises_under_q(table1: pd.DataFrame) -> None:
    """
    Table 1 (p. 2183), "investor fears": under Q, falls beyond each size are more
    likely than rises beyond it.

    Inputs:
        table1 (pd.DataFrame): Table 1 re-estimated

    Returns (None): asserts; fails the test otherwise.
    """
    for move in JUMP_SIZES:
        left = table1.loc[("Q", "left", move), "intensity"]
        right = table1.loc[("Q", "right", move), "intensity"]
        assert left > right, (move, left, right)


def test_q_falls_far_more_likely_than_p_falls(table1: pd.DataFrame) -> None:
    """
    Table 1: falls are at least 10 times as likely under Q as under P, at every size.

    Inputs:
        table1 (pd.DataFrame): Table 1 re-estimated

    Returns (None): asserts; fails the test otherwise.
    """
    for move in JUMP_SIZES:
        q = table1.loc[("Q", "left", move), "intensity"]
        p = table1.loc[("P", "left", move), "intensity"]
        assert q >= MIN_Q_TO_P_RATIO_FALLS * p, (move, q, p)


def test_p_tails_close_to_symmetric(table1: pd.DataFrame) -> None:
    """
    Table 1: the left and right P intensities differ by at most 2 standard errors.

    Inputs:
        table1 (pd.DataFrame): Table 1 re-estimated

    Returns (None): asserts; fails the test otherwise.
    """
    for move in JUMP_SIZES:
        left, right = table1.loc[("P", "left", move)], table1.loc[("P", "right", move)]
        gap = abs(left["intensity"] - right["intensity"])
        se = np.hypot(left["std_error"], right["std_error"])
        assert gap <= P_SYMMETRY_N_SE * se, (move, gap, se)


## Figure 2 out of sample, 2009 - August 2025, fixed parameters


def test_erp_positive_and_vrp_negative_on_average(premia: pd.DataFrame) -> None:
    """
    Figure 2: the equity premium for jumps is positive and the variance premium
    negative, on average over the update.

    Inputs:
        premia (pd.DataFrame): the premia of the update

    Returns (None): asserts; fails the test otherwise.
    """
    p = premia.dropna(subset=["erp", "vrp"])
    assert p["erp"].mean() > 0, p["erp"].mean()
    assert p["vrp"].mean() < 0, p["vrp"].mean()


@pytest.mark.parametrize("premium", ["erp", "vrp"])
def test_p_part_is_small_next_to_q_part(premia: pd.DataFrame, premium: str) -> None:
    """
    Figure 2: the P part of each premium is at most 10% of its Q part.

    Inputs:
        premia (pd.DataFrame): the premia of the update
        premium (str): "erp" or "vrp"

    Returns (None): asserts; fails the test otherwise.
    """
    p = premia.dropna(subset=[premium])
    p_size = (p[f"{premium}_p_left"].abs() + p[f"{premium}_p_right"].abs()).mean()
    q_size = (p[f"{premium}_q_left"].abs() + p[f"{premium}_q_right"].abs()).mean()
    assert p_size / q_size <= MAX_P_TO_Q_SHARE, p_size / q_size


@pytest.mark.parametrize("event", list(EVENT_WINDOWS))
def test_erp_spikes_in_market_turmoil(premia: pd.DataFrame, event: str) -> None:
    """
    Figure 2: in each event, the highest daily ERP(k) is above its 90th percentile.

    Inputs:
        premia (pd.DataFrame): the premia of the update
        event (str): the name of the event window

    Returns (None): asserts; fails the test otherwise.
    """
    threshold = premia["erp"].quantile(SPIKE_QUANTILE)
    peak = window(premia, *EVENT_WINDOWS[event])["erp"].max()
    assert peak > threshold, (event, peak, threshold)
