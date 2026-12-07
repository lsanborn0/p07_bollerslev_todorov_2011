"""
Unit tests for update_exhibits.py: the update's tables next to the paper and the replication.
"""

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import pytest

from update_exhibits import (
    EVENT_WINDOWS,
    EVENTS,
    compare_samples,
    date_macros,
    figure1_update_html,
    figure2_update_html,
    figure6_update_data,
    figure6_update_html,
    latex_macros,
    plot_figure1_update,
    plot_figure2_update,
    plot_figure6_update,
    spy_data_checks,
    table1_update_latex,
    table7_update_latex,
    update_summary,
)


def table7_like(estimates: list[float]) -> pd.DataFrame:
    """
    A two-row frame in the format of table7_q_tail_parameters.csv.

    Inputs:
        estimates (list[float]): the two estimates (left xi, right xi)

    Returns (pd.DataFrame): side, parameter, estimate, std_error, paper_estimate, paper_std_error.
    """
    return pd.DataFrame(
        {
            "side": ["left", "right"],
            "parameter": ["xi", "xi"],
            "estimate": estimates,
            "std_error": [0.01, 0.02],
            "paper_estimate": [0.2581, 0.0793],
            "paper_std_error": [0.0282, 0.0147],
        }
    )


def test_paper_replication_and_update_side_by_side() -> None:
    """
    One row per key: the paper's value, the replication's and the update's, with s.e.

    Returns (None): asserts; fails the test otherwise.
    """
    replication = table7_like([0.28, 0.10])
    update = table7_like([0.31, 0.12]).iloc[::-1]  # row order must not matter
    out = compare_samples(
        replication,
        update,
        keys=["side", "parameter"],
        value="estimate",
        paper=("paper_estimate", "paper_std_error"),
    )
    left = out.set_index(["side", "parameter"]).loc[("left", "xi")]
    assert left["paper"] == 0.2581 and left["paper_std_error"] == 0.0282
    assert left["replication"] == 0.28 and left["replication_std_error"] == 0.01
    assert left["update"] == 0.31 and left["update_std_error"] == 0.01
    assert out["side"].tolist() == ["left", "right"]  # the replication's order


def test_rows_must_match_between_samples() -> None:
    """
    A row in one sample and not the other is an error, not a silent gap.

    Returns (None): asserts; fails the test otherwise.
    """
    replication = table7_like([0.28, 0.10])
    update = table7_like([0.31, 0.12]).iloc[:1]
    with pytest.raises(ValueError, match="right"):
        compare_samples(
            replication,
            update,
            keys=["side", "parameter"],
            value="estimate",
            paper=("paper_estimate", "paper_std_error"),
        )


def comparison_of(table: pd.DataFrame, keys: list[str], value: str) -> pd.DataFrame:
    """
    A comparison table of a frame with itself, shifted by 0.01 in the update.

    Inputs:
        table (pd.DataFrame): a replication-format table
        keys (list[str]): its row keys
        value (str): its estimate column

    Returns (pd.DataFrame): compare_samples output.
    """
    update = table.assign(**{value: table[value] + 0.01})
    paper = (
        ("paper_estimate", "paper_std_error")
        if value == "estimate"
        else ("paper", "paper_std_error")
    )
    return compare_samples(table, update, keys=keys, value=value, paper=paper)


def test_table7_update_has_three_estimates_per_parameter() -> None:
    """
    Table 7's update: one row per parameter, paper | replication | update, with
    the samples named in the header.

    Returns (None): asserts; fails the test otherwise.
    """
    rows = [
        (side, name) for side in ("left", "right") for name in ("xi", "sigma", "rate")
    ]
    table = pd.DataFrame(
        {
            "side": [r[0] for r in rows],
            "parameter": [r[1] for r in rows],
            "estimate": [0.28, 0.05, 1.0, 0.10, 0.02, 0.5],
            "std_error": [0.02] * 6,
            "paper_estimate": [0.2581, 0.0497, 0.9888, 0.0793, 0.0238, 0.5551],
            "paper_std_error": [0.0282, 0.0021, 0.0525, 0.0147, 0.0010, 0.0443],
        }
    )
    tex = table7_update_latex(
        comparison_of(table, ["side", "parameter"], "estimate"),
        "Jan 1996 -- Jun 2007",
        "Jan 1996 -- Aug 2025",
    )
    assert "Jan 1996 -- Jun 2007" in tex and "Jan 1996 -- Aug 2025" in tex
    body = [line for line in tex.splitlines() if line.startswith("$")]
    assert len(body) == 6
    first = body[0]  # left xi: paper, replication, update
    assert "0.2581 & 0.0282 & 0.2800 & 0.0200 & 0.2900 & 0.0200" in first


def test_table1_update_has_a_panel_per_measure() -> None:
    """
    Table 1's update: a panel for Q and one for P, each paper | replication | update,
    with intensities below 1e-4 in scientific notation.

    Returns (None): asserts; fails the test otherwise.
    """
    rows = [
        (m, side, move)
        for m in ("Q", "P")
        for side in ("right", "left")
        for move in (0.075, 0.10, 0.20)
    ]
    table = pd.DataFrame(
        {
            "measure": [r[0] for r in rows],
            "side": [r[1] for r in rows],
            "move": [r[2] for r in rows],
            "intensity": [0.5] * 6 + [0.00002] * 6,
            "std_error": [0.05] * 12,
            "paper": [0.55] * 12,
            "paper_std_error": [0.04] * 12,
        }
    )
    tex = table1_update_latex(
        comparison_of(table, ["measure", "side", "move"], "intensity"),
        {"Q": "Q", "P": "P"},
    )
    assert "Panel A" in tex and "Panel B" in tex
    assert tex.count(r"\\") >= 12 + 2
    assert r"2.0 \times 10^{-5}" in tex


def measures_1996_2025() -> pd.DataFrame:
    """
    Synthetic daily measures over both samples, with a spike in March 2020.

    Returns (pd.DataFrame): date, RT, LT, QV.
    """
    dates = pd.bdate_range("1996-01-02", "2025-08-29")
    lt = np.full(len(dates), 0.04)
    lt[dates == pd.Timestamp("2020-03-16")] = 0.95  # far above the paper's 60% axis
    return pd.DataFrame({"date": dates, "RT": 0.01, "LT": lt, "QV": 0.04})


def test_figure1_update_marks_the_update_and_never_clips() -> None:
    """
    Figure 1 over both samples: three panels, the update shaded from its first
    day, the events marked, and every value inside the axes.

    Returns (None): asserts; fails the test otherwise.
    """
    update_start = pd.Timestamp("2009-01-01")
    fig = plot_figure1_update(measures_1996_2025(), update_start)
    axes = fig.axes
    assert len(axes) == 3
    lt_axis = axes[1]
    assert lt_axis.get_ylim()[1] >= 95  # the March 2020 spike, in percent
    for ax in axes:
        spans = [p for p in ax.patches if p.get_x() > 0]
        starts = [matplotlib.dates.num2date(p.get_x()).date() for p in spans]
        assert update_start.date() in starts
    labels = " ".join(t.get_text() for t in axes[0].texts)
    assert all(name in labels for name in EVENTS)
    plt.close(fig)


def premia_like(dates: pd.DatetimeIndex, erp: float) -> pd.DataFrame:
    """
    Synthetic premia with constant 22-day averages.

    Inputs:
        dates (pd.DatetimeIndex): the days
        erp (float): the ERP(k) level

    Returns (pd.DataFrame): date, erp_ma22, vrp_ma22.
    """
    return pd.DataFrame({"date": dates, "erp_ma22": erp, "vrp_ma22": -0.02})


def test_figure2_update_shows_fixed_and_reestimated_premia() -> None:
    """
    Figure 2 over both samples: ERP(k) and VRP(k), the fixed-parameter premia
    solid and the re-estimated ones dashed, both labeled, the update shaded.

    Returns (None): asserts; fails the test otherwise.
    """
    dates = pd.bdate_range("2003-11-03", "2025-08-29")
    update_start = pd.Timestamp("2009-01-01")
    fig = plot_figure2_update(
        premia_like(dates, 0.05), premia_like(dates, 0.06), update_start
    )
    assert len(fig.axes) == 2
    for ax in fig.axes:
        styles = {line.get_label(): line.get_linestyle() for line in ax.lines}
        fixed = [k for k in styles if k.startswith("Parameters fixed")]
        reestimated = [k for k in styles if k.startswith("Re-estimated")]
        assert len(fixed) == 1 and len(reestimated) == 1
        assert styles[fixed[0]] == "-" and styles[reestimated[0]] == "--"
        starts = [p.get_x() for p in ax.patches]
        assert matplotlib.dates.date2num(update_start) in starts
    assert fig.axes[0].get_legend() is not None
    plt.close(fig)


def tod_like(level: float) -> pd.DataFrame:
    """
    A synthetic time-of-day table: 80 increments from 09:40 ET.

    Inputs:
        level (float): the factor's value at the open (decays to 1)

    Returns (pd.DataFrame): bar, time_et, time_cst, tod.
    """
    times = pd.date_range("2000-01-01 09:40", periods=80, freq="5min")
    tod = 1 + (level - 1) * np.exp(-np.arange(80) / 5)
    return pd.DataFrame(
        {
            "bar": np.arange(1, 81),
            "time_et": times.strftime("%H:%M"),
            "time_cst": (times - pd.Timedelta(hours=1)).strftime("%H:%M"),
            "tod": tod,
        }
    )


def test_figure6_update_compares_three_curves() -> None:
    """
    Figure 6: the paper's curve (dashed), ours on the replication and ours on
    the update, one row per increment and three labeled lines.

    Returns (None): asserts; fails the test otherwise.
    """
    paper = tod_like(2.0).rename(columns={"tod": "tod_paper"})[["bar", "tod_paper"]]
    data = figure6_update_data(tod_like(1.9), tod_like(1.8), paper)
    assert list(data[["tod", "tod_update", "tod_paper"]].iloc[0].round(2)) == [
        1.9,
        1.8,
        2.0,
    ]
    fig = plot_figure6_update(
        data, "Ours: Sep 2003 - Dec 2008", "Ours: Jan 2009 - Aug 2025"
    )
    lines = {
        line.get_label(): line
        for line in fig.axes[0].lines
        if not line.get_label().startswith("_")
    }
    assert len(lines) == 3
    paper_line = [line for label, line in lines.items() if label.startswith("Paper")]
    assert len(paper_line) == 1 and paper_line[0].get_linestyle() != "-"
    assert len({line.get_color() for line in lines.values()}) == 3
    plt.close(fig)


def test_interactive_versions_carry_every_series() -> None:
    """
    The site's charts: Figure 1's three series, Figure 2's fixed and re-estimated
    lines for both premia, Figure 6's three curves; the update shaded on the time charts.

    Returns (None): asserts; fails the test otherwise.
    """
    update_start = pd.Timestamp("2009-01-01")
    f1 = figure1_update_html(measures_1996_2025(), update_start)
    assert [t.name for t in f1.data] == [
        "RT^Q (k = 1.1)",
        "LT^Q (k = 0.9)",
        "sqrt(QV^Q)",
    ]
    dates = pd.bdate_range("2003-11-03", "2025-08-29")
    f2 = figure2_update_html(
        premia_like(dates, 0.05), premia_like(dates, 0.06), update_start
    )
    names = [t.name for t in f2.data]
    assert len(names) == 4 and sum(n.startswith("Parameters fixed") for n in names) == 2
    for fig in (f1, f2):
        assert fig.layout.height is None  # fills the site's fixed 500px frame
        labels = [a for a in fig.layout.annotations if "Update" in str(a.text)]
        assert len(labels) == 1 and pd.Timestamp(labels[0].x) == update_start
        assert any(
            s.type == "rect" and pd.Timestamp(s.x0) == update_start
            for s in fig.layout.shapes
        )
    paper = tod_like(2.0).rename(columns={"tod": "tod_paper"})[["bar", "tod_paper"]]
    data = figure6_update_data(tod_like(1.9), tod_like(1.8), paper)
    f6 = figure6_update_html(data, "Ours: replication", "Ours: update")
    assert len(f6.data) == 3 and f6.layout.height is None


def test_event_windows_are_the_held_up_tests_windows() -> None:
    """
    The exhibits report the spikes over the windows the committed tests check.

    Returns (None): asserts; fails the test otherwise.
    """
    import test_update_held_up

    assert EVENT_WINDOWS == test_update_held_up.EVENT_WINDOWS
    for name, day in EVENTS.items():
        assert any(name in window for window in EVENT_WINDOWS)
        start, end = next(w for k, w in EVENT_WINDOWS.items() if name in k)
        assert pd.Timestamp(start) <= day <= pd.Timestamp(end)


def test_summary_reports_the_held_up_statistics() -> None:
    """
    The summary computes the numbers the README quotes from the update's data.

    Returns (None): asserts; fails the test otherwise.
    """
    dates = pd.bdate_range("2009-01-02", "2025-08-29")
    measures = pd.DataFrame({"date": dates, "RT": 0.01, "LT": 0.04, "QV": 0.04})
    measures.loc[measures.index[:10], "LT"] = 0.005  # 10 days with LT below RT
    measures.loc[measures["date"] == pd.Timestamp("2020-03-16"), "LT"] = 0.40
    premia = pd.DataFrame(
        {
            "date": dates, "erp": 0.05, "vrp": -0.02,
            "erp_q_left": -0.06, "erp_q_right": 0.01, "erp_p_left": 0.0001,
            "erp_p_right": 0.0, "vrp_q_left": 0.02, "vrp_q_right": 0.0,
            "vrp_p_left": 0.0, "vrp_p_right": 0.0,
        }
    )  # fmt: skip
    summary = update_summary(measures, premia)
    assert summary["n_option_days"] == len(dates)
    assert summary["share_lt_above_rt"] == pytest.approx(1 - 10 / len(dates))
    assert summary["lt_peak_ratio_covid_crash"] == pytest.approx(0.40 / 0.04)
    assert summary["mean_erp"] == pytest.approx(0.05)
    assert summary["erp_p_to_q"] == pytest.approx(0.0001 / 0.07)
    assert summary["lt_peak"] == pytest.approx(40)  # annualized percent, as Figure 1


def test_macros_are_latex_commands() -> None:
    """
    Each statistic becomes one LaTeX command, named in letters only.

    Returns (None): asserts; fails the test otherwise.
    """
    tex = latex_macros(
        pd.Series({"share_lt_above_rt": 0.999, "n_option_days": 4191, "q_to_p": 1187.4})
    )
    assert r"\newcommand{\UpdateQToP}{1,187}" in tex  # no exponent in the report
    assert r"\newcommand{\UpdateNOptionDays}{4,191}" in tex


def test_macros_are_formatted_as_the_report_quotes_them() -> None:
    """
    Shares, premia and returns in percent; ratios and parameters at fixed decimals.

    Returns (None): asserts; fails the test otherwise.
    """
    summary = pd.Series(
        {
            "share_lt_above_rt": 1.0,
            "share_erp_positive": 0.99714,
            "mean_erp": 0.06792,
            "erp_p_to_q": 0.001238,
            "taq_crsp_median_gap": 9.62e-05,
            "lt_peak_ratio_covid_crash": 17.957,
            "anchor_rv_multiple": 85.22,
            "xi_right": 0.16990,
            "mean_vrp": -0.024557,
            "tod_open": 1.8712,
        }
    )
    tex = latex_macros(summary)
    for name, text in {
        "ShareLtAboveRt": "100",
        "ShareErpPositive": "99.7",
        "MeanErp": "6.8",
        "ErpPToQ": "0.12",
        "TaqCrspMedianGap": "0.01",
        "LtPeakRatioCovidCrash": "18.0",
        "AnchorRvMultiple": "85",
        "XiRight": "0.170",
        "MeanVrp": r"\ensuremath{-0.025}",
        "TodOpen": "1.87",
    }.items():
        assert rf"\newcommand{{\Update{name}}}{{{text}}}" in tex, name


def test_date_macros_write_long_dates() -> None:
    """
    Each date becomes \\Update<Name>Date, written out as the report's text quotes it.

    Returns (None): asserts; fails the test otherwise.
    """
    tex = date_macros(
        {"end": pd.Timestamp("2025-08-29"), "lt_peak": pd.Timestamp("2020-03-16")}
    )
    assert r"\newcommand{\UpdateEndDate}{August 29, 2025}" in tex
    assert r"\newcommand{\UpdateLtPeakDate}{March 16, 2020}" in tex


def test_spy_data_checks_measure_what_the_update_data_tests_check() -> None:
    """The README quotes these values next to test_p_update.py's thresholds: the
    largest 5-minute move, TAQ's close against CRSP's (CRSP's price taken absolute,
    since a negative price there marks a bid-ask average), and the anchor day's
    realized variance over the median day's."""
    days = pd.to_datetime(["2025-04-07", "2025-04-08", "2025-04-09"])
    moves = [1.02, 1.001, 1.002]  # one move up and back at 10:00 each day
    frames = []
    for day, move in zip(days, moves):
        stamps = pd.date_range(day + pd.Timedelta("9h35min"), periods=81, freq="5min")
        close = np.full(81, 100.0)
        close[5] = 100.0 * move
        frames.append(
            pd.DataFrame({"date": day, "timestamp": stamps, "close": close, "n_trades": 1})
        )
    clean = pd.concat(frames, ignore_index=True)
    gaps = np.array([0.001, -0.002, 0.0005])
    crsp = pd.DataFrame({"date": days, "prc": 100.0 * (1 + gaps) * [1, -1, 1]})

    checks = spy_data_checks(clean, crsp, anchor_day="2025-04-07")

    assert checks["max_five_minute_move"] == pytest.approx(np.log(1.02))
    taq_gaps = np.abs(1 / (1 + gaps) - 1)
    assert checks["taq_crsp_median_gap"] == pytest.approx(np.median(taq_gaps))
    assert checks["taq_crsp_max_gap"] == pytest.approx(taq_gaps.max())
    assert checks["anchor_rv_multiple"] == pytest.approx(
        (np.log(1.02) / np.log(1.002)) ** 2
    )


def test_the_readme_quotes_the_same_spike_day_the_update_tests_check() -> None:
    """update_summary.csv's anchor_rv_multiple is read on test_p_update.py's day."""
    from test_p_update import ANCHOR_DAY
    from update_exhibits import RV_ANCHOR_DAY

    assert RV_ANCHOR_DAY == ANCHOR_DAY
