"""
The README's and chartbook.toml's numbers about the update match the pipeline's outputs.

The README states the update's results in prose, which code cannot regenerate. These
tests recompute every such number from the outputs `doit update` writes and find the
README's phrase that states it. A number that differs by rounding-level noise (at
most NOISE_UNITS in its last written digit, or NOISE_SHARE of its value: what a
vendor's revision of a few days of data can do) only warns, so a rebuild on another
machine's WRDS download does not fail; a larger difference, or a phrase that is gone,
fails until the prose is updated. The end date is a committed constant
(`UPDATE_END_DATE`), so the date check is exact. They skip until the update is built.
"""

import re
import warnings
from pathlib import Path

import pandas as pd
import pytest

from plot_figure6 import PAPER_CURVE_PATH, figure6_data, figure6_summary
from realized_measures import load_p_panel
from samples import UPDATE
from settings import config

OUTPUT_DIR = Path(config("OUTPUT_DIR"))
DATA_DIR = Path(config("DATA_DIR"))
ROOT = Path(__file__).resolve().parents[1]
README = ROOT / "README.md"
CHARTBOOK = ROOT / "chartbook.toml"
SUMMARY_PATH = OUTPUT_DIR / "update_summary.csv"
TABLE7_PATH = OUTPUT_DIR / "table7_update.csv"
TABLE1_PATH = OUTPUT_DIR / "table1_update.csv"
P_TAILS_PATH = DATA_DIR / "p_tail_parameters_update.csv"

# A difference the README may carry with a warning: rounding-level noise.
NOISE_UNITS = 2  # in the last digit written, e.g. 0.986 against 0.984
NOISE_SHARE = 0.02  # of the value, e.g. 1,187 against 1,170
NUMBER = re.compile(r"-?\d[\d,]*(?:\.\d+)?")

# A date range that ends in a month after 2009: "Jan 2009 - Aug 2025", "through
# August 29, 2025". Ranges of bare years ("2009-2011") are analysis windows, not the
# update's end, so they are not checked.
RANGE_INTO_UPDATE = re.compile(
    r"(?:(?:19|20)\d\d ?(?:-|–|--|to) ?|through )"
    r"((?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\.? (?:\d{1,2}, )?"
    r"20[1-9]\d)\b"
)


def require(*paths: Path) -> None:
    """
    Skip the test when an output of the update has not been built.

    Inputs:
        paths (Path): the files the test reads

    Returns (None): skips the test when any file is missing.
    """
    for path in paths:
        if not path.exists():
            pytest.skip(f"{path.name} not built; run `doit update` with WRDS access")


def update_section(text: str) -> str:
    """
    The README's "Update" section, from its heading to the next section.

    Inputs:
        text (str): the whole README

    Returns (str): the section's text.
    """
    start = text.index("## Update: did the paper's results hold up?")
    return " ".join(text[start : text.index("\n## ", start + 1)].split())


def noise_bound(written: str) -> float:
    """
    The largest difference from a written number that counts as rounding-level noise.

    Inputs:
        written (str): the number as written, e.g. "0.986" or "1,187"

    Returns (float): the larger of NOISE_UNITS in its last digit and NOISE_SHARE of it.
    """
    decimals = len(written.split(".")[1]) if "." in written else 0
    value = abs(float(written.replace(",", "")))
    return max(NOISE_UNITS * 10.0**-decimals, NOISE_SHARE * value)


def compare_phrase(text: str, expected: str) -> tuple[str, str]:
    """
    Find the phrase the outputs give in the text, its numbers allowed to differ.

    Inputs:
        text (str): the document, whitespace collapsed
        expected (str): the phrase with the numbers the outputs give

    Returns (tuple[str, str]): ("same" | "noise" | "stale" | "missing", a message).
    """
    words = NUMBER.split(expected)
    pattern = r"(-?\d[\d,]*(?:\.\d+)?)".join(re.escape(w) for w in words)
    matches = list(re.finditer(pattern, text))
    if not matches:
        return "missing", f"no phrase like {expected!r}"
    wanted = NUMBER.findall(expected)
    if any(list(m.groups()) == wanted for m in matches):
        return "same", ""
    found = matches[0]
    pairs = list(zip(found.groups(), wanted, strict=True))
    gaps = [
        abs(float(written.replace(",", "")) - float(want.replace(",", "")))
        > noise_bound(want)
        for written, want in pairs
    ]
    message = f"README: {found.group(0)!r}; outputs: {expected!r}"
    return ("stale" if any(gaps) else "noise"), message


def check_phrases(text: str, expected: list[str]) -> None:
    """
    Fail on phrases that are gone or stale; warn on rounding-level differences.

    Inputs:
        text (str): the document, whitespace collapsed
        expected (list[str]): the phrases with the numbers the outputs give

    Returns (None): fails, listing them, on missing or stale phrases.
    """
    results = [compare_phrase(text, phrase) for phrase in expected]
    for kind, message in results:
        if kind == "noise":
            warnings.warn(f"rounding-level difference: {message}", stacklevel=2)
    bad = [message for kind, message in results if kind in ("missing", "stale")]
    assert not bad, "README is stale:\n" + "\n".join(bad)


def readme_update_numbers() -> list[str]:
    """
    Every update number the README states, formatted as the README writes it.

    Inputs:
        None

    Returns (list[str]): the strings the README's Update section must contain.
    """
    s = pd.read_csv(SUMMARY_PATH, index_col="statistic")["value"]
    t7 = pd.read_csv(TABLE7_PATH).set_index(["side", "parameter"])
    t1 = pd.read_csv(TABLE1_PATH).set_index(["measure", "side", "move"])
    p = pd.read_csv(P_TAILS_PATH).set_index(["side", "parameter"])["estimate"]
    falls_20 = t1.loc[("Q", "left", 0.2)]
    return [
        f"{s['n_option_days']:,.0f} option days",
        f"median {s['median_bus_days']:.0f} business days",
        f"correlation {s['vix_correlation']:.3f}, median ratio {s['vix_median_ratio']:.3f}",
        (
            f"{s['lt_peak_ratio_volatility_spike']:.1f}x (Feb 2018), "
            f"{s['lt_peak_ratio_covid_crash']:.1f}x (Mar 2020), "
            f"{s['lt_peak_ratio_carry_trade_unwind']:.1f}x (Aug 2024)"
        ),
        f"xi is {s['xi_left']:.3f} on the left and {s['xi_right']:.3f} on the right",
        f"intensity beyond 7.5% is {s['rate_left']:.3f} on the left and {s['rate_right']:.3f} on the right",
        (
            f"{s['xi_left']:.3f} on the left in our update against the paper's "
            f"{t7.loc[('left', 'xi'), 'paper']:.3f} (our replication: "
            f"{t7.loc[('left', 'xi'), 'replication']:.3f})"
        ),
        (
            f"{s['xi_right']:.3f} on the right against the paper's "
            f"{t7.loc[('right', 'xi'), 'paper']:.3f} (replication: "
            f"{t7.loc[('right', 'xi'), 'replication']:.3f})"
        ),
        f"xi {p[('left', 'xi')]:.2f} left, {p[('right', 'xi')]:.2f} right",
        f"at least {s['min_q_to_p_falls']:,.0f} times the P ones",
        (
            f"Falls beyond 20%: {falls_20['update']:.3f} a year under Q "
            f"(replication {falls_20['replication']:.3f}, paper {falls_20['paper']:.3f})"
        ),
        (
            f"a mean of {100 * s['mean_erp']:.1f}% over the update, against "
            f"{100 * s['mean_erp_replication']:.1f}% in our replication sample"
        ),
        (
            f"mean ERP(k) {100 * s['mean_erp']:.1f}% (Oct 2003 - Dec 2008: "
            f"{100 * s['mean_erp_replication']:.1f}%), median {100 * s['median_erp']:.1f}%, "
            f"positive on {100 * s['share_erp_positive']:.1f}% of days"
        ),
        f"mean VRP(k) {s['mean_vrp']:.3f}, negative every day",
        (
            f"peaks {s['erp_peak_ratio_volatility_spike']:.1f}x, "
            f"{s['erp_peak_ratio_covid_crash']:.1f}x and "
            f"{s['erp_peak_ratio_carry_trade_unwind']:.1f}x the 90th percentile"
        ),
        f"{100 * s['erp_p_to_q']:.2f}% (ERP) and {100 * s['vrp_p_to_q']:.2f}% (VRP)",
        f"Re-estimated: mean ERP(k) {100 * s['mean_erp_reestimated']:.1f}%",
    ]


def figure6_update_numbers() -> list[str]:
    """
    Figure 6's update statistics, formatted as the README writes them (twice).

    Inputs:
        None

    Returns (list[str]): the strings the README must contain.
    """
    tod = load_p_panel(update=True).tod
    f6 = figure6_summary(figure6_data(tod, pd.read_csv(PAPER_CURVE_PATH)))
    shape = (
        f"first bar {f6['open_tod']:.2f}, midday low {f6['midday_min']:.2f}, "
        f"correlation with the paper's curve {f6['correlation']:.2f}"
    )
    return [shape, f"mean TOD {f6['mean_tod']:.3f}"]


def test_readme_update_section_states_the_current_numbers() -> None:
    """
    The README's Update section states each update number as the outputs give it.

    Inputs:
        None

    Returns (None): fails on a stale or missing phrase; warns on rounding-level noise.
    """
    require(SUMMARY_PATH, TABLE7_PATH, TABLE1_PATH, P_TAILS_PATH)
    section = update_section(README.read_text())
    check_phrases(section, readme_update_numbers())
    assert "LT^Q exceeds RT^Q on every update day" in section
    s = pd.read_csv(SUMMARY_PATH, index_col="statistic")["value"]
    for share, claim in [
        (s["share_lt_above_rt"], "LT^Q exceeds RT^Q on every update day"),
        (s["share_vrp_negative"], "VRP(k) negative every day"),
    ]:
        if share < 1:
            warnings.warn(f"README says {claim!r}; outputs: {share:.2%}", stacklevel=1)


def test_readme_states_the_current_figure6_update() -> None:
    """
    The README states Figure 6's update statistics as the P panel gives them.

    Inputs:
        None

    Returns (None): fails on a stale or missing phrase; warns on rounding-level noise.
    """
    require(DATA_DIR / "p_panel_update" / "tod_factor.parquet")
    check_phrases(" ".join(README.read_text().split()), figure6_update_numbers())


@pytest.mark.parametrize("path", [README, CHARTBOOK], ids=lambda p: p.name)
def test_dates_name_the_current_update_end(path: Path) -> None:
    """
    Every month-dated range into the update ends at UPDATE_END_DATE's month.

    Inputs:
        path (Path): the README or chartbook.toml

    Returns (None): fails on a range that ends in another month, e.g. after a
    change of UPDATE_END_DATE.
    """
    end = UPDATE.data_end
    ends = {
        pd.Timestamp(re.sub(r"\.|,", "", e).replace("Sept", "Sep"))
        for e in RANGE_INTO_UPDATE.findall(" ".join(path.read_text().split()))
    }
    assert ends, f"{path.name} names no update end date"
    stale = sorted(e for e in ends if e.to_period("M") != end.to_period("M"))
    assert not stale, f"{path.name} has ranges ending {stale}, not {end:%b %Y}"
    if path == README:
        assert f"{end:%B} {end.day}, {end:%Y}" in path.read_text()


def update_data_check_numbers() -> list[str]:
    """
    The update bars' data-test values, formatted as the README's P section writes them.

    Inputs:
        None

    Returns (list[str]): the strings the README must contain.
    """
    s = pd.read_csv(SUMMARY_PATH, index_col="statistic")["value"]
    return [
        f"the largest 5-minute move is {100 * s['max_five_minute_move']:.1f}%",
        (
            f"TAQ's close is within {100 * s['taq_crsp_median_gap']:.2f}% (median) and "
            f"{100 * s['taq_crsp_max_gap']:.2f}% (max) of CRSP's"
        ),
        f"is {s['anchor_rv_multiple']:.0f} times the median day",
    ]


def test_readme_states_the_current_update_data_checks() -> None:
    """
    The README's "Update data" line states what test_p_update.py's checks measure.

    Inputs:
        None

    Returns (None): fails on a stale or missing phrase; warns on rounding-level noise.
    """
    require(SUMMARY_PATH)
    check_phrases(" ".join(README.read_text().split()), update_data_check_numbers())
