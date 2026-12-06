"""Unit tests for the chart page helpers in chart_text.py."""

import base64

import pandas as pd
import plotly.graph_objects as go

from chart_text import chart_page, long_date


def test_chart_page_fills_the_frame_and_puts_the_caption_below() -> None:
    """
    The page sizes the plot to the window's height (ChartBook's frame is 500 px),
    drops a fixed layout height, and writes each caption line below the plot.

    Returns (None): asserts; fails the test otherwise.
    """
    fig = go.Figure(go.Scatter(x=[1, 2], y=[3, 4])).update_layout(
        title="A chart", height=900
    )
    page = chart_page(fig, "First line, RT<sup>Q</sup> 1.5.<br>Second line.")
    assert "100vh" in page
    assert '"height":900' not in page.replace(" ", "")
    assert page.index("<p>First line, RT<sup>Q</sup> 1.5.</p>") > page.index("plotly")
    assert "<p>Second line.</p>" in page
    assert "<title>A chart</title>" in page
    assert fig.layout.height == 900  # the caller's figure is not modified


def test_chart_page_with_image_opens_on_the_replication_figure(tmp_path) -> None:
    """
    With a PNG, the page embeds it as the first view and hides the interactive plot
    behind a button; the caption still follows both views.

    Returns (None): asserts; fails the test otherwise.
    """
    png = tmp_path / "figure.png"
    png.write_bytes(b"\x89PNG\r\n\x1a\nnot a real image")
    fig = go.Figure(go.Scatter(x=[1, 2], y=[3, 4])).update_layout(title="A chart")
    page = chart_page(fig, "The caption.", image=png)
    encoded = base64.b64encode(png.read_bytes()).decode("ascii")
    assert f'src="data:image/png;base64,{encoded}"' in page
    assert '<div class="view" id="view-figure">' in page
    assert '<div class="view" id="view-interactive" hidden>' in page
    assert page.index("view-figure") < page.index('id="view-interactive"')
    assert page.index("<p>The caption.</p>") > page.index('id="view-interactive"')
    assert "Replication figure" in page and "Interactive" in page


def test_long_date_has_no_leading_zero() -> None:
    """
    long_date writes the day without a leading zero.

    Returns (None): asserts; fails the test otherwise.
    """
    assert long_date(pd.Timestamp("2008-10-01")) == "October 1, 2008"
