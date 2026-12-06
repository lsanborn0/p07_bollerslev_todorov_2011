"""
Unit tests for the sensitivity of the P tail estimates to the window and the
truncation level (p_tail_sensitivity.py), and for the jump-conditioned variant
of the estimation panel it relies on (estimate_p_tails.estimation_panel).

Everything runs on small synthetic inputs, so these run in CI.
"""

import numpy as np
import pandas as pd
import pytest

from estimate_p_tails import estimate_p_tail_parameters, estimation_panel
from p_tail_sensitivity import (
    RATE_FLOOR,
    gpd_share,
    plot_by_window,
    plot_by_window_html,
    plot_sensitivity,
    plot_sensitivity_html,
    sensitivity_grid,
)
from tail_integrals import gpd_survival, psi


def tiny_panel() -> tuple[pd.DataFrame, pd.DataFrame]:
    """
    Three days; on days 2 and 3 some 5-minute moves exceed 0.6%.

    Day 2: +0.8% (its jump threshold alpha is 1%, so not a jump), +0.9% (alpha
    0.5%, a jump) and -0.7% (alpha 0.5%, a jump). Day 3: -0.8% (alpha 1%, not a jump).

    Returns (tuple[pd.DataFrame, pd.DataFrame]): the daily table (date, cv, rv,
    r_on_sq; decimal) and the increments (date, r, alpha).
    """
    dates = pd.to_datetime(["2005-03-01", "2005-03-02", "2005-03-03"])
    daily = pd.DataFrame(
        {"date": dates, "cv": 1e-4, "rv": 1.2e-4, "r_on_sq": [None, 3e-5, 3e-5]}
    )
    increments = pd.DataFrame(
        {
            "date": dates[[0, 1, 1, 1, 1, 2, 2]],
            "r": [0.001, 0.008, 0.009, -0.007, 0.001, -0.008, 0.002],
            "alpha": [0.005, 0.010, 0.005, 0.005, 0.005, 0.010, 0.005],
        }
    )
    return daily, increments


def test_jump_conditioned_panel_keeps_only_moves_beyond_their_jump_threshold() -> None:
    """
    The paper's method counts every move beyond 0.6%; the variant only those also
    beyond alpha_{t,i}.

    Returns (None): asserts; fails the test otherwise.
    """
    daily, increments = tiny_panel()
    paper, paper_exceed = estimation_panel(
        daily, increments, "2005-01-01", "2005-12-31"
    )
    variant, variant_exceed = estimation_panel(
        daily, increments, "2005-01-01", "2005-12-31", jump_conditioned=True
    )
    assert paper["n_right"].tolist() == [2, 0]
    assert paper["n_left"].tolist() == [1, 1]
    assert variant["n_right"].tolist() == [1, 0]
    assert variant["n_left"].tolist() == [1, 0]
    assert len(variant_exceed["right"]) == 1 and len(paper_exceed["right"]) == 2


def test_a_window_keeps_its_first_day_when_the_day_before_is_in_the_panel() -> None:
    """
    A window that starts after the panel does (e.g. Jan 2009 on the joined panel)
    keeps its first day, with CV_{t-1} from the day before the window; only the
    panel's very first day, which has no previous day, is dropped.

    Returns (None): asserts; fails the test otherwise.
    """
    daily, increments = tiny_panel()
    daily = daily.assign(cv=[1e-4, 2e-4, 3e-4])
    panel, _ = estimation_panel(daily, increments, "2005-03-02", "2005-12-31")
    assert panel.index.tolist() == list(pd.to_datetime(["2005-03-02", "2005-03-03"]))
    assert panel["cv_lag"].tolist() == pytest.approx([1.0, 2.0])
    whole, _ = estimation_panel(daily, increments, "2005-01-01", "2005-12-31")
    assert whole.index.min() == pd.Timestamp("2005-03-02")


def simulated_panel(
    n_days: int = 1500, seed: int = 7
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """
    Daily CV and 5-minute moves beyond 0.4% with GPD sizes; every fourth move sits
    inside its jump threshold (alpha = 100%), the rest beyond it (alpha = 0).

    Inputs:
        n_days (int): trading days
        seed (int): random seed

    Returns (tuple[pd.DataFrame, pd.DataFrame]): daily (date, cv, rv, r_on_sq;
    decimal) and increments (date, r, alpha).
    """
    rng = np.random.default_rng(seed)
    dates = pd.bdate_range("2004-01-01", periods=n_days)
    cv = 1e-4 * np.exp(0.3 * rng.standard_normal(n_days))
    rows = []
    for sign in (1, -1):
        counts = rng.poisson(0.05 + 0.05 * cv * 1e4)
        for t in np.nonzero(counts)[0]:
            excess = 0.002 / 0.3 * ((1 - rng.uniform(size=counts[t])) ** -0.3 - 1)
            rows += [(dates[t], sign * (0.004 + x)) for x in excess]
    increments = pd.DataFrame(rows, columns=["date", "r"])
    increments["alpha"] = np.where(np.arange(len(increments)) % 4 == 0, 1.0, 0.0)
    daily = pd.DataFrame({"date": dates, "cv": cv, "rv": cv * 1.2, "r_on_sq": cv * 0.3})
    return daily, increments


WINDOWS = pd.DataFrame(
    {
        "window": ["All", "Last 100 days"],
        "start": pd.to_datetime(["2004-01-01", "2009-08-01"]),
        "end": pd.to_datetime(["2009-12-31", "2009-12-31"]),
    }
)


def test_grid_fits_each_window_threshold_and_method() -> None:
    """
    One row per window, truncation level and method. Counts fall as the level
    rises, cells with too few moves are left empty, and the paper's method at
    0.6% equals the direct estimate.

    Returns (None): asserts; fails the test otherwise.
    """
    daily, increments = simulated_panel()
    moves = [0.005, 0.006, 0.008]
    grid = sensitivity_grid(daily, increments, WINDOWS, moves, standard_errors=False)
    assert len(grid) == 2 * 3 * 2  # windows x levels x methods
    full = grid[(grid["window"] == "All") & (grid["method"] == "paper")]
    assert full["n_left"].is_monotonic_decreasing
    variant = grid[(grid["window"] == "All") & (grid["method"] == "jump_conditioned")]
    assert (variant["n_right"].to_numpy() < full["n_right"].to_numpy()).all()
    short = grid[grid["window"] == "Last 100 days"]
    assert short["xi_left"].isna().all()  # too few moves to fit a tail
    direct = estimate_p_tail_parameters(
        daily, increments, "2004-01-01", "2009-12-31", standard_errors=False
    ).set_index(["side", "parameter"])["estimate"]
    at_06 = full.set_index("move").loc[0.006]
    assert at_06["xi_left"] == pytest.approx(direct[("left", "xi")])
    assert at_06["xi_right"] == pytest.approx(direct[("right", "xi")])


def test_intensity_beyond_10_percent_is_the_yearly_rate_times_the_gpd_share() -> None:
    """
    The yearly intensity of falls beyond 10% is 252 (a + b mean CV / (1 - pi)),
    the full-day rate, times the fitted GPD's share of jumps beyond a 10% fall.

    Returns (None): asserts; fails the test otherwise.
    """
    daily, increments = simulated_panel()
    grid = sensitivity_grid(
        daily, increments, WINDOWS.iloc[:1], [0.006], standard_errors=False
    )
    row = grid[grid["method"] == "paper"].iloc[0]
    est = estimate_p_tail_parameters(
        daily, increments, "2004-01-01", "2009-12-31", standard_errors=False
    )
    p = est.set_index(["side", "parameter"])["estimate"]
    full_day_cv = est.attrs["mean_cv"] / (1 - p[("both", "pi")])
    rate = 252 * (p[("left", "a")] + p[("left", "b")] * full_day_cv)
    xi, sigma = p[("left", "xi")], p[("left", "sigma")]
    share = (1 + xi * (psi(0.10, "left") - np.exp(0.006)) / sigma) ** (-1 / xi)
    expected = rate * share
    assert row["intensity_left_10"] == pytest.approx(expected)


def test_gpd_share_handles_thin_and_bounded_tails() -> None:
    """
    For 0 < xi < 1 the share equals tail_integrals.gpd_survival; xi = 0 is the
    exponential; for xi < 0 the share is 0 beyond the end point sigma / |xi|.

    Returns (None): asserts; fails the test otherwise.
    """
    assert gpd_share(0.01, 0.3, 0.002) == pytest.approx(
        float(gpd_survival(0.01, 0.0, 0.3, 0.002))
    )
    assert gpd_share(0.004, 0.0, 0.002) == pytest.approx(np.exp(-2))
    assert gpd_share(0.001, -0.5, 0.002) == pytest.approx(0.75**2)  # (1 - 0.25)^2
    assert gpd_share(0.005, -0.5, 0.002) == 0.0  # beyond the end point 0.004


def data_lines(ax) -> dict:
    """
    The lines of a panel that carry a method's estimates (tagged with its gid).

    Inputs:
        ax (matplotlib.axes.Axes): a panel of the figure

    Returns (dict): method -> its Line2D.
    """
    return {line.get_gid(): line for line in ax.get_lines() if line.get_gid()}


def test_figure_shows_xi_the_10_percent_rate_and_each_tails_move_count() -> None:
    """
    Per tail, against the truncation level: xi, the yearly rate of moves beyond
    10% (log scale) and the number of moves fitted (log scale), for the first
    window only. Each method has its own color and its own +-2 s.e. drawn on xi,
    every marker is filled, the count panels use each tail's own count, rates
    below RATE_FLOOR (0 for a bounded tail) are drawn at the floor, and the
    paper's values and 0.6% cutoff are labelled on the chart.

    Returns (None): asserts; fails the test otherwise.
    """
    daily, increments = simulated_panel()
    grid = sensitivity_grid(daily, increments, WINDOWS, [0.005, 0.006, 0.008])
    grid.loc[grid["move"] == 0.008, "intensity_left_10"] = 0.0  # a bounded tail
    fig = plot_sensitivity(grid)
    xi_down, xi_up, rate_down, rate_up, n_down, n_up = fig.axes
    scales = [ax.get_yscale() for ax in fig.axes]
    assert scales == ["linear", "linear", "log", "log", "log", "log"]
    baseline = grid[grid["window"] == "All"]
    for ax, column in [(n_down, "n_left"), (n_up, "n_right"),
                       (rate_down, "intensity_left_10"),
                       (rate_up, "intensity_right_10")]:  # fmt: skip
        for method, line in data_lines(ax).items():
            cells = baseline[baseline["method"] == method]
            expected = cells[column]
            if column.startswith("intensity"):
                expected = expected.dropna().clip(lower=RATE_FLOOR)
            assert list(line.get_ydata()) == pytest.approx(expected.tolist())
    for ax in fig.axes:
        lines = data_lines(ax)
        assert set(lines) == {"paper", "jump_conditioned"}
        colors = [line.get_color() for line in lines.values()]
        assert len(set(colors)) == 2  # one color per method
        for line in lines.values():
            assert line.get_markerfacecolor() == line.get_color()  # no hollow points
        vertical_at = [line.get_xdata()[0] for line in ax.get_lines()]
        assert 0.6 in vertical_at  # the paper's level, in percent
    for ax in (xi_down, xi_up):
        uncertainty = {c.get_gid() for c in ax.collections}
        assert {"paper_se", "jump_conditioned_se"} <= uncertainty
    for ax in (xi_down, xi_up, rate_down, rate_up):
        labels = " ".join(t.get_text() for t in ax.texts)
        assert "Paper" in labels and "0.6%" in labels
    legend = " ".join(t.get_text() for t in fig.legends[0].get_texts())
    assert "paper's method" in legend.lower() and "jump-conditioned" in legend
    assert "bounded" in legend  # what the triangles at the rate floor mean
    assert "Last 100 days" not in legend


def test_interactive_figure_has_xi_rate_and_count_traces_per_method_and_tail() -> None:
    """
    The plotly version (for the ChartBook site) draws each method's xi, rate
    beyond 10% and move count for each tail; the variant's xi carries +-2 s.e.
    bars; the paper's values and the 0.6% cutoff are labelled; and the log panels
    span their data.

    Returns (None): asserts; fails the test otherwise.
    """
    daily, increments = simulated_panel()
    grid = sensitivity_grid(daily, increments, WINDOWS, [0.005, 0.006, 0.008])
    fig = plot_sensitivity_html(grid)
    data_traces = [t for t in fig.data if t.meta == "data"]
    assert len(data_traces) == 2 * 2 * 3  # methods x tails x (xi, rate, count)
    colors = {t.legendgroup: t.line.color for t in data_traces}
    assert len(set(colors.values())) == 2  # one color per method
    variant_xi = [t for t in data_traces
                  if t.legendgroup == "jump_conditioned" and t.yaxis in ("y", "y2")]  # fmt: skip
    assert all(t.error_y.array is not None for t in variant_xi)
    labels = " ".join(a.text for a in fig.layout.annotations)
    assert "Paper: ξ" in labels and "per year" in labels and "0.6%" in labels
    legend = [t.name for t in fig.data if t.showlegend is not False]
    assert any("Paper's estimate" in name for name in legend)
    assert any("Jump-conditioned: ±2" in name for name in legend)
    # On a log axis, plotly.js takes the range and annotations in log10 units but
    # shapes in data units: the log panels must span their data, and the
    # reference lines and their labels must fall inside them.
    baseline = grid[grid["window"] == "All"]
    for name, columns in [("y3", ["intensity_left_10"]), ("y4", ["intensity_right_10"]),
                          ("y5", ["n_left"]), ("y6", ["n_right"])]:  # fmt: skip
        axis = fig.layout[name.replace("y", "yaxis")]
        assert axis.type == "log"
        assert axis.exponentformat == "power"  # 10^-6, not plotly's SI "1µ"
        low, high = axis.range
        values = np.clip(baseline[columns].dropna().to_numpy(), RATE_FLOOR, None)
        assert low <= np.log10(values.min()) and np.log10(values.max()) <= high
        shapes = [s for s in fig.layout.shapes if s.yref == name]
        assert shapes and all(10**low <= s.y1 <= 10**high for s in shapes)
        notes = [a for a in fig.layout.annotations if a.yref == name]
        assert all(low <= a.y <= high for a in notes)


def test_window_figure_shows_xi_and_the_10_percent_rate_at_06_for_each_window() -> None:
    """
    At the paper's 0.6% cutoff, one row per window: xi (+-2 standard errors) and
    the yearly rate of moves beyond 10% (log scale), per tail and method. A window
    with too few moves to fit is still listed, and says so.

    Returns (None): asserts; fails the test otherwise.
    """
    daily, increments = simulated_panel()
    grid = sensitivity_grid(daily, increments, WINDOWS, [0.005, 0.006])
    fig = plot_by_window(grid)
    xi_down, xi_up, rate_down, rate_up = fig.axes
    assert [ax.get_xscale() for ax in fig.axes] == ["linear", "linear", "log", "log"]
    at_06 = grid[grid["move"] == 0.006]
    for ax in (xi_down, rate_down):  # the rows are shared; names on the left
        assert [t.get_text() for t in ax.get_yticklabels()] == WINDOWS[
            "window"
        ].tolist()
    for ax, column in [(xi_down, "xi_left"), (xi_up, "xi_right"),
                       (rate_down, "intensity_left_10"),
                       (rate_up, "intensity_right_10")]:  # fmt: skip
        lines = data_lines(ax)
        assert set(lines) == {"paper", "jump_conditioned"}
        assert len({line.get_color() for line in lines.values()}) == 2
        for method, line in lines.items():
            fitted = at_06[at_06["method"] == method][column].dropna()
            if column.startswith("intensity"):
                fitted = fitted.clip(lower=RATE_FLOOR)
            assert sorted(line.get_xdata()) == pytest.approx(sorted(fitted))
    for ax in (xi_down, xi_up):
        assert {c.get_gid() for c in ax.collections} >= {
            "paper_se",
            "jump_conditioned_se",
        }
        notes = " ".join(t.get_text() for t in ax.texts)
        assert "too few" in notes  # the 100-day window cannot be fitted
        assert "Paper" in notes


def test_interactive_window_figure_has_xi_and_rate_per_method_and_tail() -> None:
    """
    The plotly version of the window figure: per method and tail, one xi trace
    (with +-2 s.e. bars) and one rate trace (log axis spanning its points). Each
    window is a row, first on top, with the two methods side by side in it; each
    point sits at its own value (rates below RATE_FLOOR at the floor, as
    triangles; xi never as a triangle); the paper's values are in the panel
    titles, so no label covers a title.

    Returns (None): asserts; fails the test otherwise.
    """
    daily, increments = simulated_panel()
    grid = sensitivity_grid(daily, increments, WINDOWS, [0.005, 0.006])
    grid.loc[grid["method"] == "jump_conditioned", "xi_left"] -= 1  # xi < 0 here
    grid.loc[grid["method"] == "jump_conditioned", "intensity_left_10"] = 1e-12
    fig = plot_by_window_html(grid)
    assert fig.layout.scattermode != "group"  # it shifts points along the value axis
    data_traces = [t for t in fig.data if t.meta == "data"]
    assert len(data_traces) == 2 * 2 * 2  # methods x tails x (xi, rate)
    assert len({t.marker.color for t in data_traces}) == 2
    at_06 = grid[np.isclose(grid["move"], 0.006)]
    rows = {w: i for i, w in enumerate(WINDOWS["window"])}
    for t in data_traces:
        side = "left" if t.xaxis in ("x", "x3") else "right"
        column = f"xi_{side}" if t.xaxis in ("x", "x2") else f"intensity_{side}_10"
        cells = at_06[at_06["method"] == t.legendgroup].set_index("window")
        expected = cells[column].reindex(WINDOWS["window"])
        if column.startswith("intensity"):
            expected = expected.clip(lower=RATE_FLOOR)
        got = [np.nan if v is None else v for v in t.x]
        assert got == pytest.approx(expected.tolist(), nan_ok=True)
        positions = np.array(t.y) - np.array([rows[w] for w in WINDOWS["window"]])
        assert np.allclose(positions, positions[0]) and positions[0] != 0
        symbols = t.marker.symbol
        symbols = [symbols] if isinstance(symbols, str) else list(symbols)
        if column.startswith("xi"):
            assert set(symbols) == {"circle"}
            assert t.error_x.array is not None
    offsets = {t.legendgroup: t.y[0] for t in data_traces}  # row 0's position
    assert offsets["paper"] != offsets["jump_conditioned"]  # side by side
    variant_rate = next(
        t
        for t in data_traces
        if t.legendgroup == "jump_conditioned" and t.xaxis == "x3"
    )
    assert "triangle-left" in list(variant_rate.marker.symbol)
    axis = fig.layout.yaxis
    assert axis.autorange == "reversed"  # first window on top
    assert list(axis.ticktext) == WINDOWS["window"].tolist()
    assert list(axis.tickvals) == list(range(len(WINDOWS)))
    titles = [a.text for a in fig.layout.annotations if a.yref == "paper"]
    assert sum("paper" in title.lower() for title in titles) == 4
    notes = " ".join(a.text for a in fig.layout.annotations)
    assert "too few" in notes
    for name in ("xaxis3", "xaxis4"):
        axis = fig.layout[name]
        assert axis.type == "log" and axis.exponentformat == "power"
    for t in [t for t in data_traces if t.xaxis in ("x3", "x4")]:
        axis = fig.layout[t.xaxis.replace("x", "xaxis")]
        values = [v for v in t.x if v is not None]
        assert all(axis.range[0] <= np.log10(v) <= axis.range[1] for v in values)


def test_update_windows_end_on_the_update_end_date() -> None:
    """
    The windows after 2008 end on UPDATE_END_DATE, and their labels say so.

    Returns (None): asserts; fails the test otherwise.
    """
    from p_tail_sensitivity import FULL_WINDOW, WINDOWS
    from pull_taq import UPDATE_END_DATE

    end = pd.Timestamp(UPDATE_END_DATE)
    after = WINDOWS[WINDOWS["end"] > pd.Timestamp("2019-12-31")]
    assert len(after) == 3
    assert (after["end"] == end).all()
    assert all(label.endswith(f"{end:%b %Y}") for label in after["window"])
    assert FULL_WINDOW in after["window"].tolist()
