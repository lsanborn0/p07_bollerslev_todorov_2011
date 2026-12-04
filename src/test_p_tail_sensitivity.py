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
    The yearly intensity of falls beyond 10% is 252 (a + b mean CV) times the
    fitted GPD's share of jumps beyond a 10% fall.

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
    rate = 252 * (p[("left", "a")] + p[("left", "b")] * est.attrs["mean_cv"])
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
