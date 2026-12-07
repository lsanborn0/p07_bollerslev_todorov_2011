"""Chart pages for the ChartBook site from the project's PNG figures.

ChartBook copies the file of every chart registered in chartbook.toml into the
site as an HTML page, so a chart must be HTML: a PNG registered directly shows
as garbage. The validation scripts (validate_options.py, validate_p_panel.py,
validate_q_tails.py, validate_tail_extrapolation.py, validate_bpq.py,
validate_monitor.py) and monitor_report.py write their figures as PNGs for the
report. This module wraps
each PNG in a standalone HTML page with a caption that says what the figure
shows, so the figures can be registered as charts next to the replication's.
The image is embedded in the page, so it works offline and in the site's chart
frame.

Outputs, in ``_output/``: one ``<figure>.html`` per entry of CHART_PAGES.
"""

import base64
import html
from pathlib import Path

from settings import config

OUTPUT_DIR = Path(config("OUTPUT_DIR"))

# figure stem -> (title, caption). The validation captions state what each check
# found; the numbers behind them are in the report and in the tests that hold the
# tolerances.
CHART_PAGES = {
    "option_coverage": (
        "Coverage of the option panel",
        (
            "Out-of-the-money SPX puts and calls used each day, and trading days to "
            "the option's settlement. Every trading day from 1996 to 2008 has usable "
            "quotes on both sides (test_validation_options.py), so no day of Figure 1 "
            "rests on an empty strike range."
        ),
    ),
    "validation_vix": (
        "Option panel against the CBOE VIX",
        (
            "Our implied volatility, the square root of QV<sup>Q</sup>, against the "
            "CBOE VIX from FRED, a series we did not build. The two move together day "
            "by day, including fall 2008, so the option panel and the variance "
            "formula behind Figure 1 reproduce an independent published index."
        ),
    ),
    "q_tail_checks_by_year": (
        "Checks on the option quotes behind Table 7",
        (
            "By year, the share of days with a quote beyond each moneyness level Table "
            "7 uses, and the share of days whose three tail prices are monotone and "
            "convex in the strike. Coverage of the right tail is thin in 1996 and "
            "2005-2007, and no-arbitrage violations cluster in calm years, from noisy "
            "mid quotes on deep options."
        ),
    ),
    "tail_extrapolation_check": (
        "Fitted risk-neutral tails against deeper options",
        (
            "Average prices of options deeper than the ones Table 7 fits, observed and "
            "implied by the fitted tails. Deeper puts land on the fitted left tail, so "
            "Table 1's crash rows rest on an extrapolation the option prices support; "
            "deeper calls are richer than the fitted right tail."
        ),
    ),
    "p_panel_coverage": (
        "Coverage of the 5-minute SPY panel",
        (
            "SPY trades per day and 5-minute increments per day, September 2003 to "
            "December 2008. Every NYSE trading day is present with the full grid "
            "(fewer increments only on early closes), so the P-side measures use a "
            "complete panel."
        ),
    ),
    "validation_bpq": (
        "SPY realized measures against Bollerslev, Patton and Quaedvlieg (2016)",
        (
            "Day by day, our realized variance and continuous variation from SPY "
            "against the S&P 500 measures BPQ publish. The two data sets agree "
            "closely, so the P panel's realized measures can be trusted."
        ),
    ),
    "large_moves_06pct_monthly": (
        "5-minute moves larger than 0.6% by month",
        (
            "Moves beyond the paper's 0.6% tail cutoff, split by whether they also "
            "exceed their jump threshold. Nearly all come after July 2007, and in the "
            "crisis most are below the threshold, which is why our P tails are thin."
        ),
    ),
    "monitor_checks": (
        "Live monitor: data validation",
        (
            "The checks behind monitor_checks.csv, against sources the replication "
            "already validated: (a) the forward implied by put-call parity in the "
            "E-mini options against the traded future, with its tolerance; (b) the "
            "E-mini's daily continuous variation against the SPY panel's; (c) NYSE "
            "trading days by month: usable, excluded and missing. Every tolerance is "
            "in src/monitor_tolerances.py, and monitor_checks.csv says whether each "
            "is met."
        ),
    ),
    "monitor_fi": (
        "Live monitor: the index beside the replication's",
        (
            "The paper's Investor Fears Index (eq. 32), daily with 22-day averages: the "
            "replication's from SPX options and SPY, October 2003 to December 2008, and "
            "the live monitor's from E-mini options and futures since August 2025, both "
            "with the replication's fixed parameters. monitor_comparison.csv sets their "
            "levels side by side."
        ),
    ),
}


def image_page(png: Path, title: str, caption: str) -> str:
    """
    A standalone HTML page: the PNG (embedded) filling the window, the caption below.

    Inputs:
        png (Path): the figure the validation script wrote
        title (str): the page title, shown above the figure
        caption (str): what the check found; may contain <sup> markup

    Returns (str): the page.
    """
    data = base64.b64encode(Path(png).read_bytes()).decode("ascii")
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>{html.escape(title)}</title>
<style>
  body {{ margin: 0; font-family: "Open Sans", verdana, arial, sans-serif;
         color: #222222; display: flex; flex-direction: column; height: 100vh; }}
  h1 {{ font-size: 16px; font-weight: 600; margin: 8px 12px 4px; }}
  .figure {{ flex: 1; min-height: 0; display: flex; justify-content: center; }}
  .figure img {{ max-width: 100%; max-height: 100%; object-fit: contain; }}
  p {{ font-size: 13px; color: #666666; margin: 4px 12px 10px; }}
</style>
</head>
<body>
<h1>{html.escape(title)}</h1>
<div class="figure"><img src="data:image/png;base64,{data}" alt="{html.escape(title)}"></div>
<p>{caption}</p>
</body>
</html>
"""


def write_chart_pages(output_dir: Path = OUTPUT_DIR) -> list[Path]:
    """
    Write one chart page per figure in CHART_PAGES.

    Inputs:
        output_dir (Path): where the PNGs are and the pages go

    Returns (list[Path]): the pages written.
    """
    pages = []
    for stem, (title, caption) in CHART_PAGES.items():
        page = Path(output_dir) / f"{stem}.html"
        page.write_text(
            image_page(Path(output_dir) / f"{stem}.png", title, caption),
            encoding="utf-8",
        )
        pages.append(page)
    return pages


if __name__ == "__main__":
    for page in write_chart_pages():
        print(f"Wrote {page}")
