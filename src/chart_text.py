"""Helpers shared by the ChartBook chart pages (plot_figure1.py, plot_figure2.py,
and the table pages of table_pages.py).

The ChartBook site shows each chart in a frame of fixed height (500 px), and the
"Full Screen Chart" link opens the same file in a whole window. So a chart page
fills the height of whatever shows it, and its caption (generated from computed
statistics) goes below as text, not inside the figure.

A page can carry two views of the same exhibit: the replication figure itself
(the PNG that doit writes, on the paper's axes and layout), shown first, and the
interactive plotly version, one click away.
"""

import base64
import html
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go

TEXT_PRIMARY = "#222222"
TEXT_SECONDARY = "#666666"
BORDER = "#d0d0d0"
FONT = '"Open Sans", verdana, arial, sans-serif'  # plotly's default font
BAR_HEIGHT_PX = 40  # the row of view buttons above the figure

TOGGLE_SCRIPT = """
<script>
function showView(name) {
  for (const view of document.querySelectorAll(".view")) {
    view.hidden = view.id !== "view-" + name;
  }
  for (const button of document.querySelectorAll(".bar button")) {
    button.setAttribute("aria-pressed", button.dataset.view === name);
  }
  if (name === "interactive" && window.Plotly) {  // plotly cannot size a hidden plot
    const plot = document.querySelector("#view-interactive .plotly-graph-div");
    if (plot) Plotly.Plots.resize(plot);
  }
}
// A link ending in #interactive opens the interactive view.
window.addEventListener("load", () => {
  if (window.location.hash === "#interactive") showView("interactive");
});
</script>
"""


def long_date(day: pd.Timestamp) -> str:
    """
    A date written out without a leading zero, e.g. 'October 10, 2008'.

    Inputs:
        day (pd.Timestamp): the date

    Returns (str): month name, day, year (portable, unlike strftime's %-d).
    """
    return f"{day:%B} {day.day}, {day:%Y}"


def chart_page(fig: go.Figure, caption: str, image: Path | None = None) -> str:
    """
    A standalone HTML page: the chart filling the window's height, the caption below.

    Inputs:
        fig (go.Figure): the interactive plotly figure (its layout height is ignored)
        caption (str): lines separated by <br>; may contain <sup> and <sub> markup
        image (Path | None): the replication figure (PNG). If given, the page opens
            on it, embedded in the page, with a button for the interactive view.

    Returns (str): the page, with plotly.js and any image included (works offline).
    """
    fig = go.Figure(fig).update_layout(height=None, autosize=True)
    title = html.escape(fig.layout.title.text or "Chart")
    view_height = f"calc(100vh - {BAR_HEIGHT_PX}px)" if image else "100vh"
    plot = fig.to_html(
        full_html=False,
        include_plotlyjs=True,
        default_height=view_height,
        default_width="100%",
        config={"responsive": True},
    )
    paragraphs = "\n".join(f"<p>{line}</p>" for line in caption.split("<br>"))
    if image is None:
        views, script = plot, ""
    else:
        data = base64.b64encode(Path(image).read_bytes()).decode("ascii")
        views = f"""<div class="bar">
  <button type="button" data-view="figure" aria-pressed="true"
          onclick="showView('figure')">Replication figure</button>
  <button type="button" data-view="interactive" aria-pressed="false"
          onclick="showView('interactive')">Interactive</button>
</div>
<div class="view" id="view-figure">
  <img src="data:image/png;base64,{data}" alt="{title} (replication figure)">
</div>
<div class="view" id="view-interactive" hidden>
{plot}
</div>"""
        script = TOGGLE_SCRIPT
    return f"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<title>{title}</title>
<style>
  body {{ margin: 0; font-family: {FONT}; }}
  .bar {{ height: {BAR_HEIGHT_PX}px; display: flex; align-items: center; gap: 6px;
         padding: 0 12px; box-sizing: border-box; }}
  .bar button {{ font: inherit; font-size: 13px; color: {TEXT_SECONDARY};
                background: #ffffff; border: 1px solid {BORDER}; border-radius: 4px;
                padding: 4px 10px; cursor: pointer; }}
  .bar button[aria-pressed="true"] {{ color: {TEXT_PRIMARY}; border-color: {TEXT_SECONDARY};
                                      font-weight: 600; }}
  #view-figure img {{ display: block; margin: 0 auto; max-width: 100%;
                     height: {view_height}; object-fit: contain; }}
  .caption {{ font-size: 13px; color: {TEXT_SECONDARY}; max-width: 1100px;
             padding: 4px 24px 24px 24px; }}
  .caption p {{ margin: 0 0 6px 0; line-height: 1.45; }}
</style>
{script}
</head>
<body>
{views}
<div class="caption">
{paragraphs}
</div>
</body>
</html>
"""


def table_page(
    title: str,
    table_html: str,
    notes: list[str],
    image: Path | None = None,
    image_label: str = "Figure",
    image_caption: str = "",
) -> str:
    """
    A standalone HTML page for a table exhibit: the table with its notes below and,
    optionally, a figure one click away.

    Sized for ChartBook's frame (500 px high, about 600 px wide): compact cells,
    and row labels that wrap rather than push the numbers out of view.

    Inputs:
        title (str): the page title (plain text)
        table_html (str): the <table> element (see table_pages.py)
        notes (list[str]): one paragraph each; may contain <sup>, <sub> and <i> markup
        image (Path | None): a figure (PNG), embedded in the page. If given, the page
            opens on the table, with buttons for the table and the figure.
        image_label (str): the figure's button
        image_caption (str): one line under the figure

    Returns (str): the page (works offline).
    """
    paragraphs = "\n".join(f"<p>{note}</p>" for note in notes)
    table_view = f"""{table_html}
<div class="notes">
{paragraphs}
</div>"""
    if image is None:
        views, script = table_view, ""
    else:
        data = base64.b64encode(Path(image).read_bytes()).decode("ascii")
        views = f"""<div class="bar">
  <button type="button" data-view="table" aria-pressed="true"
          onclick="showView('table')">Table</button>
  <button type="button" data-view="figure" aria-pressed="false"
          onclick="showView('figure')">{html.escape(image_label)}</button>
</div>
<div class="view" id="view-table">
{table_view}
</div>
<div class="view" id="view-figure" hidden>
<figure>
  <img src="data:image/png;base64,{data}" alt="{html.escape(image_caption or title)}">
  <figcaption>{image_caption}</figcaption>
</figure>
</div>"""
        script = TOGGLE_SCRIPT
    return f"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<title>{html.escape(title)}</title>
<style>
  body {{ margin: 0; padding: 8px 16px 16px 16px; font-family: {FONT};
         color: {TEXT_PRIMARY}; }}
  .bar {{ height: {BAR_HEIGHT_PX}px; display: flex; align-items: center; gap: 6px; }}
  .bar button {{ font: inherit; font-size: 13px; color: {TEXT_SECONDARY};
                background: #ffffff; border: 1px solid {BORDER}; border-radius: 4px;
                padding: 4px 10px; cursor: pointer; }}
  .bar button[aria-pressed="true"] {{ color: {TEXT_PRIMARY}; border-color: {TEXT_SECONDARY};
                                      font-weight: 600; }}
  table {{ border-collapse: collapse; font-size: 13px;
          font-variant-numeric: tabular-nums; }}
  th, td {{ padding: 3px 8px; text-align: right; white-space: nowrap; }}
  th {{ font-weight: 600; border-bottom: 1px solid {TEXT_SECONDARY}; }}
  th.group {{ text-align: center; border-bottom: 1px solid {BORDER}; }}
  td.label, th.label {{ text-align: left; white-space: normal; min-width: 7em; }}
  tr.section td {{ padding-top: 8px; font-style: italic; color: {TEXT_SECONDARY};
                  text-align: left; white-space: normal; }}
  tr.paper td {{ color: {TEXT_SECONDARY}; }}
  tr.ours td {{ font-weight: 600; }}
  tr.rule td {{ border-bottom: 1px solid {BORDER}; }}
  .notes {{ font-size: 13px; color: {TEXT_SECONDARY}; max-width: 900px;
           margin-top: 10px; }}
  .notes p {{ margin: 0 0 6px 0; line-height: 1.45; }}
  figure {{ margin: 0; }}
  figure img {{ display: block; max-width: 100%; max-height: calc(100vh - 90px);
               object-fit: contain; }}
  figcaption {{ font-size: 13px; color: {TEXT_SECONDARY}; margin-top: 4px; }}
</style>
{script}
</head>
<body>
{views}
</body>
</html>
"""


def write_chart(
    fig: go.Figure, path: Path, caption: str, image: Path | None = None
) -> None:
    """
    Write a chart page (chart_page) to ``path``.

    Inputs:
        fig (go.Figure): the interactive plotly figure
        path (Path): where to write the .html file
        caption (str): lines separated by <br>
        image (Path | None): the replication figure (PNG), shown first if given

    Returns (None): writes the file.
    """
    Path(path).write_text(chart_page(fig, caption, image), encoding="utf-8")
