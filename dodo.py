"""Run or update the project. This file uses the `doit` Python package. It works
like a Makefile, but is Python-based

"""

#######################################
## Configuration and Helpers for PyDoit
#######################################
## Make sure the src folder is in the path
import sys

sys.path.insert(1, "./src/")

import shutil
from os import environ
from pathlib import Path

from settings import config

DOIT_CONFIG = {"backend": "sqlite3", "dep_file": "./.doit-db.sqlite"}


BASE_DIR = config("BASE_DIR")
DATA_DIR = config("DATA_DIR")
MANUAL_DATA_DIR = config("MANUAL_DATA_DIR")
OUTPUT_DIR = config("OUTPUT_DIR")
OS_TYPE = config("OS_TYPE")

## Helpers for handling Jupyter Notebook tasks
environ["PYDEVD_DISABLE_FILE_VALIDATION"] = "1"


# fmt: off
## Helper functions for automatic execution of Jupyter notebooks
def jupyter_execute_notebook(notebook_path):
    return f"jupyter nbconvert --execute --to notebook --ClearMetadataPreprocessor.enabled=True --inplace {notebook_path}"
def jupyter_to_html(notebook_path, output_dir=OUTPUT_DIR):
    return f"jupyter nbconvert --to html --output-dir={output_dir} {notebook_path}"
def jupyter_to_md(notebook_path, output_dir=OUTPUT_DIR):
    """Requires jupytext"""
    return f"jupytext --to markdown --output-dir={output_dir} {notebook_path}"
def jupyter_clear_output(notebook_path):
    """Clear the output of a notebook"""
    return f"jupyter nbconvert --ClearOutputPreprocessor.enabled=True --ClearMetadataPreprocessor.enabled=True --inplace {notebook_path}"
# fmt: on


def mv(from_path, to_path):
    """Move a file to a folder"""
    from_path = Path(from_path)
    to_path = Path(to_path)
    to_path.mkdir(parents=True, exist_ok=True)
    if OS_TYPE == "nix":
        command = f"mv {from_path} {to_path}"
    else:
        command = f"move {from_path} {to_path}"
    return command


def copy_file(origin_path, destination_path, mkdir=True):
    """Create a Python action for copying a file."""

    def _copy_file():
        origin = Path(origin_path)
        dest = Path(destination_path)
        if mkdir:
            dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(origin, dest)

    return _copy_file


##################################
## Begin rest of PyDoit tasks here
##################################


def task_config():
    """Create empty directories for data and output if they don't exist"""
    return {
        "actions": ["python ./src/settings.py"],
        "targets": [DATA_DIR, OUTPUT_DIR],
        "file_dep": ["./src/settings.py"],
        "clean": [],
    }


def databento_cache_current(folder):
    """doit up-to-date check: ``folder`` has every NYSE session through LIVE_BACKFILL_END_DATE.

    False while the backfill is unfinished or a session in the middle is missing (an
    outage the pull did not cache), so ``doit pull:databento_es`` picks up where it
    stopped and fills the gap. The pull skips cached sessions, so running it when
    nothing is new costs one free metadata call.
    """
    import pandas as pd
    import pandas_market_calendars as mcal

    cached = sorted((DATA_DIR / "databento" / folder).glob("*.parquet"))
    if not cached:
        return False
    have = {pd.Timestamp(p.stem) for p in cached}
    expected = mcal.get_calendar("NYSE").valid_days(
        min(have), config("LIVE_BACKFILL_END_DATE")
    )
    return all(day.tz_localize(None) in have for day in expected)


def task_pull():
    """Pull data from external sources"""
    from pull_databento import OPTIONS_PARQUET, SESSION_DIR
    from pull_optionmetrics import LIVE_FILES, option_file_path, option_years
    from pull_taq import live_months, taq_file_path, taq_months, update_months

    optionmetrics_dir = DATA_DIR / "optionmetrics"
    yield {
        "name": "optionmetrics_spx",
        "doc": "Pull SPX options, index level, forwards, and zero curve from OptionMetrics (WRDS)",
        "actions": [
            "python ./src/settings.py",
            "python ./src/pull_optionmetrics.py",
        ],
        "targets": [
            *[option_file_path(year) for year in option_years()],
            optionmetrics_dir / "spx_index.parquet",
            optionmetrics_dir / "spx_forward_prices.parquet",
            optionmetrics_dir / "zero_curve.parquet",
        ],
        "file_dep": ["./src/settings.py", "./src/pull_optionmetrics.py"],
        "clean": [],
    }
    yield {
        "name": "fred_vix",
        "doc": "Pull the CBOE VIX from FRED (used to validate our implied variance)",
        "actions": ["python ./src/settings.py", "python ./src/pull_fred.py"],
        "targets": [DATA_DIR / "fred_vix.parquet"],
        "file_dep": ["./src/settings.py", "./src/pull_fred.py"],
        "clean": [],
    }
    yield {
        "name": "optionmetrics_live",
        "doc": "Pull SPX options, forwards, and zero curve for the live validation window (WRDS)",
        "actions": [
            "python ./src/settings.py",
            "python ./src/pull_optionmetrics.py live",
        ],
        "targets": [DATA_DIR / "optionmetrics_live" / name for name in LIVE_FILES],
        "file_dep": ["./src/settings.py", "./src/pull_optionmetrics.py"],
        "clean": [],
    }
    yield {
        "name": "fred_rates",
        "doc": "Pull 1- and 3-month Treasury yields from FRED (discounting for the live monitor)",
        "actions": ["python ./src/settings.py", "python ./src/pull_fred.py rates"],
        "targets": [DATA_DIR / "fred_treasury_rates.parquet"],
        "file_dep": ["./src/settings.py", "./src/pull_fred.py"],
        "clean": [],
    }
    yield {
        "name": "databento_es",
        "doc": "Pull E-mini option closing quotes from Databento, backfill from LIVE_START_DATE; resumes by session (free under the course subscription)",
        "actions": ["python ./src/settings.py", "python ./src/pull_databento.py"],
        "targets": [DATA_DIR / "databento" / OPTIONS_PARQUET],
        "file_dep": [
            "./src/settings.py",
            "./src/pull_databento.py",
            "./src/source_status.py",
        ],
        "uptodate": [(databento_cache_current, [SESSION_DIR.name])],
        "clean": [],
    }
    yield {
        "name": "databento_futures",
        "doc": "Pull E-mini futures 1-minute prices from Databento for the monitor's P side, with a warm-up before LIVE_START_DATE; resumes by session (free)",
        "actions": ["python ./src/settings.py", "python ./src/pull_databento_futures.py"],
        "targets": [DATA_DIR / "databento" / "es_futures_prices.parquet"],
        "file_dep": [
            "./src/settings.py",
            "./src/pull_databento_futures.py",
            "./src/pull_databento.py",
            "./src/source_status.py",
        ],
        "uptodate": [(databento_cache_current, ["futures_sessions"])],
        "clean": [],
    }
    yield {
        "name": "bpq",
        "doc": "Pull Bollerslev-Patton-Quaedvlieg (2016) daily S&P 500 RV/BPV (validates the P panel)",
        "actions": ["python ./src/settings.py", "python ./src/pull_bpq.py"],
        "targets": [DATA_DIR / "bpq_sp500_rv_5min.parquet"],
        "file_dep": ["./src/settings.py", "./src/pull_bpq.py"],
        "clean": [],
    }
    yield {
        "name": "taq_spy",
        "doc": "Pull SPY 5-minute bars from TAQ (WRDS), replication window; resumes by month",
        "actions": ["python ./src/settings.py", "python ./src/pull_taq.py"],
        "targets": [taq_file_path(y, m) for y, m in taq_months()],
        "file_dep": ["./src/settings.py", "./src/pull_taq.py"],
        "clean": [],
    }
    yield {
        "name": "taq_spy_update",
        "doc": "Pull SPY 5-minute bars from TAQ (WRDS) after the paper's end date, through UPDATE_END_DATE",
        "actions": ["python ./src/settings.py", "python ./src/pull_taq.py update"],
        "targets": [taq_file_path(y, m) for y, m in update_months()],
        "file_dep": ["./src/settings.py", "./src/pull_taq.py"],
        "clean": [],
    }
    yield {
        "name": "taq_spy_live",
        "doc": "Pull SPY 5-minute bars from TAQ (WRDS) after the update, through LIVE_SPY_END_DATE (the live monitor's SPY check)",
        "actions": ["python ./src/settings.py", "python ./src/pull_taq.py live"],
        "targets": [taq_file_path(y, m) for y, m in live_months()],
        "file_dep": ["./src/settings.py", "./src/pull_taq.py"],
        "clean": [],
    }
    yield {
        "name": "crsp_spy",
        "doc": "Pull SPY's daily CRSP records from WRDS (dividends for the P panel's overnight returns)",
        "actions": ["python ./src/settings.py", "python ./src/pull_crsp_spy.py"],
        "targets": [DATA_DIR / "crsp_spy_daily.parquet"],
        "file_dep": ["./src/settings.py", "./src/pull_crsp_spy.py"],
        "clean": [],
    }


def _optionmetrics_raw_files():
    from pull_optionmetrics import option_file_path, option_years

    optionmetrics_dir = DATA_DIR / "optionmetrics"
    return [
        *[option_file_path(year) for year in option_years()],
        optionmetrics_dir / "spx_forward_prices.parquet",
        optionmetrics_dir / "zero_curve.parquet",
    ]


def task_clean_optionmetrics():
    """Filter raw SPX options to the nearest-maturity OTM panel (Section 4.2)"""
    return {
        "actions": ["python ./src/clean_optionmetrics.py"],
        "file_dep": [
            "./src/clean_optionmetrics.py",
            "./src/pull_optionmetrics.py",
            *_optionmetrics_raw_files(),
        ],
        "targets": [
            DATA_DIR / "spx_options_clean.parquet",
            OUTPUT_DIR / "optionmetrics_filter_counts.csv",
            OUTPUT_DIR / "optionmetrics_filter_counts.tex",
        ],
        "clean": True,
    }


def task_clean_databento():
    """Clean E-mini option quotes to the nearest-maturity OTM panel, forward from the futures (live monitor)"""
    databento_dir = DATA_DIR / "databento"
    return {
        "actions": ["python ./src/clean_databento.py"],
        "file_dep": [
            "./src/clean_databento.py",
            "./src/clean_databento_futures.py",
            "./src/pull_databento.py",
            "./src/pull_databento_futures.py",
            "./src/clean_optionmetrics.py",
            databento_dir / "es_options_quotes.parquet",
            databento_dir / "es_futures_prices.parquet",  # the forward: the future's price
            DATA_DIR / "fred_treasury_rates.parquet",
        ],
        "targets": [
            databento_dir / "es_options_clean.parquet",
            OUTPUT_DIR / "databento_filter_counts.csv",
            OUTPUT_DIR / "databento_filter_counts.tex",
        ],
        "clean": True,
    }


def task_clean_databento_futures():
    """Clean E-mini futures prices to front-contract 5-minute bars and overnight returns (live monitor)"""
    databento_dir = DATA_DIR / "databento"
    return {
        "actions": ["python ./src/clean_databento_futures.py"],
        "file_dep": [
            "./src/clean_databento_futures.py",
            "./src/pull_databento_futures.py",
            databento_dir / "es_futures_prices.parquet",
        ],
        "targets": [
            databento_dir / "es_futures_bars.parquet",
            databento_dir / "es_futures_overnight.parquet",
        ],
        "clean": True,
    }


def task_monitor_parameters():
    """Freeze the replication's estimates the live monitor uses (needs the TAQ-based P panel; result is tracked in data_manual/)"""
    return {
        "actions": ["python ./src/monitor_parameters.py"],
        "file_dep": [
            "./src/monitor_parameters.py",
            "./src/realized_measures.py",
            "./src/var_forecasts.py",
            "./src/estimate_p_tails.py",
            "./src/jump_risk_premia.py",
            DATA_DIR / "p_panel" / "daily_realized.parquet",
            DATA_DIR / "p_panel" / "increments.parquet",
            DATA_DIR / "p_panel" / "tod_factor.parquet",
            DATA_DIR / "p_tail_parameters.csv",
            OUTPUT_DIR / "table7_q_tail_parameters.csv",
        ],
        # No "targets": the JSON is tracked and is a file_dep of fill_history, and doit
        # runs any task whose target another task needs, even one left out of the
        # default tasks. Run it by name: `doit monitor_parameters`.
        "clean": [],
    }


def task_fill_history():
    """Build the live Investor Fears Index history: pull, clean and compute every session since LIVE_START_DATE"""
    databento_dir = DATA_DIR / "databento"
    return {
        "actions": ["python ./src/monitor_measures.py"],
        "task_dep": [
            "pull:databento_es",
            "pull:fred_rates",
            "pull:databento_futures",
            "clean_databento",
            "clean_databento_futures",
        ],
        "file_dep": [
            "./src/monitor_measures.py",
            "./src/monitor_parameters.py",
            "./src/risk_neutral_measures.py",
            "./src/jump_risk_premia.py",
            "./src/var_forecasts.py",
            "./src/realized_measures.py",
            databento_dir / "es_options_clean.parquet",
            databento_dir / "es_futures_bars.parquet",
            databento_dir / "es_futures_overnight.parquet",
            databento_dir / "es_futures_prices.parquet",
            "./src/pull_databento.py",
            "./src/pull_databento_futures.py",
            MANUAL_DATA_DIR / "monitor_parameters.json",
        ],
        "targets": [
            OUTPUT_DIR / "monitor_history.csv",
            OUTPUT_DIR / "monitor_excluded_days.csv",
            OUTPUT_DIR / "monitor_p_daily.csv",
        ],
        "clean": True,
    }


def task_update_monitor():
    """Add the sessions since the last one to the monitor history (needs fill_history once)"""
    return {
        "actions": ["python ./src/update_monitor.py"],
        "file_dep": ["./src/update_monitor.py", "./src/monitor_measures.py"],
        "uptodate": [False],  # always asks Databento whether a new session is in
        "verbosity": 2,
    }


def task_validate_monitor():
    """Data-validation table and figure for the live monitor (needs fill_history)"""
    databento_dir = DATA_DIR / "databento"
    stem = OUTPUT_DIR / "monitor_checks"
    return {
        "actions": ["python ./src/validate_monitor.py"],
        "task_dep": ["fill_history"],
        "file_dep": [
            "./src/validate_monitor.py",
            "./src/monitor_tolerances.py",
            "./src/monitor_measures.py",
            OUTPUT_DIR / "monitor_history.csv",
            OUTPUT_DIR / "monitor_excluded_days.csv",
            databento_dir / "es_options_clean.parquet",
            databento_dir / "es_futures_bars.parquet",
            databento_dir / "es_futures_overnight.parquet",
            DATA_DIR / "p_panel_live" / "daily_realized.parquet",  # the SPY comparison
            MANUAL_DATA_DIR / "monitor_parameters.json",
        ],
        "targets": [stem.with_suffix(ext) for ext in (".csv", ".tex", ".png", ".pdf")],
        "clean": True,
    }


def task_monitor_report():
    """The live monitor's index beside the replication's, and its macros for the report"""
    return {
        "actions": ["python ./src/monitor_report.py"],
        "file_dep": [
            "./src/monitor_report.py",
            "./src/report_macros.py",
            OUTPUT_DIR / "monitor_history.csv",
            OUTPUT_DIR / "monitor_checks.csv",  # the validation table's numbers
            OUTPUT_DIR / "databento_filter_counts.csv",
            DATA_DIR / "jump_risk_premia.parquet",  # the replication's index
        ],
        "targets": [
            OUTPUT_DIR / "monitor_comparison.csv",
            OUTPUT_DIR / "monitor_comparison.tex",
            OUTPUT_DIR / "monitor_fi.png",
            OUTPUT_DIR / "monitor_fi.pdf",
            OUTPUT_DIR / "monitor_macros.tex",
        ],
        "clean": True,
    }


def task_risk_neutral_measures():
    """Compute daily RT^Q(k), LT^Q(k), and QV^Q from the cleaned options"""
    return {
        "actions": ["python ./src/risk_neutral_measures.py"],
        "file_dep": [
            "./src/risk_neutral_measures.py",
            "./src/clean_optionmetrics.py",
            DATA_DIR / "spx_options_clean.parquet",
        ],
        "targets": [DATA_DIR / "risk_neutral_measures.parquet"],
        "clean": True,
    }


def task_figure1():
    """Plot Figure 1 (implied measures)"""
    return {
        "actions": ["python ./src/plot_figure1.py"],
        "file_dep": [
            "./src/plot_figure1.py",
            "./src/chart_text.py",  # caption layout
            DATA_DIR / "risk_neutral_measures.parquet",
        ],
        "targets": [
            OUTPUT_DIR / "figure1_implied_measures.png",
            OUTPUT_DIR / "figure1_implied_measures.pdf",
            OUTPUT_DIR / "figure1_implied_measures.html",  # ChartBook chart
            OUTPUT_DIR / "figure1_summary.csv",
            OUTPUT_DIR / "figure1_summary.tex",  # LaTeX macros for the report
        ],
        "clean": True,
    }


def task_table5():
    """Monte Carlo for the risk-neutral tail estimator (Table V)"""
    return {
        "actions": ["python ./src/table5_monte_carlo.py"],
        "file_dep": [
            "./src/table5_monte_carlo.py",
            "./src/risk_neutral_measures.py",
        ],
        "targets": [
            OUTPUT_DIR / "table5.csv",
            OUTPUT_DIR / "table5.tex",
                    ],
        "clean": True,
    }
    
def task_q_tail_measures():
    """Compute daily RT^Q(k) and LT^Q(k) at the six moneyness levels behind Table 7"""
    return {
        "actions": ["python ./src/q_tail_measures.py"],
        "file_dep": [
            "./src/q_tail_measures.py",
            "./src/risk_neutral_measures.py",
            "./src/tail_integrals.py",
            DATA_DIR / "spx_options_clean.parquet",
        ],
        "targets": [DATA_DIR / "q_tail_measures.parquet"],
        "clean": True,
    }


def task_table7():
    """Estimate the Q tail parameters by exactly identified GMM (Table 7)"""
    return {
        "actions": ["python ./src/estimate_q_tails.py"],
        "file_dep": [
            "./src/estimate_q_tails.py",
            "./src/tail_integrals.py",
            "./src/settings.py",  # ESTIMATION_END_DATE sets the sample
            DATA_DIR / "q_tail_measures.parquet",
        ],
        "targets": [
            OUTPUT_DIR / "table7_q_tail_parameters.csv",
            OUTPUT_DIR / "table7_q_tail_parameters.tex",
            OUTPUT_DIR / "table7_tail_means.csv",
            OUTPUT_DIR / "table7_tail_means.tex",
            OUTPUT_DIR / "table7_tail_fit.png",
            OUTPUT_DIR / "table7_tail_fit.pdf",
        ],
        "clean": True,
    }


def task_table_pages():
    """Site pages for Tables 5 and 7: ours next to the paper's, with computed notes"""
    return {
        "actions": ["python ./src/table_pages.py"],
        "file_dep": [
            "./src/table_pages.py",
            "./src/chart_text.py",  # page layout
            "./src/table5_monte_carlo.py",  # the paper's Table 5 values
            "./src/settings.py",  # ESTIMATION_END_DATE, UPDATE_END_DATE
            OUTPUT_DIR / "table5.csv",
            OUTPUT_DIR / "table7_q_tail_parameters.csv",
            OUTPUT_DIR / "table7_q_tail_parameters_update.csv",  # the update column
            OUTPUT_DIR / "table7_tail_means.csv",
            OUTPUT_DIR / "table7_tail_fit.png",
            DATA_DIR / "q_tail_measures.parquet",  # the start of Table 7's sample
        ],
        "targets": [
            OUTPUT_DIR / "table5_monte_carlo.html",  # ChartBook chart
            OUTPUT_DIR / "table7_q_tail_parameters.html",  # ChartBook chart
            DATA_DIR / "table5_monte_carlo.parquet",  # ChartBook dataframe
            DATA_DIR / "table7_q_tail_parameters.parquet",  # ChartBook dataframe
        ],
        "clean": True,
    }


def task_validate_q_tails():
    """Data-validation exhibits for Table 7's inputs: no-arbitrage, interpolation, quote coverage"""
    return {
        "actions": ["python ./src/validate_q_tails.py"],
        "file_dep": [
            "./src/validate_q_tails.py",
            "./src/validation_tolerances.py",  # the tolerances shown in the table
            "./src/q_tail_measures.py",
            DATA_DIR / "q_tail_measures.parquet",
            DATA_DIR / "spx_options_clean.parquet",
            DATA_DIR / "risk_neutral_measures.parquet",
        ],
        "targets": [
            DATA_DIR / "q_tail_interpolation_check.parquet",
            OUTPUT_DIR / "q_tail_checks.csv",
            OUTPUT_DIR / "q_tail_checks.tex",
            OUTPUT_DIR / "q_tail_checks_by_year.png",
            OUTPUT_DIR / "q_tail_checks_by_year.pdf",
        ],
        "clean": True,
    }


def task_table1():
    """Mean jump intensities under Q and P from the fitted tails (Table 1)"""
    return {
        "actions": ["python ./src/jump_intensities.py"],
        "file_dep": [
            "./src/jump_intensities.py",
            "./src/estimate_q_tails.py",
            "./src/tail_integrals.py",
            "./src/settings.py",  # ESTIMATION_END_DATE sets the sample
            DATA_DIR / "q_tail_measures.parquet",
            DATA_DIR / "p_tail_fit.parquet",  # the P column (task p_tail_fit, Table 6)
        ],
        "targets": [
            OUTPUT_DIR / "table1_jump_intensities.csv",
            OUTPUT_DIR / "table1_jump_intensities.tex",
            OUTPUT_DIR / "table1_jump_intensities.png",
            OUTPUT_DIR / "table1_jump_intensities.pdf",
            OUTPUT_DIR / "table1_jump_intensities.html",  # ChartBook chart
            DATA_DIR / "table1_jump_intensities.parquet",  # ChartBook dataframe
        ],
        "clean": True,
    }


def task_validate_tail_extrapolation():
    """Data validation for Table 1: deeper out-of-the-money options against the fitted Q tails"""
    return {
        "actions": ["python ./src/validate_tail_extrapolation.py"],
        "file_dep": [
            "./src/validate_tail_extrapolation.py",
            "./src/validation_tolerances.py",  # check levels and tolerances
            "./src/jump_intensities.py",
            "./src/estimate_q_tails.py",
            "./src/q_tail_measures.py",
            "./src/risk_neutral_measures.py",
            "./src/tail_integrals.py",
            "./src/settings.py",
            DATA_DIR / "spx_options_clean.parquet",
            DATA_DIR / "q_tail_measures.parquet",
        ],
        "targets": [
            DATA_DIR / "q_tail_deep_measures.parquet",
            OUTPUT_DIR / "tail_extrapolation_check.csv",
            OUTPUT_DIR / "tail_extrapolation_check.tex",
            OUTPUT_DIR / "tail_extrapolation_check.png",
            OUTPUT_DIR / "tail_extrapolation_check.pdf",
        ],
        "clean": True,
    }


def task_validate_options():
    """Data-validation exhibits: our implied vol vs. the VIX, and option coverage"""
    return {
        "actions": ["python ./src/validate_options.py"],
        "file_dep": [
            "./src/validate_options.py",
            DATA_DIR / "risk_neutral_measures.parquet",
            DATA_DIR / "spx_options_clean.parquet",
            DATA_DIR / "fred_vix.parquet",
        ],
        "targets": [
            OUTPUT_DIR / "validation_vix.png",
            OUTPUT_DIR / "validation_vix.pdf",
            OUTPUT_DIR / "validation_vix_summary.csv",
            OUTPUT_DIR / "validation_vix_summary.tex",
            OUTPUT_DIR / "option_coverage.png",
            OUTPUT_DIR / "option_coverage.pdf",
        ],
        "clean": True,
    }


def task_clean_taq():
    """Complete the SPY 5-minute grid (fill empty bars, early-close days)"""
    from pull_taq import taq_file_path, taq_months

    return {
        "actions": ["python ./src/clean_taq.py"],
        "file_dep": [
            "./src/clean_taq.py",
            "./src/pull_taq.py",
            *[taq_file_path(y, m) for y, m in taq_months()],
        ],
        "targets": [DATA_DIR / "taq" / "spy_bars_5min.parquet"],
        "clean": True,
    }


def task_clean_taq_update():
    """Complete the SPY 5-minute grid for the update window (after END_DATE)"""
    from pull_taq import taq_file_path, update_months

    return {
        "actions": ["python ./src/clean_taq.py update"],
        "file_dep": [
            "./src/clean_taq.py",
            "./src/pull_taq.py",
            *[taq_file_path(y, m) for y, m in update_months()],
        ],
        "targets": [DATA_DIR / "taq" / "spy_bars_5min_update.parquet"],
        "clean": True,
    }


def task_clean_taq_live():
    """Complete the SPY 5-minute grid for the months after the update (the live monitor's SPY check)"""
    from pull_taq import live_months, taq_file_path

    return {
        "actions": ["python ./src/clean_taq.py live"],
        "file_dep": [
            "./src/clean_taq.py",
            "./src/pull_taq.py",
            *[taq_file_path(y, m) for y, m in live_months()],
        ],
        "targets": [DATA_DIR / "taq" / "spy_bars_5min_live.parquet"],
        "clean": True,
    }


def task_test_taq():
    """Run only the TAQ tests (unit tests, plus data tests when the bars are pulled)"""
    return {
        "actions": ["pytest ./src/test_taq.py"],
        "uptodate": [False],
        "verbosity": 2,
    }


def task_p_panel():
    """Build the P panel: 5-minute increments with jump thresholds, daily realized measures, TOD"""
    return {
        "actions": ["python ./src/realized_measures.py"],
        "file_dep": [
            "./src/realized_measures.py",
            "./src/clean_taq.py",
            "./src/pull_crsp_spy.py",
            "./src/settings.py",  # P_ESTIMATION_START_DATE / P_ESTIMATION_END_DATE
            DATA_DIR / "taq" / "spy_bars_5min.parquet",
            DATA_DIR / "crsp_spy_daily.parquet",
        ],
        "targets": [
            DATA_DIR / "p_panel" / "increments.parquet",
            DATA_DIR / "p_panel" / "daily_realized.parquet",
            DATA_DIR / "p_panel" / "tod_factor.parquet",
        ],
        "clean": True,
    }


def task_p_panel_update():
    """Build the update P panel (after END_DATE), with TOD and alpha-bar re-estimated on it"""
    return {
        "actions": ["python ./src/realized_measures.py update"],
        "file_dep": [
            "./src/realized_measures.py",
            "./src/clean_taq.py",
            "./src/pull_taq.py",  # update_months, via clean_taq
            "./src/pull_crsp_spy.py",
            "./src/settings.py",  # END_DATE / UPDATE_END_DATE
            DATA_DIR / "taq" / "spy_bars_5min_update.parquet",
            DATA_DIR / "taq" / "spy_bars_5min.parquet",  # the last replication day
            DATA_DIR / "crsp_spy_daily.parquet",
        ],
        "targets": [
            DATA_DIR / "p_panel_update" / "increments.parquet",
            DATA_DIR / "p_panel_update" / "daily_realized.parquet",
            DATA_DIR / "p_panel_update" / "tod_factor.parquet",
        ],
        "clean": True,
    }


def task_p_panel_live():
    """Build the live monitor's SPY panel: the update P panel's method, through LIVE_SPY_END_DATE"""
    return {
        "actions": ["python ./src/realized_measures.py live"],
        "file_dep": [
            "./src/realized_measures.py",
            "./src/clean_taq.py",
            "./src/pull_taq.py",  # live_months, via clean_taq
            "./src/pull_crsp_spy.py",
            "./src/settings.py",  # END_DATE / LIVE_SPY_END_DATE
            DATA_DIR / "taq" / "spy_bars_5min.parquet",  # the last replication day
            DATA_DIR / "taq" / "spy_bars_5min_update.parquet",
            DATA_DIR / "taq" / "spy_bars_5min_live.parquet",
            DATA_DIR / "crsp_spy_daily.parquet",
        ],
        "targets": [
            DATA_DIR / "p_panel_live" / "increments.parquet",
            DATA_DIR / "p_panel_live" / "daily_realized.parquet",
            DATA_DIR / "p_panel_live" / "tod_factor.parquet",
        ],
        "clean": True,
    }


def task_validate_p_panel():
    """P-panel summary and validation exhibits: coverage, and 0.6% moves vs. the instructor's counts"""
    outputs = [
        "p_panel_summary.csv",
        "p_panel_summary.tex",
        "p_panel_coverage.png",
        "p_panel_coverage.pdf",
        "large_moves_06pct.csv",
        "large_moves_06pct.tex",
        "large_moves_06pct_monthly.csv",
        "large_moves_06pct_monthly.png",
        "large_moves_06pct_monthly.pdf",
        "p_panel_validation_macros.tex",  # LaTeX macros for the report
    ]
    return {
        "actions": ["python ./src/validate_p_panel.py"],
        "file_dep": [
            "./src/validate_p_panel.py",
            "./src/realized_measures.py",  # load_p_panel
            "./src/settings.py",
            DATA_DIR / "p_panel" / "increments.parquet",
            DATA_DIR / "p_panel" / "daily_realized.parquet",
        ],
        "targets": [OUTPUT_DIR / f for f in outputs],
        "clean": True,
    }


def task_validate_bpq():
    """Validate the P panel's RV and CV against Bollerslev-Patton-Quaedvlieg (2016)"""
    outputs = [
        "validation_bpq.csv",
        "validation_bpq.png",
        "validation_bpq.pdf",
        "validation_bpq_macros.tex",  # LaTeX macros for the report
    ]
    return {
        "actions": ["python ./src/validate_bpq.py"],
        "file_dep": [
            "./src/validate_bpq.py",
            "./src/pull_bpq.py",  # load_bpq
            "./src/validate_p_panel.py",  # colors, save_figure
            "./src/estimate_p_tails.py",  # CV_UNITS
            "./src/realized_measures.py",  # load_p_panel
            "./src/settings.py",  # P estimation window
            DATA_DIR / "p_panel" / "increments.parquet",
            DATA_DIR / "p_panel" / "daily_realized.parquet",
            DATA_DIR / "bpq_sp500_rv_5min.parquet",
        ],
        "targets": [OUTPUT_DIR / f for f in outputs],
        "clean": True,
    }


def task_figure6():
    """Plot Figure 6 (time-of-day factor) against the paper's digitized curve"""
    return {
        "actions": ["python ./src/plot_figure6.py"],
        "file_dep": [
            "./src/plot_figure6.py",
            "./src/realized_measures.py",  # load_p_panel
            "./src/settings.py",  # the P estimation window in the legend
            DATA_DIR / "p_panel" / "tod_factor.parquet",
            MANUAL_DATA_DIR / "figure_a1_tod_digitized.csv",
        ],
        "targets": [
            OUTPUT_DIR / "figure6_time_of_day.png",
            OUTPUT_DIR / "figure6_time_of_day.pdf",
            OUTPUT_DIR / "figure6_time_of_day.html",
            OUTPUT_DIR / "figure6_summary.csv",
            OUTPUT_DIR / "figure6_summary.tex",  # LaTeX macros for the report
        ],
        "clean": True,
    }


def task_p_tails():
    """Estimate the P tail parameters by GMM (Figure 2 input; the paper's Table 6 model)"""
    return {
        "actions": ["python ./src/estimate_p_tails.py"],
        "file_dep": [
            "./src/estimate_p_tails.py",
            "./src/estimate_q_tails.py",  # long-run covariance
            "./src/realized_measures.py",  # load_p_panel
            "./src/settings.py",  # P_ESTIMATION_START_DATE / P_ESTIMATION_END_DATE
            DATA_DIR / "p_panel" / "daily_realized.parquet",
            DATA_DIR / "p_panel" / "increments.parquet",
        ],
        "targets": [DATA_DIR / "p_tail_parameters.csv"],
        "clean": True,
    }


def task_p_tail_simulation():
    """Monte Carlo of the P tail estimator on our volatility path (paper's Table A.I tails)"""
    return {
        "actions": ["python ./src/simulate_p_tails.py"],
        "file_dep": [
            "./src/simulate_p_tails.py",
            "./src/estimate_p_tails.py",  # exceedances, GPD fit
            "./src/realized_measures.py",  # jump thresholds, load_p_panel
            "./src/settings.py",  # P_ESTIMATION_START_DATE / P_ESTIMATION_END_DATE
            DATA_DIR / "p_panel" / "daily_realized.parquet",
            DATA_DIR / "p_panel" / "tod_factor.parquet",
        ],
        "targets": [DATA_DIR / "p_tail_simulation.parquet"],
        "clean": True,
    }


def task_p_tail_simulation_exhibit():
    """Table, figure and macros for the Monte Carlo of the P tail estimator"""
    return {
        "actions": ["python ./src/p_tail_simulation_exhibit.py"],
        "file_dep": [
            "./src/p_tail_simulation_exhibit.py",
            "./src/simulate_p_tails.py",  # PAPER_TAILS, SIDES
            "./src/estimate_p_tails.py",  # estimation_panel (our move counts)
            "./src/validate_p_panel.py",  # colors, save_figure
            "./src/realized_measures.py",  # load_p_panel
            "./src/settings.py",  # P estimation window
            DATA_DIR / "p_tail_simulation.parquet",
            DATA_DIR / "p_tail_parameters.csv",
            DATA_DIR / "p_panel" / "daily_realized.parquet",
            DATA_DIR / "p_panel" / "increments.parquet",
        ],
        "targets": [
            OUTPUT_DIR / "p_tail_simulation.csv",
            OUTPUT_DIR / "p_tail_simulation_macros.tex",  # LaTeX macros for the report
            OUTPUT_DIR / "p_tail_simulation.png",
            OUTPUT_DIR / "p_tail_simulation.pdf",
        ],
        "clean": True,
    }


def task_p_tail_fit():
    """P tail fit for Table 1: xi, sigma, full-day rate per tail, with their covariance"""
    return {
        "actions": ["python ./src/p_tail_fit.py"],
        "file_dep": [
            "./src/p_tail_fit.py",
            "./src/estimate_p_tails.py",  # the GMM and its covariance
            "./src/jump_risk_premia.py",  # p_intensity (the same rate as Figure 2)
            "./src/realized_measures.py",  # load_p_panel
            "./src/settings.py",  # the P estimation window
            DATA_DIR / "p_panel" / "daily_realized.parquet",
            DATA_DIR / "p_panel" / "increments.parquet",
        ],
        "targets": [DATA_DIR / "p_tail_fit.parquet"],  # read by jump_intensities.py (Table 1)
        "clean": True,
    }


def task_p_tail_sensitivity():
    """P tail estimates by window and truncation level (figure requested by the course staff)"""
    return {
        "actions": ["python ./src/p_tail_sensitivity.py"],
        "file_dep": [
            "./src/p_tail_sensitivity.py",
            "./src/estimate_p_tails.py",  # the GMM, jump-conditioned panel
            "./src/jump_risk_premia.py",  # p_intensity, TRADING_DAYS
            "./src/tail_integrals.py",  # psi
            "./src/simulate_p_tails.py",  # the paper's Table 6 values
            "./src/validate_p_panel.py",  # colors, save_figure
            "./src/realized_measures.py",  # load_full_p_panel
            "./src/settings.py",
            DATA_DIR / "p_panel" / "daily_realized.parquet",
            DATA_DIR / "p_panel" / "increments.parquet",
            DATA_DIR / "p_panel_update" / "daily_realized.parquet",  # windows after 2008
            DATA_DIR / "p_panel_update" / "increments.parquet",
        ],
        "targets": [
            DATA_DIR / "p_tail_sensitivity.parquet",
            OUTPUT_DIR / "p_tail_sensitivity.csv",
            *[
                OUTPUT_DIR / f"{stem}.{ext}"
                for stem in ["p_tail_sensitivity", "p_tail_sensitivity_full", "p_tail_by_window"]
                for ext in ["png", "pdf", "html"]  # html: the ChartBook charts
            ],
        ],
        "clean": True,
    }


def task_var_forecasts():
    """VAR(22) forecasts of volatility to each option's expiry (Figure 2 input; Appendix C)"""
    return {
        "actions": ["python ./src/var_forecasts.py"],
        "file_dep": [
            "./src/var_forecasts.py",
            "./src/estimate_p_tails.py",  # estimation window
            "./src/realized_measures.py",  # load_p_panel
            "./src/risk_neutral_measures.py",  # load_risk_neutral_measures
            "./src/settings.py",  # P_ESTIMATION_START_DATE / P_ESTIMATION_END_DATE
            DATA_DIR / "p_panel" / "daily_realized.parquet",
            DATA_DIR / "risk_neutral_measures.parquet",
        ],
        "targets": [
            DATA_DIR / "expected_cv.parquet",
        ],
        "clean": True,
    }


def task_jump_risk_premia():
    """Daily ERP(k) and VRP(k): P part (P tails, VAR) minus Q part (Figure 1, Table 7)"""
    return {
        "actions": ["python ./src/jump_risk_premia.py"],
        "file_dep": [
            "./src/jump_risk_premia.py",
            "./src/tail_integrals.py",
            "./src/estimate_p_tails.py",  # truncation_level, load_p_tail_parameters
            "./src/var_forecasts.py",  # load_expected_cv
            "./src/risk_neutral_measures.py",  # load_risk_neutral_measures
            "./src/settings.py",
            DATA_DIR / "risk_neutral_measures.parquet",
            DATA_DIR / "expected_cv.parquet",
            DATA_DIR / "p_tail_parameters.csv",
            OUTPUT_DIR / "table7_q_tail_parameters.csv",
        ],
        "targets": [DATA_DIR / "jump_risk_premia.parquet"],
        "clean": True,
    }


def task_figure2():
    """Plot Figure 2 (ERP(k), VRP(k)) and its comparison over the paper's 1996-2008 window"""
    return {
        "actions": ["python ./src/plot_figure2.py"],
        "file_dep": [
            "./src/plot_figure2.py",
            "./src/jump_risk_premia.py",  # load_jump_risk_premia
            "./src/settings.py",
            "./src/chart_text.py",  # caption layout
            DATA_DIR / "jump_risk_premia.parquet",
        ],
        "targets": [
            *[
                OUTPUT_DIR / f"{stem}.{ext}"
                for stem in ["figure2_jump_risk_premia", "figure2_paper_window"]
                for ext in ["png", "pdf", "html"]  # html: the ChartBook charts
            ],
            OUTPUT_DIR / "figure2_summary.csv",
            OUTPUT_DIR / "figure2_summary.tex",  # LaTeX macros for the report
        ],
        "clean": True,
    }


def task_tail_risk_shares():
    """Share of the equity and variance risk premia due to jumps beyond 10% (Sections 5.1-5.2, Table 2)"""
    return {
        "actions": ["python ./src/tail_risk_shares.py"],
        "file_dep": [
            "./src/tail_risk_shares.py",
            "./src/var_forecasts.py",  # the VAR (Appendix C)
            "./src/plot_figure2.py",  # figure2_summary: the median ERP(k)
            "./src/jump_risk_premia.py",  # load_jump_risk_premia
            "./src/realized_measures.py",  # load_p_panel
            "./src/settings.py",  # the window
            DATA_DIR / "p_panel" / "daily_realized.parquet",
            DATA_DIR / "p_panel" / "increments.parquet",  # read by load_p_panel
            DATA_DIR / "risk_neutral_measures.parquet",
            DATA_DIR / "jump_risk_premia.parquet",
        ],
        "targets": [
            OUTPUT_DIR / "tail_risk_shares.csv",
            OUTPUT_DIR / "tail_risk_shares.tex",
            OUTPUT_DIR / "tail_risk_share_macros.tex",  # LaTeX macros for the report
        ],
        "clean": True,
    }


def task_update():
    """The update: the exhibits recomputed on the data after the paper, through UPDATE_END_DATE"""
    from pull_optionmetrics import option_file_path, option_years
    from samples import UPDATE

    def update_path(stem, ext, folder=DATA_DIR):
        return UPDATE.path(folder, stem, ext)

    common = ["./src/settings.py", "./src/samples.py"]  # UPDATE_END_DATE moves it all
    options_dir = DATA_DIR / "optionmetrics_update"
    raw_options = [
        *[
            option_file_path(year, DATA_DIR, UPDATE)
            for year in option_years(UPDATE.data_start, UPDATE.data_end)
        ],
        options_dir / "spx_forward_prices.parquet",
        options_dir / "zero_curve.parquet",
    ]
    clean_options = update_path("spx_options_clean", "parquet")
    q_measures = [
        DATA_DIR / "q_tail_measures.parquet",
        update_path("q_tail_measures", "parquet"),
    ]
    p_panels = [
        DATA_DIR / "p_panel" / "daily_realized.parquet",
        DATA_DIR / "p_panel" / "increments.parquet",
        DATA_DIR / "p_panel_update" / "daily_realized.parquet",
        DATA_DIR / "p_panel_update" / "increments.parquet",
    ]

    yield {
        "name": "pull_optionmetrics",
        "doc": "Pull SPX options (standard monthlies), forwards, zero curve, index after END_DATE (WRDS)",
        "actions": ["python ./src/pull_optionmetrics.py update"],
        "file_dep": [*common, "./src/pull_optionmetrics.py"],
        "targets": [*raw_options, options_dir / "spx_index.parquet"],
        "clean": [],
    }
    yield {
        "name": "clean_optionmetrics",
        "doc": "Filter the update's options to the nearest-maturity OTM panel",
        "actions": ["python ./src/clean_optionmetrics.py update"],
        "file_dep": [*common, "./src/clean_optionmetrics.py", *raw_options],
        "targets": [
            clean_options,
            OUTPUT_DIR / "optionmetrics_filter_counts_update.csv",
            OUTPUT_DIR / "optionmetrics_filter_counts_update.tex",
        ],
        "clean": True,
    }
    yield {
        "name": "risk_neutral_measures",
        "doc": "Daily RT^Q, LT^Q and QV^Q of the update (Figure 1's series)",
        "actions": ["python ./src/risk_neutral_measures.py update"],
        "file_dep": [*common, "./src/risk_neutral_measures.py", clean_options],
        "targets": [update_path("risk_neutral_measures", "parquet")],
        "clean": True,
    }
    yield {
        "name": "q_tail_measures",
        "doc": "Daily tail measures of the update at Table 7's six moneyness levels",
        "actions": ["python ./src/q_tail_measures.py update"],
        "file_dep": [
            *common,
            "./src/q_tail_measures.py",
            "./src/risk_neutral_measures.py",
            "./src/tail_integrals.py",
            clean_options,
        ],
        "targets": [update_path("q_tail_measures", "parquet")],
        "clean": True,
    }
    yield {
        "name": "table7",
        "doc": "Table 7 re-estimated on Jan 1996 - UPDATE_END_DATE",
        "actions": ["python ./src/estimate_q_tails.py update"],
        "file_dep": [
            *common,
            "./src/estimate_q_tails.py",
            "./src/q_tail_measures.py",
            "./src/tail_integrals.py",
            *q_measures,
        ],
        "targets": [
            update_path("table7_q_tail_parameters", "csv", OUTPUT_DIR),
            update_path("table7_q_tail_parameters", "tex", OUTPUT_DIR),
            update_path("table7_tail_means", "csv", OUTPUT_DIR),
            update_path("table7_tail_means", "tex", OUTPUT_DIR),
            update_path("table7_tail_fit", "png", OUTPUT_DIR),
            update_path("table7_tail_fit", "pdf", OUTPUT_DIR),
        ],
        "clean": True,
    }
    yield {
        "name": "p_tails",
        "doc": "P tail parameters re-estimated on Sep 2003 - UPDATE_END_DATE (joined P panels)",
        "actions": ["python ./src/estimate_p_tails.py update"],
        "file_dep": [
            *common,
            "./src/estimate_p_tails.py",
            "./src/estimate_q_tails.py",
            "./src/realized_measures.py",
            *p_panels,
        ],
        "targets": [update_path("p_tail_parameters", "csv")],
        "clean": True,
    }
    yield {
        "name": "p_tail_fit",
        "doc": "P tail fit for the update's Table 1",
        "actions": ["python ./src/p_tail_fit.py update"],
        "file_dep": [
            *common,
            "./src/p_tail_fit.py",
            "./src/estimate_p_tails.py",
            "./src/jump_risk_premia.py",
            "./src/realized_measures.py",
            *p_panels,
        ],
        "targets": [update_path("p_tail_fit", "parquet")],
        "clean": True,
    }
    yield {
        "name": "table1",
        "doc": "Table 1 re-estimated (Q and P through UPDATE_END_DATE)",
        "actions": ["python ./src/jump_intensities.py update"],
        "file_dep": [
            *common,
            "./src/jump_intensities.py",
            "./src/estimate_q_tails.py",
            "./src/q_tail_measures.py",
            "./src/tail_integrals.py",
            *q_measures,
            update_path("p_tail_fit", "parquet"),
        ],
        "targets": [
            *[
                update_path("table1_jump_intensities", ext, OUTPUT_DIR)
                for ext in ("csv", "tex", "png", "pdf", "html")
            ],
            update_path("table1_jump_intensities", "parquet"),
        ],
        "clean": True,
    }
    yield {
        "name": "pull_fred_vix",
        "doc": "Pull the CBOE VIX (FRED) over the update, to validate its implied variance",
        "actions": ["python ./src/pull_fred.py update"],
        "file_dep": [*common, "./src/pull_fred.py"],
        "targets": [update_path("fred_vix", "parquet")],
        "clean": [],
    }
    yield {
        "name": "var_forecasts",
        "doc": "Expected CV per option day: the replication's VAR held fixed, and re-estimated",
        "actions": ["python ./src/var_forecasts.py update"],
        "file_dep": [
            *common,
            "./src/var_forecasts.py",
            "./src/estimate_p_tails.py",
            "./src/realized_measures.py",
            "./src/risk_neutral_measures.py",
            *p_panels,
            DATA_DIR / "risk_neutral_measures.parquet",
            update_path("risk_neutral_measures", "parquet"),
        ],
        "targets": [
            update_path("expected_cv", "parquet"),
            DATA_DIR / "expected_cv_update_reestimated.parquet",
        ],
        "clean": True,
    }
    yield {
        "name": "jump_risk_premia",
        "doc": "Figure 2's premia: fixed-parameter baseline and re-estimated robustness line",
        "actions": ["python ./src/jump_risk_premia.py update"],
        "file_dep": [
            *common,
            "./src/jump_risk_premia.py",
            "./src/estimate_p_tails.py",
            "./src/var_forecasts.py",
            "./src/tail_integrals.py",
            "./src/risk_neutral_measures.py",
            DATA_DIR / "risk_neutral_measures.parquet",
            update_path("risk_neutral_measures", "parquet"),
            DATA_DIR / "expected_cv.parquet",
            update_path("expected_cv", "parquet"),
            DATA_DIR / "expected_cv_update_reestimated.parquet",
            DATA_DIR / "p_tail_parameters.csv",
            update_path("p_tail_parameters", "csv"),
            OUTPUT_DIR / "table7_q_tail_parameters.csv",
            update_path("table7_q_tail_parameters", "csv", OUTPUT_DIR),
        ],
        "targets": [
            update_path("jump_risk_premia", "parquet"),
            DATA_DIR / "jump_risk_premia_update_reestimated.parquet",
        ],
        "clean": True,
    }
    yield {
        "name": "validate_p_panel",
        "doc": "Summary of the update's P panel, by year",
        "actions": ["python ./src/validate_p_panel.py update"],
        "file_dep": [
            *common,
            "./src/validate_p_panel.py",
            "./src/realized_measures.py",
            DATA_DIR / "p_panel_update" / "daily_realized.parquet",
        ],
        "targets": [
            *[update_path("p_panel_summary", ext, OUTPUT_DIR) for ext in ("csv", "tex")],
        ],
        "clean": True,
    }
    yield {
        "name": "exhibits",
        "doc": "Figures 1, 2, 6 and Tables 7, 1: paper, replication and update together",
        "actions": ["python ./src/update_exhibits.py"],
        "file_dep": [
            *common,
            "./src/update_exhibits.py",
            "./src/plot_figure2.py",  # PAPER_MEDIAN_ERP
            "./src/plot_figure6.py",
            "./src/jump_intensities.py",
            "./src/estimate_q_tails.py",
            "./src/jump_risk_premia.py",
            "./src/risk_neutral_measures.py",
            "./src/pull_fred.py",
            "./src/realized_measures.py",
            "./src/clean_taq.py",  # session_closes, for the TAQ vs CRSP check
            "./src/pull_crsp_spy.py",
            "./src/estimate_p_tails.py",
            "./src/chart_text.py",
            MANUAL_DATA_DIR / "figure_a1_tod_digitized.csv",
            update_path("p_tail_parameters", "csv"),
            DATA_DIR / "taq" / "spy_bars_5min_update.parquet",
            DATA_DIR / "crsp_spy_daily.parquet",
            DATA_DIR / "risk_neutral_measures.parquet",
            update_path("risk_neutral_measures", "parquet"),
            update_path("fred_vix", "parquet"),
            *p_panels,
            DATA_DIR / "jump_risk_premia.parquet",
            update_path("jump_risk_premia", "parquet"),
            DATA_DIR / "jump_risk_premia_update_reestimated.parquet",
            OUTPUT_DIR / "table7_q_tail_parameters.csv",
            update_path("table7_q_tail_parameters", "csv", OUTPUT_DIR),
            OUTPUT_DIR / "table1_jump_intensities.csv",
            update_path("table1_jump_intensities", "csv", OUTPUT_DIR),
        ],
        "targets": [
            *[
                OUTPUT_DIR / f"figure{n}_update.{ext}"
                for n in (1, 2, 6)
                for ext in ("png", "pdf", "html")
            ],
            *[
                OUTPUT_DIR / f"table{n}_update.{ext}"
                for n in (7, 1)
                for ext in ("csv", "tex")
            ],
            OUTPUT_DIR / "update_summary.csv",
            OUTPUT_DIR / "update_macros.tex",
        ],
        "clean": True,
    }


def task_summary_stats():
    """Generate summary statistics tables"""
    file_dep = ["./src/example_table.py"]
    file_output = [
        "example_table.tex",
        "pandas_to_latex_simple_table1.tex",
    ]
    targets = [OUTPUT_DIR / file for file in file_output]

    return {
        "actions": [
            "python ./src/example_table.py",
            "python ./src/pandas_to_latex_demo.py",
        ],
        "targets": targets,
        "file_dep": file_dep,
        "clean": True,
    }


def task_example_plot():
    """Example plots"""
    file_dep = [Path("./src") / file for file in ["example_plot.py"]]
    file_output = ["example_plot.png"]
    targets = [OUTPUT_DIR / file for file in file_output]

    return {
        "actions": [
            "python ./src/example_plot.py",
        ],
        "targets": targets,
        "file_dep": file_dep,
        "clean": True,
    }


def task_chart_pages():
    """Chart pages for the ChartBook site from the PNG figures (validation, monitor)"""
    from chart_pages import CHART_PAGES

    return {
        "actions": ["python ./src/chart_pages.py"],
        "file_dep": [
            "./src/chart_pages.py",
            *[OUTPUT_DIR / f"{stem}.png" for stem in CHART_PAGES],
        ],
        "targets": [OUTPUT_DIR / f"{stem}.html" for stem in CHART_PAGES],
        "clean": True,
    }


notebook_tasks = {
    "01_walkthrough.ipynb.py": {
        "path": "./src/01_walkthrough.ipynb.py",
        # The data and exhibits the walkthrough reads (it reruns when they change).
        "file_dep": [
            "./src/jump_risk_premia.py",
            "./src/realized_measures.py",
            "./src/risk_neutral_measures.py",
            "./src/settings.py",  # the sample windows it reads and quotes
            DATA_DIR / "risk_neutral_measures.parquet",
            DATA_DIR / "jump_risk_premia.parquet",
            DATA_DIR / "p_panel" / "daily_realized.parquet",
            OUTPUT_DIR / "optionmetrics_filter_counts.csv",
            OUTPUT_DIR / "option_coverage.png",
            OUTPUT_DIR / "p_panel_summary.csv",
            OUTPUT_DIR / "figure1_implied_measures.png",
            OUTPUT_DIR / "figure1_summary.csv",
            OUTPUT_DIR / "validation_vix_summary.csv",
            OUTPUT_DIR / "validation_vix.png",
            OUTPUT_DIR / "table7_q_tail_parameters.csv",
            OUTPUT_DIR / "table7_tail_fit.png",
            OUTPUT_DIR / "table5.csv",
            "./src/table5_monte_carlo.py",  # the paper's Table 5 values
            "./src/table_pages.py",  # table5_bias
            OUTPUT_DIR / "table1_jump_intensities.csv",
            OUTPUT_DIR / "figure2_paper_window.png",
            OUTPUT_DIR / "figure2_jump_risk_premia.png",
            OUTPUT_DIR / "figure2_summary.csv",
            OUTPUT_DIR / "figure6_time_of_day.png",
            OUTPUT_DIR / "figure6_summary.csv",
            "./src/plot_figure6.py",
            "./src/samples.py",
            DATA_DIR / "p_panel_update" / "tod_factor.parquet",
            OUTPUT_DIR / "update_summary.csv",
            OUTPUT_DIR / "figure1_update.png",
            OUTPUT_DIR / "figure2_update.png",
            OUTPUT_DIR / "figure6_update.png",
            OUTPUT_DIR / "table7_update.csv",
            OUTPUT_DIR / "table1_update.csv",
        ],
        "targets": [OUTPUT_DIR / "01_walkthrough.ipynb"],  # the .html is added below
    },
}


# fmt: off
def task_run_notebooks():
    """Preps the notebooks for presentation format.
    Execute notebooks if the script version of it has been changed.
    """
    for notebook in notebook_tasks.keys():
        pyfile_path = Path(notebook_tasks[notebook]["path"])
        notebook_path = pyfile_path.with_suffix("")  # strips .py, leaves .ipynb
        notebook_name = notebook_path.stem  # e.g. "01_example_notebook_interactive"
        yield {
            "name": notebook,
            "actions": [
                """python -c "import sys; from datetime import datetime; print(f'Start """ + notebook + """: {datetime.now()}', file=sys.stderr)" """,
                f"jupytext --to notebook --output {notebook_path} {pyfile_path}",
                jupyter_execute_notebook(notebook_path),
                jupyter_to_html(notebook_path),
                mv(notebook_path, OUTPUT_DIR),
                """python -c "import sys; from datetime import datetime; print(f'End """ + notebook + """: {datetime.now()}', file=sys.stderr)" """,
            ],
            "file_dep": [
                pyfile_path,
                *notebook_tasks[notebook]["file_dep"],
            ],
            "targets": [
                OUTPUT_DIR / f"{notebook_name}.html",
                *notebook_tasks[notebook]["targets"],
            ],
            "clean": True,
        }
# fmt: on

###############################################################
## Task below is for LaTeX compilation
###############################################################


def report_inputs(tex_path="./reports/report.tex"):
    """The generated files a LaTeX document reads: every ``\\PathToOutput/<file>`` in it.

    Read from the document itself, so adding a table or figure to the report adds
    it as a dependency without editing this file.
    """
    import re

    text = Path(tex_path).read_text(encoding="utf-8")
    names = re.findall(r"\\PathToOutput/([\w.\-]+)", text)
    return [OUTPUT_DIR / name for name in sorted(set(names))]


def task_report_macros():
    """LaTeX macros and the Table 5 comparison for the report, from the exhibits' CSV files"""
    return {
        "actions": ["python ./src/report_macros.py"],
        "file_dep": [
            "./src/report_macros.py",
            "./src/table_pages.py",  # table5_bias, table7_gaps
            "./src/table5_monte_carlo.py",  # the paper's Table 5 values
            "./src/settings.py",  # the P estimation window (largest 5-minute moves)
            OUTPUT_DIR / "table7_q_tail_parameters.csv",
            OUTPUT_DIR / "table5.csv",
            OUTPUT_DIR / "table1_jump_intensities.csv",
            OUTPUT_DIR / "optionmetrics_filter_counts.csv",
            OUTPUT_DIR / "validation_vix_summary.csv",
            OUTPUT_DIR / "q_tail_checks.csv",
            OUTPUT_DIR / "tail_extrapolation_check.csv",
            OUTPUT_DIR / "p_panel_summary.csv",
            DATA_DIR / "p_panel" / "increments.parquet",
        ],
        "targets": [
            OUTPUT_DIR / "report_macros.tex",
            OUTPUT_DIR / "table5_comparison.tex",
        ],
        "clean": True,
    }


def task_compile_latex_docs():
    """Compile the project report (reports/report.tex) to a PDF"""
    file_dep = [
        "./reports/report.tex",
        "./reports/my_article_header.sty",
        "./reports/my_common_header.sty",
        # Every table, figure and macro file the report reads. The report typesets
        # a placeholder for a missing table or figure instead of failing, so
        # listing them here makes doit build them first.
        *report_inputs("./reports/report.tex"),
    ]

    return {
        "actions": [
            "latexmk -xelatex -halt-on-error -interaction=nonstopmode -cd ./reports/report.tex",  # Compile
            "latexmk -xelatex -halt-on-error -c -cd ./reports/report.tex",  # Clean
        ],
        "targets": ["./reports/report.pdf"],
        "file_dep": file_dep,
        "clean": True,
    }


sphinx_targets = [
    "./docs/index.html",
]


def task_build_chartbook_site():
    """Build the ChartBook site (docs/) from chartbook.toml, the notebook and docs_src/"""
    from chart_pages import CHART_PAGES
    from pull_taq import taq_file_path, taq_months

    notebook_scripts = [
        Path(notebook_tasks[notebook]["path"]) for notebook in notebook_tasks.keys()
    ]
    file_dep = [
        "./README.md",
        "./chartbook.toml",
        "./docs_src/site/monitor.md",
        *notebook_scripts,
        # The site's own pages (project overview, goals, ...), so editing one rebuilds it
        *sorted(p for p in Path("docs_src").rglob("*") if p.is_file()),
        # Charts registered in chartbook.toml
        OUTPUT_DIR / "figure1_implied_measures.html",
        OUTPUT_DIR / "figure2_jump_risk_premia.html",
        OUTPUT_DIR / "figure2_paper_window.html",
        OUTPUT_DIR / "figure6_time_of_day.html",
        OUTPUT_DIR / "table1_jump_intensities.html",
        OUTPUT_DIR / "table5_monte_carlo.html",
        OUTPUT_DIR / "table7_q_tail_parameters.html",
        OUTPUT_DIR / "p_tail_sensitivity.html",
        OUTPUT_DIR / "p_tail_sensitivity_full.html",
        OUTPUT_DIR / "p_tail_by_window.html",
        OUTPUT_DIR / "figure1_update.html",
        OUTPUT_DIR / "figure2_update.html",
        OUTPUT_DIR / "figure6_update.html",
        OUTPUT_DIR / "table1_jump_intensities_update.html",
        # The validation figures and the monitor's, as chart pages (task chart_pages)
        *[OUTPUT_DIR / f"{stem}.html" for stem in CHART_PAGES],
        # Raw pulls and cleaned panels registered as dataframes
        *_optionmetrics_raw_files(),
        DATA_DIR / "optionmetrics" / "spx_index.parquet",
        DATA_DIR / "spx_options_clean.parquet",
        *[taq_file_path(y, m) for y, m in taq_months()],
        DATA_DIR / "taq" / "spy_bars_5min.parquet",
        DATA_DIR / "crsp_spy_daily.parquet",
        DATA_DIR / "fred_vix.parquet",
        DATA_DIR / "bpq_sp500_rv_5min.parquet",
    ]

    return {
        "actions": [
            "chartbook docs build -f",
        ],  # Use docs as build destination (chartbook 0.6: `build` became `docs build`)
        "targets": sphinx_targets,
        "file_dep": file_dep,
        "task_dep": [
            "run_notebooks",
        ],
        "clean": True,
    }


def task_run_pytest():
    """Run pytest and save results to OUTPUT_DIR"""
    src_py_files = list(Path("./src").glob("*.py"))
    test_output = OUTPUT_DIR / "pytest_results.xml"

    def run_pytest():
        import subprocess

        result = subprocess.run(
            ["pytest", f"--junitxml={test_output}"],
        )
        if result.returncode != 0:
            # Remove the XML so doit won't consider the target up-to-date
            Path(test_output).unlink(missing_ok=True)
            raise RuntimeError(f"pytest failed with exit code {result.returncode}")

    return {
        "actions": [run_pytest],
        "targets": [test_output],
        "file_dep": src_py_files,
        "clean": True,
        "verbosity": 2,
    }


# A plain `doit` runs every task but `update_monitor`, which appends to the history
# that `fill_history` builds and extends it past LIVE_BACKFILL_END_DATE: run it by
# name (`doit update_monitor`), as the nightly workflow does. `monitor_parameters` is
# also by name: it rewrites the tracked data_manual/monitor_parameters.json (the last
# digits move run to run), so a clean clone's build must not dirty git status.
BY_NAME_ONLY = {"task_update_monitor", "task_monitor_parameters"}
DOIT_CONFIG["default_tasks"] = [
    name[len("task_") :]
    for name in list(globals())
    if name.startswith("task_") and name not in BY_NAME_ONLY
]
