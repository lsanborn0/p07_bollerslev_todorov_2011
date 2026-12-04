"""Replication tests for Figure 2 (ERP(k), VRP(k)).

Every tolerance below was fixed *before* any of the Figure 2 code was run on the
data (2026-12-03), from the paper alone, and must not be loosened to make a failing
test pass. What was known when they were set: the paper (text, Tables 1, 2, 6, 7, 8,
Figures 2 and 6); our Figure 1 and Table 7 results (our option tail measures are
5.5-8% above the levels Table 7 implies); and the course staff's count of 0.6%
five-minute SPY moves (4 before July 2007, 548 after).

Comparisons with the paper's 1996 - June 2007 numbers use the *options-only*
premia (P part set to zero), because TAQ starts in September 2003. That is a close
approximation: in Table 2 the P tail moments are 16 to 300 times smaller than the Q
ones, and a test below checks that this holds in our own data.

The P panel itself (realized measures, Figure 6, the 0.6% move counts) is tested
in test_realized_measures.py, test_figure6_replication.py and
test_validation_p_panel.py; this file tests what Figure 2 builds on top of it. The
P tail parameters and the VAR are Figure 2 inputs, not exhibits of ours, so their
estimators are unit-tested on simulated data (test_figure2_units.py) rather than
compared with the paper's Tables 6 and 8.

Tests skip when the WRDS-derived files are absent (e.g. in GitHub Actions).
"""

from pathlib import Path

import pandas as pd
import pytest

from realized_measures import p_panel_paths
from settings import config

DATA_DIR = Path(config("DATA_DIR"))
PREMIA_PATH = DATA_DIR / "jump_risk_premia.parquet"
EXPECTED_CV_PATH = DATA_DIR / "expected_cv.parquet"
P_DAILY_PATH = p_panel_paths()["daily"]

## Tolerances (fixed in advance)
REL_TOL = 0.25  # level differences: data vintage, SPY vs futures, our options' level (as Table 7)
# Paper text and Table 2 (Jan 1996 - Jun 2007 unless noted)
PAPER_MEDIAN_ERP = 0.052  # Section 5.1
PAPER_MEDIAN_ERP_FULL = 0.056  # footnote 33, Jan 1996 - Dec 2008
PAPER_Q_X2_RIGHT = 0.0032  # Table 2
PAPER_Q_X2_LEFT = 0.0180  # Table 2
# Figure 2 (read off the plot): fall 2008 VRP(k) trough about -0.41; ERP(k) peaks of
# about 43% in both Sep-Oct 1998 and Oct-Nov 2008 ("about the same", Section 5.1).
VRP_TROUGH_2008 = (-0.60, -0.25)
PEAK_RATIO_2008_TO_1998 = (1 / 1.5, 1.5)
CALM_MEDIAN_ERP_2004_2006 = (0.01, 0.06)  # Figure 2: roughly 1-5% in 2004-2006
MAX_P_TO_Q_SHARE = 0.10  # Table 2: P x^2 moments are 1-6% of the Q ones
MIN_SHARE_SIGNED = 0.95  # ERP(k) > 0 and VRP(k) < 0 on almost all days (Figure 2)

MIN_SHARE_OPTION_DAYS_WITH_FORECAST = (
    0.99  # the VAR forecast exists on (almost) every option day
)

# Results of the first run (2026-12-03), recorded without changing any tolerance;
# the xfail marker below was added after that run. 27 of 29 tests passed. The tests
# comparing our P tail and VAR estimates with the paper's Tables 6 and 8 were later
# removed (not loosened), when we decided those tables are inputs, not exhibits.
# - Fall 2008 ERP(k) peak: 11.4% vs. our 1998 peak of 35.6% (paper: both ~43%). The
#   P part is ~0, so this is the Q side: with the paper's *own* Table 7 parameters,
#   ERP(k) is negative whenever RT^Q / LT^Q > 0.63, and in fall 2008 that ratio is
#   0.6-0.7 in both the paper's Figure 1 and ours. The method as described cannot
#   produce the paper's fall 2008 ERP(k) from the paper's own inputs. VRP(k) does
#   match (trough -0.46 vs. about -0.41).
# strict=True makes the test fail if they start passing; raises=AssertionError
# keeps any other error a real failure. See the README.


def _require(path):
    if not Path(path).exists():
        pytest.skip(f"{Path(path).name} not built; run `doit figure2` with WRDS access")


@pytest.fixture(scope="module")
def premia():
    _require(PREMIA_PATH)
    return pd.read_parquet(PREMIA_PATH)


def _window(df, start, end):
    return df[(df["date"] >= pd.Timestamp(start)) & (df["date"] <= pd.Timestamp(end))]


def _within(value, target, rel=REL_TOL):
    return abs(value - target) <= rel * abs(target)


## Figure 2 against the paper's numbers (options-only premia, paper's window)


def test_median_erp_over_papers_window(premia):
    p = _window(premia, "1996-01-01", "2007-06-30")["erp_options_only"].dropna()
    assert _within(p.median(), PAPER_MEDIAN_ERP), p.median()


def test_median_erp_over_full_paper_sample(premia):
    p = _window(premia, "1996-01-01", "2008-12-31")["erp_options_only"].dropna()
    assert _within(p.median(), PAPER_MEDIAN_ERP_FULL), p.median()


@pytest.mark.parametrize(
    "side,paper", [("right", PAPER_Q_X2_RIGHT), ("left", PAPER_Q_X2_LEFT)]
)
def test_table2_q_moments(premia, side, paper):
    p = _window(premia, "1996-01-01", "2007-06-30")[f"vrp_q_{side}"].dropna()
    assert _within(p.mean(), paper), p.mean()


@pytest.mark.xfail(
    strict=True,
    raises=AssertionError,
    reason="paper's Table 7 and Figure 1 imply "
    "ERP(k) near 0 in fall 2008 (RT/LT above the 0.63 break-even); see the README",
)
def test_fall_2008_erp_peak_matches_1998(premia):
    peak_2008 = _window(premia, "2008-09-01", "2008-12-31")["erp_ma22"].max()
    peak_1998 = _window(premia, "1998-08-01", "1998-11-30")[
        "erp_options_only_ma22"
    ].max()
    lo, hi = PEAK_RATIO_2008_TO_1998
    assert lo <= peak_2008 / peak_1998 <= hi, (peak_2008, peak_1998)


## Figure 2 on our window (Sep 2003 - Dec 2008, P and Q)


def test_vrp_trough_in_fall_2008(premia):
    trough = _window(premia, "2008-09-01", "2008-12-31")["vrp_ma22"].min()
    lo, hi = VRP_TROUGH_2008
    assert lo <= trough <= hi, trough


def test_calm_period_erp(premia):
    m = _window(premia, "2004-01-01", "2006-12-31")["erp_ma22"].median()
    lo, hi = CALM_MEDIAN_ERP_2004_2006
    assert lo <= m <= hi, m


def test_erp_positive_and_vrp_negative(premia):
    p = premia.dropna(subset=["erp", "vrp"])
    assert (p["erp"] > 0).mean() >= MIN_SHARE_SIGNED
    assert (p["vrp"] < 0).mean() >= MIN_SHARE_SIGNED


@pytest.mark.parametrize("premium", ["erp", "vrp"])
def test_p_part_is_small_next_to_q_part(premia, premium):
    p = premia.dropna(subset=[premium])
    p_size = (p[f"{premium}_p_left"].abs() + p[f"{premium}_p_right"].abs()).mean()
    q_size = (p[f"{premium}_q_left"].abs() + p[f"{premium}_q_right"].abs()).mean()
    assert p_size / q_size <= MAX_P_TO_Q_SHARE, p_size / q_size


## VAR forecasts


def test_volatility_forecast_on_every_option_day():
    _require(EXPECTED_CV_PATH)
    _require(P_DAILY_PATH)
    from risk_neutral_measures import load_risk_neutral_measures

    ecv = pd.read_parquet(EXPECTED_CV_PATH)
    options = load_risk_neutral_measures()
    # After the first 22 days of TAQ data (the VAR's lags).
    start = pd.read_parquet(P_DAILY_PATH)["date"].sort_values().iloc[21]
    days = options[(options["date"] >= start) & (options["date"] <= "2008-12-31")][
        "date"
    ]
    covered = days.isin(ecv["date"]).mean()
    assert covered >= MIN_SHARE_OPTION_DAYS_WITH_FORECAST, covered
    assert (ecv["expected_cv_avg"] > 0).mean() >= 0.99
