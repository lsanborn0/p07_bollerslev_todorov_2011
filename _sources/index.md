# Tails, Fears, and Risk Premia


```{raw} html
<p class="cb-freshness">Code updated <time class="cb-relative-time" datetime="2026-12-07T05:58:51+00:00" title="2026-12-07 05:58 UTC">2026-12-07</time></p>
```


Last updated: {sub-ref}`today`



```{toctree}
:maxdepth: 1
:caption: Project Notes

project_overview
monitor
```



## Table of Contents

```{toctree}
:maxdepth: 1
:caption: Notebooks 📖
Walkthrough: replicating Bollerslev and Todorov (2011) <cb/notebooks/lsanborn0--p07_bollerslev_todorov_2011/01_walkthrough>
```



```{toctree}
:maxdepth: 1
:caption: Pipeline Charts 📈
cb/charts.md
```

```{postlist}
:format: "{title}"
```


```{toctree}
:maxdepth: 1
:caption: Pipeline Dataframes 📊
cb/dataframes/lsanborn0--p07_bollerslev_todorov_2011/bpq_sp500_rv_5min.md
cb/dataframes/lsanborn0--p07_bollerslev_todorov_2011/crsp_spy_daily.md
cb/dataframes/lsanborn0--p07_bollerslev_todorov_2011/fred_vix.md
cb/dataframes/lsanborn0--p07_bollerslev_todorov_2011/jump_risk_premia.md
cb/dataframes/lsanborn0--p07_bollerslev_todorov_2011/jump_risk_premia_update.md
cb/dataframes/lsanborn0--p07_bollerslev_todorov_2011/jump_risk_premia_update_reestimated.md
cb/dataframes/lsanborn0--p07_bollerslev_todorov_2011/monitor_history.md
cb/dataframes/lsanborn0--p07_bollerslev_todorov_2011/optionmetrics_spx_forwards.md
cb/dataframes/lsanborn0--p07_bollerslev_todorov_2011/optionmetrics_spx_index.md
cb/dataframes/lsanborn0--p07_bollerslev_todorov_2011/optionmetrics_spx_options.md
cb/dataframes/lsanborn0--p07_bollerslev_todorov_2011/optionmetrics_zero_curve.md
cb/dataframes/lsanborn0--p07_bollerslev_todorov_2011/p_daily_realized.md
cb/dataframes/lsanborn0--p07_bollerslev_todorov_2011/p_daily_realized_update.md
cb/dataframes/lsanborn0--p07_bollerslev_todorov_2011/p_increments.md
cb/dataframes/lsanborn0--p07_bollerslev_todorov_2011/p_tail_sensitivity.md
cb/dataframes/lsanborn0--p07_bollerslev_todorov_2011/p_tod_factor.md
cb/dataframes/lsanborn0--p07_bollerslev_todorov_2011/p_tod_factor_update.md
cb/dataframes/lsanborn0--p07_bollerslev_todorov_2011/risk_neutral_measures.md
cb/dataframes/lsanborn0--p07_bollerslev_todorov_2011/risk_neutral_measures_update.md
cb/dataframes/lsanborn0--p07_bollerslev_todorov_2011/spx_options_clean.md
cb/dataframes/lsanborn0--p07_bollerslev_todorov_2011/spy_bars_5min.md
cb/dataframes/lsanborn0--p07_bollerslev_todorov_2011/table1_jump_intensities.md
cb/dataframes/lsanborn0--p07_bollerslev_todorov_2011/table1_jump_intensities_update.md
cb/dataframes/lsanborn0--p07_bollerslev_todorov_2011/table5_monte_carlo.md
cb/dataframes/lsanborn0--p07_bollerslev_todorov_2011/table7_q_tail_parameters.md
cb/dataframes/lsanborn0--p07_bollerslev_todorov_2011/taq_spy_bars_raw.md
```









## Pipeline Specs
| Pipeline Name                   | Tails, Fears, and Risk Premia                       |
|---------------------------------|--------------------------------------------------------|
| Pipeline ID                     | [lsanborn0/p07_bollerslev_todorov_2011](./index.md)              |
| Maintainer                      | Landin Sanborn, James Rosenberger, Henry Felgenhauer, Shawn You               |
| Contributors                    | Landin Sanborn, James Rosenberger, Henry Felgenhauer, Shawn You |
| Repository                     | https://github.com/lsanborn0/p07_bollerslev_todorov_2011                  |
| Pipeline Web Page               | <a href="file:///Users/jamesrosenberger/Desktop/FINM32800/p07_bollerslev_todorov_2011/docs/index.html">Pipeline Web Page</a> |
| Date of Last Code Update        | 2026-12-07 05:58:51 UTC           |
| OS Compatibility                | Windows, Linux, macOS |
| Linked Dataframes               |  [lsanborn0/p07_bollerslev_todorov_2011:bpq_sp500_rv_5min](cb/dataframes/lsanborn0--p07_bollerslev_todorov_2011/bpq_sp500_rv_5min.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:crsp_spy_daily](cb/dataframes/lsanborn0--p07_bollerslev_todorov_2011/crsp_spy_daily.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:fred_vix](cb/dataframes/lsanborn0--p07_bollerslev_todorov_2011/fred_vix.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:jump_risk_premia](cb/dataframes/lsanborn0--p07_bollerslev_todorov_2011/jump_risk_premia.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:jump_risk_premia_update](cb/dataframes/lsanborn0--p07_bollerslev_todorov_2011/jump_risk_premia_update.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:jump_risk_premia_update_reestimated](cb/dataframes/lsanborn0--p07_bollerslev_todorov_2011/jump_risk_premia_update_reestimated.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:monitor_history](cb/dataframes/lsanborn0--p07_bollerslev_todorov_2011/monitor_history.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:optionmetrics_spx_forwards](cb/dataframes/lsanborn0--p07_bollerslev_todorov_2011/optionmetrics_spx_forwards.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:optionmetrics_spx_index](cb/dataframes/lsanborn0--p07_bollerslev_todorov_2011/optionmetrics_spx_index.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:optionmetrics_spx_options](cb/dataframes/lsanborn0--p07_bollerslev_todorov_2011/optionmetrics_spx_options.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:optionmetrics_zero_curve](cb/dataframes/lsanborn0--p07_bollerslev_todorov_2011/optionmetrics_zero_curve.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:p_daily_realized](cb/dataframes/lsanborn0--p07_bollerslev_todorov_2011/p_daily_realized.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:p_daily_realized_update](cb/dataframes/lsanborn0--p07_bollerslev_todorov_2011/p_daily_realized_update.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:p_increments](cb/dataframes/lsanborn0--p07_bollerslev_todorov_2011/p_increments.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:p_tail_sensitivity](cb/dataframes/lsanborn0--p07_bollerslev_todorov_2011/p_tail_sensitivity.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:p_tod_factor](cb/dataframes/lsanborn0--p07_bollerslev_todorov_2011/p_tod_factor.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:p_tod_factor_update](cb/dataframes/lsanborn0--p07_bollerslev_todorov_2011/p_tod_factor_update.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:risk_neutral_measures](cb/dataframes/lsanborn0--p07_bollerslev_todorov_2011/risk_neutral_measures.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:risk_neutral_measures_update](cb/dataframes/lsanborn0--p07_bollerslev_todorov_2011/risk_neutral_measures_update.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:spx_options_clean](cb/dataframes/lsanborn0--p07_bollerslev_todorov_2011/spx_options_clean.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:spy_bars_5min](cb/dataframes/lsanborn0--p07_bollerslev_todorov_2011/spy_bars_5min.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:table1_jump_intensities](cb/dataframes/lsanborn0--p07_bollerslev_todorov_2011/table1_jump_intensities.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:table1_jump_intensities_update](cb/dataframes/lsanborn0--p07_bollerslev_todorov_2011/table1_jump_intensities_update.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:table5_monte_carlo](cb/dataframes/lsanborn0--p07_bollerslev_todorov_2011/table5_monte_carlo.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:table7_q_tail_parameters](cb/dataframes/lsanborn0--p07_bollerslev_todorov_2011/table7_q_tail_parameters.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:taq_spy_bars_raw](cb/dataframes/lsanborn0--p07_bollerslev_todorov_2011/taq_spy_bars_raw.md)<br>  |


**Build Commands:**
```
doit
```



## About this project

Replication of "Tails, Fears, and Risk Premia" by Bollerslev and Todorov
(Journal of Finance, 2011). Exhibit numbers follow the January 2011 working
paper version linked from the course site.

**Project site:** <https://lsanborn0.github.io/p07_bollerslev_todorov_2011/>, the
ChartBook site built by `doit build_chartbook_site`. It has every exhibit, the
cleaned data panels and raw pulls (schema and a five-row glimpse), the
data-validation charts and the live monitor.

## Quick Start

### 1. Prerequisites

- **Python 3.12.** Use 3.12 specifically: pandas 2.2 crashes on Python 3.14
  (segmentation fault when reading dates), and CI tests against 3.12.
- **A WRDS account with OptionMetrics and TAQ access.** The first time you connect,
  the `wrds` package asks for your password and offers to save it to
  `~/.pgpass`; say yes so `doit` can run unattended afterwards.
- **A Databento API key** (for the live Investor Fears monitor; free under the
  course's CME Globex subscription, every query is checked to cost $0.00 before
  it is downloaded). Create one at [databento.com](https://databento.com)
  under Account > API keys. Only the monitor's tasks need it, but plain `doit`
  runs them, so set it before your first `doit`.
- **LaTeX** (only for compiling the report): TeX Live
  ([windows](https://tug.org/texlive/windows.html#install)) or
  [MacTeX](https://tug.org/mactex/mactex-download.html).

### 2. Create the environment

With conda:
```bash
conda create -n p07 python=3.12
conda activate p07
pip install -r requirements.txt
```
or with venv (make sure `python3.12` is the interpreter):
```bash
python3.12 -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### 3. Configure secrets

```bash
cp .env.example .env
```
Then edit `.env` and set `WRDS_USERNAME` to your WRDS username and
`DATABENTO_API_KEY` to your Databento key. `.env` is
git-ignored; never commit it. Sample dates are *not* in `.env`: they are
committed constants in `src/settings.py` (`START_DATE`, `END_DATE`,
`ESTIMATION_END_DATE`, `SPY_START_DATE`, `UPDATE_END_DATE` and the other
`*_DATE` settings), so everyone builds the same sample. `settings.py` ignores a
date set in `.env`, in an environment variable or on the command line, and warns
(`src/test_settings.py`).

### 4. Run

Once per machine, tell ChartBook (0.6) that this folder's build is yours to run.
Without it, the site step renders in a restricted mode and `chartbook run`
refuses to run the build:
```bash
chartbook trust
```

Everything:
```bash
doit
```
(`chartbook run` does the same: it runs `doit`, the `build` script in
`chartbook.toml`, then checks that every declared output was written.)
Only Figure 1 and its data validation (pulls ~730k option rows from WRDS in
about a minute on the first run):
```bash
doit figure1 validate_options
```
Only Table 7 and its data validation (reuses the cleaned options; the
six-moneyness measures and the validation each take about three minutes):
```bash
doit table7 validate_q_tails
```
Only Table 1 and its data validation (reuses Table 7's six measures and the P
tail fit; from a fresh clone it also pulls the TAQ bars and CRSP's SPY file for
the P side; pricing the deeper options for the validation takes about four
minutes):
```bash
doit table1 validate_tail_extrapolation
```
Only the SPY 5-minute bars from TAQ (one WRDS login, then one query per month
from September 2003 to December 2008; an interrupted pull resumes where it
stopped):
```bash
doit pull:taq_spy clean_taq
```
Figure 2 and its P-side inputs (the P tail estimates and the VAR volatility
forecasts). This builds the P panel, Figure 1's option measures and Table 7
first if you don't have them yet:
```bash
doit figure2
```
The report, `reports/report.pdf`: every table and figure the pipeline makes,
with captions whose numbers are LaTeX macros written by the scripts (needs
LaTeX; builds whatever exhibits it reads first):
```bash
doit compile_latex_docs
```
Plain `doit` also pulls the TAQ months after `END_DATE`, through
`UPDATE_END_DATE` (Aug 29, 2025: about 17 years of SPY bars, one WRDS query per month), and
BPQ's realized measures (a public download): the P sensitivity figures need the
first, the BPQ check the second. It also builds the update below (SPX options
through `UPDATE_END_DATE`), which the walkthrough notebook and the ChartBook site
show, so `doit run_notebooks` and `doit build_chartbook_site` build it too. To
build without any of these, name the tasks, e.g. `doit figure2`.

The update (every exhibit recomputed on January 2009 through `UPDATE_END_DATE`;
see "Update" below). On the first run it pulls about 17 years of SPX options
from WRDS; the replication's files are not touched:
```bash
doit update
```

Plain `doit` also builds the live monitor's history (`doit fill_history`), which
pulls CME E-mini data from Databento and therefore needs `DATABENTO_API_KEY`. It
backfills from `LIVE_START_DATE` through the fixed `LIVE_BACKFILL_END_DATE` in
`src/settings.py`, so everyone building a commit gets the same history; the first run
takes a while (roughly an hour; sessions are pulled several at a time and cached, so an interrupted run resumes). To
build everything else without a key, name the tasks, e.g. `doit figure2`. The nightly
update, `doit update_monitor`, extends the history past that date and is not part of
plain `doit`; run it by name.

`doit` tracks file dependencies, so rerunning only redoes steps whose code or
inputs changed. `doit list` shows all tasks.

If a pull task fails with `EOFError: EOF when reading a line`, `wrds` could
not log in with your saved `~/.pgpass` and tried to prompt for a password.
Run `cd src && python -c "import wrds; wrds.Connection()"` once to log in
interactively (and approve Duo if asked), then rerun `doit`.

### 5. Test

```bash
pytest
```
Unit tests use synthetic data and always run. Replication and data-validation
tests read the pulled data and are skipped (with a message) if it is missing,
which is what happens in GitHub Actions.

## Figure 1: Risk-neutral implied measures

Pipeline (`doit figure1`):

| Step | File | Output |
|---|---|---|
| Pull SPX options, forwards, zero curve (OptionMetrics) | `src/pull_optionmetrics.py` | `_data/optionmetrics/*.parquet` |
| Clean to nearest-maturity OTM panel | `src/clean_optionmetrics.py` | `_data/spx_options_clean.parquet`, `_output/optionmetrics_filter_counts.{csv,tex}` |
| Compute daily RT^Q(k), LT^Q(k), QV^Q | `src/risk_neutral_measures.py` | `_data/risk_neutral_measures.parquet` |
| Plot | `src/plot_figure1.py` | `_output/figure1_implied_measures.{png,pdf}` |
| Validate against CBOE VIX (FRED) | `src/pull_fred.py`, `src/validate_options.py` | `_output/validation_vix*.{png,pdf,csv,tex}`, `_output/option_coverage.{png,pdf}` |

Implementation choices (all from Section 4.2 and footnotes 28-29 of the
working paper unless noted):

- **Contracts:** standard AM-settled monthly SPX options (secid 108105); weeklies,
  end-of-month, and PM-settled quarterlies are dropped.
- **Quote filters:** bid > 0, ask > bid, implied volatility available
  (Carr and Wu style).
- **Maturity:** the nearest expiration with at least 8 calendar days left.
- **Tails:** implied vols of OTM options are linearly interpolated to
  K/F = 0.9 (puts) and 1.1 (calls); if no option is deeper OTM than the
  target, the deepest available IV is used. Prices come from Black's formula
  on the OptionMetrics forward.
- **Implied vols (deviation from the paper):** the paper uses OptionMetrics'
  implied vols directly. Those are computed with OptionMetrics' own spot,
  dividend, rate, and maturity inputs, so pricing them with our forward and
  maturity does not reproduce the market quotes, and the error blows up near
  expiry. We instead back the vols out of the mid quotes with the same
  forward and maturity used for pricing, so the tail measures are consistent
  with observed prices. This lowers average LT^Q by about 20% and brings the
  spikes in line with the paper (LT^Q on 1998-09-10: 44 with vendor vols, 30
  with ours; the paper's fall 1998 peak is about 27).
- **QV^Q:** CBOE VIX formula on the same nearest-maturity OTM options. At K_0
  the put/call average is formed via put-call parity (our choice, since only
  OTM quotes are kept).
- **Business time:** `T - t` = NYSE trading days strictly between the quote
  date and the Friday-open settlement, divided by 252. This gives a median
  of 14 days, matching footnote 28.
- **Zero curve:** OptionMetrics does not publish it on bond-market holidays
  (Columbus Day, Veterans Day); the previous day's curve is used (our choice).

Replication tests (`src/test_figure1_replication.py`, tolerances fixed before
the first run):

| Check | Paper | Ours | Tolerance |
|---|---|---|---|
| Trading days, 1996-2008 | 3,237 | 3,272 | ±2% |
| Median trading days to expiry | 14 | 14 | ±1 |
| Mean QV^Q, Jan 1996 - Jun 2007 (Table 2) | 0.0472 | 0.0464 | ±2 s.e. (0.0092) |
| LT^Q > RT^Q | "substantially exceeds" | 99.9% of days | ≥ 90% of days |
| Fall 2008 peak of sqrt(QV^Q) | ~100 (figure) | 107 | 80-120 |

Data validation (`src/test_validation_options.py`): our sqrt(QV^Q) has a
correlation of 0.986 with the CBOE VIX and a median ratio of 0.995;
put-call parity reproduces the OptionMetrics forward; every trading day has
at least 5 OTM puts and 3 OTM calls.

Known differences from the paper:

- **Day count:** we keep 3,272 days vs. the paper's 3,237. Every trading day
  has usable options, and neither the paper's filters nor alternative
  readings of the 8-day rule drop days, so the gap is most likely a
  difference in OptionMetrics data vintage (the database has been revised
  since 2010). It is within the pre-set ±2% tolerance; we do not add
  filters to hit the paper's number.
- **March 2008 spike:** LT^Q on 2008-03-14 (Bear Stearns) is 15 vs. about 10 in
  the paper. That day has exactly 8 calendar days to the Saturday expiration
  but 7 to the Friday settlement; counting the 8 days to settlement would roll
  it to April options and remove the spike. The paper does not say which it
  uses; we keep the literal reading (calendar days to expiration).

## Table 5: Monte Carlo check of the Q tail estimator

`doit table5` (`src/table5_monte_carlo.py`) reproduces the paper's Table 5 (Section VI.C).
It uses no market data. The paper simulates option prices from four models whose
true risk-neutral jump tails are known (A: Merton; B: square-root variance with normal
jumps; C and D: the same with tempered-stable jumps, alpha = 0 and 0.5), computes LT^Q(0.9)
and RT^Q(1.1) from those prices exactly as for real options, and compares the estimates with
the truth. The estimate is higher than the truth because a 15-day option's price includes some
diffusive volatility, not only jumps; the table measures how much.

**Method.** 5,000 simulated days per model (seed 32800 for every model), maturity 15 trading
days, all parameters the paper's. Option prices come from Fourier inversion (Lewis 2001) of the
models' closed-form characteristic functions; the paper does not say how it priced them. The true
values depend only on the jump measure (Models B-D: the expected variance times a fixed integral
over jump sizes). The conventions the paper leaves open (trading-time maturity and divisor,
independent price and variance shocks, the strike grid) are listed in the module docstring.

**Result.** Model A reproduces the paper exactly. For Models B-D every true value is within
0.0001 of the paper's, and the largest gap in any median or MAD is 0.0030. The median estimate
is 2-11% above the truth for LT^Q (paper: 0-7%) and 19-46% for RT^Q (paper: 14-38%), so the
call side overstates jump risk the most. Output: `_output/table5.{csv,tex}` and
`_output/table5_comparison.tex` (the paper's values beside ours, for the report).

**Tests and tolerances** (`src/test_table5_monte_carlo.py`). Model A must match the paper to
four decimals. The prices are checked against the Merton closed form, an ODE solution and a
brute-force simulation, and the true values against the paper's. For Models B-D the medians
and MADs must be within 0.0048 (LT median), 0.0027 (RT median), 0.0018 (LT MAD) and 0.0012
(RT MAD) of the paper's. The variance path is very persistent (about 100 independent 
observations in 5,000 days), so medians move with the seed, and each tolerance is three 
standard deviations across 20 other seeds (1-20). The Model A 
match and the ordering checks (estimates above the truth, left tail 2 to 3.5 times the right) 
do not depend on that.

## Table 7: Q tail parameters

Pipeline (`doit table7 validate_q_tails`), starting from the cleaned options
of Figure 1:

| Step | File | Output |
|---|---|---|
| Daily RT^Q(k) and LT^Q(k) at the six moneyness levels | `src/q_tail_measures.py` | `_data/q_tail_measures.parquet` |
| Tail integrals of the generalized Pareto tail model (Appendix A) | `src/tail_integrals.py` | (functions) |
| Exactly identified GMM, standard errors, exhibits | `src/estimate_q_tails.py` | `_output/table7_q_tail_parameters.{csv,tex}`, `_output/table7_tail_means.{csv,tex}`, `_output/table7_tail_fit.{png,pdf}` |
| Validate the six measures | `src/validate_q_tails.py` | `_data/q_tail_interpolation_check.parquet`, `_output/q_tail_checks.{csv,tex}`, `_output/q_tail_checks_by_year.{png,pdf}` |

Method (Appendix A.2 of the working paper):

- **Moments:** the sample means of LT^Q at K/F = 0.925, 0.9125 and 0.9 and of
  RT^Q at K/F = 1.075, 1.0875 and 1.1, over January 1996 - June 2007
  (`ESTIMATION_END_DATE`; 2,892 days). The six measures are built exactly as
  Figure 1's, with the same functions; at K/F = 0.9 and 1.1 they equal
  Figure 1's series.
- **Model:** beyond moves of 7.5% (`tr+ = 0.075`, `tr- = 1/(1 - 0.075)`), each
  jump tail is generalized Pareto with shape xi and scale sigma. The third
  parameter, alpha * nu_bar(tr), is the average yearly rate of jumps larger
  than 7.5% under Q (it is also the +-7.5% row of Table 1).
  `src/tail_integrals.py` has the paper's closed forms for E[RT^Q(k)] and
  E[LT^Q(k)] (page 39); the left tail uses the hypergeometric function 2F1.
- **Estimation:** three moments and three parameters per tail, so the GMM is
  exactly identified: the estimates make the model's means equal the sample
  means. The two ratios of the means pin down xi and sigma, and the rate
  follows from the first mean.
- **Standard errors (our choice):** delta method with a Parzen-kernel
  long-run covariance with 70 lags, because the daily measures are highly
  persistent. The paper does not say how it computed Table 7's standard
  errors; 70-lag Parzen is what it reports for its rank test on these daily
  option measures (Table 4; Table 3 uses it for the realized P-side measures).

Replication tests (`src/test_table7_replication.py`, tolerances fixed before
the GMM was first run on the data). Standard errors in parentheses:

| Parameter | Paper | Ours | Tolerance |
|---|---|---|---|
| xi- | 0.2581 (0.0282) | 0.2787 (0.0246) | ±0.0845 (3 s.e.) |
| sigma- | 0.0497 (0.0021) | 0.0485 (0.0024) | ±0.0124 (25%) |
| alpha- nu_bar-(1/(1-0.075)) | 0.9888 (0.0525) | 1.0446 (0.0885) | ±0.2472 (25%) |
| xi+ | 0.0793 (0.0147) | 0.0914 (0.0193) | ±0.0441 (3 s.e.) |
| sigma+ | 0.0238 (0.0010) | 0.0237 (0.0013) | ±0.0060 (25%) |
| alpha+ nu_bar+(0.075) | 0.5551 (0.0443) | 0.5881 (0.0794) | ±0.1388 (25%) |

Each estimate must be within 3 of the paper's standard errors or 25% of its
value, whichever is wider; our standard errors must be within a factor of 3
of the paper's; and, as the paper says, the left tail must be higher and
heavier than the right (alpha- nu_bar- > alpha+ nu_bar+ and xi- > xi+). All
pass, and every estimate is within 1.1 of the paper's standard errors. The
unit tests (`src/test_tail_integrals.py`, `src/test_q_tails.py`) check the
closed forms against numerical integration, check that Table 7's estimates
reproduce the Q column of Table 1, and check the six measures and the GMM on
synthetic data with known answers.

Data validation (`src/test_validation_q_tails.py`, tolerances in
`src/validation_tolerances.py`, fixed before the first run; exhibits
`_output/q_tail_checks.*` and `_output/q_tail_checks_by_year.*`).
The checks cover all 3,272 trading days the pipeline builds (January 1996 -
December 2008), not only Table 7's estimation window:

- All six measures exist on every trading day.
- The paper's interpolation step is accurate. Leaving out each quoted option
  near the targets and pricing it from its two neighbours misses its mid
  quote by a median of 0.25 (puts) and 0.31 (calls) half bid-ask spreads, so
  the interpolation error is well inside the quotes' own spread (tolerance:
  median at most 1).
- At K/F = 0.9 and 1.1 the measures equal Figure 1's series exactly.
- **Not met: no-arbitrage in strike.** We required each tail's three values to
  be monotone in the strike on at least 99% of days and convex on at least
  95%. They are monotone on 95.5% (puts) and 96.1% (calls) of days and convex
  on 84.4% and 90.3%.
  - Monotonicity: on 97% (puts) and 92% (calls) of the non-monotone days the
    quoted mid prices are themselves out of order, and on 99% and 98% there
    is still no arbitrage at the bid and ask. Deep out-of-the-money options
    are quoted a few ticks wide, and a wider spread on a deeper strike can
    lift its mid above a shallower strike's.
  - Convexity: on about half of the non-convex days (53% puts, 55% calls) the
    mids are out of order; the rest comes from noisy mids and the kinks of
    the piecewise-linear vol interpolation. We did not test butterfly
    arbitrage at the bid and ask.
  - For puts, violations cluster in the calm years 2004-2006, with convexity
    violations also high in 1996-1998; for calls, in 2004-2007.

  The paper's measures come from the same mid quotes. We kept the tolerances
  and mark these four tests as expected failures (`xfail`, strict, failing
  only on the tolerance assertion), so they fail loudly if the data ever
  starts passing or if anything else goes wrong.
- **Right-tail coverage:** quotes reach beyond K/F = 1.075, 1.0875 and 1.1 on
  72%, 59% and 47% of all days, and on 70%, 56% and 44% of the days in Table
  7's window (left tail: 99-100%). On the other days the deepest call's
  implied vol stands in (footnote 29), as in the paper; this is most common
  in 1996 and 2005-2007. It also means the right-tail shape (xi+, sigma+)
  rests partly on that proxy.

Known differences from the paper: rows 23 (standard errors) and 24 (level) of
"Deviations from the paper".

## Table 1: Mean jump intensities

Pipeline (`doit table1 validate_tail_extrapolation`), starting from Table 7's
six daily measures and the P tail fit:

| Step | File | Output |
|---|---|---|
| P tail fit (Table 6 model; see "P tail estimates") | `src/p_tail_fit.py` | `_data/p_tail_fit.parquet` |
| Intensities from the fitted tails, delta-method standard errors, exhibits | `src/jump_intensities.py` | `_output/table1_jump_intensities.{csv,tex,png,pdf}` |
| Check the fitted Q tails against deeper out-of-the-money options | `src/validate_tail_extrapolation.py` | `_data/q_tail_deep_measures.parquet`, `_output/tail_extrapolation_check.{csv,tex,png,pdf}` |

Method (Table 1 of the working paper, page 18):

- **Intensity:** the average yearly rate of jumps beyond a fitted tail's
  truncation level, times the share of those jumps that are also larger than
  the given move under the generalized Pareto tail:
  rate * (1 + xi (psi(move) - tr) / sigma)^(-1/xi). Moves are percentage
  changes in the price level, so a 10% fall is psi = 1/(1 - 0.10) on the left
  tail's scale (`tail_integrals.jump_rate`).
- **Under Q (step 3):** the fit is Table 7's. `jump_intensities.py` refits it
  with `estimate_q_tails.py`, because the standard errors need the covariance
  of (xi, sigma, rate), which Table 7 does not report. The truncation levels
  are the 7.5% moves themselves, so the ±7.5% rows equal Table 7's rate
  parameters and their standard errors.
- **Under P (step 5):** the fit is the paper's Table 6 model, estimated by
  `estimate_p_tails.py` and handed over by `p_tail_fit.py` in
  `_data/p_tail_fit.parquet` (format: `jump_intensities.tail_fits_to_frame`):
  per tail, xi, sigma, tr (e^0.006 - 1 for rises, e^0.006 for falls), the
  yearly rate of moves beyond tr over full days (deviation 17), and the
  covariance of the three. Its sample is September 2003 - December 2008
  (deviation 1), so the P column covers a different window from the paper's
  (January 1990 - June 2007) and from our Q column (January 1996 - June 2007).
- **Standard errors:** delta method on each fit's covariance: for Q, a Parzen
  kernel with 70 lags, as for Table 7; for P, the P tail GMM's (deviation 18).

Replication tests (`src/test_table1_replication.py`) apply Table 7's
pre-registered rule to both columns (3 of the paper's standard errors
or 25%, whichever is wider). Standard errors in parentheses:

| Jump size | Paper, Q | Ours, Q | Tolerance | Paper, P | Ours, P |
|---|---|---|---|---|---|
| > 7.5% | 0.5551 (0.0443) | 0.5881 (0.0794) | ±0.1388 (25%) | 0.0098 (0.0142) | 0.0038 (0.0069) |
| > 10% | 0.2026 (0.0206) | 0.2144 (0.0362) | ±0.0618 (3 s.e.) | 0.0050 (0.0083) | 0.0010 (0.0021) |
| > 20% | 0.0069 (0.0014) | 0.0079 (0.0020) | ±0.0042 (3 s.e.) | 0.0010 (0.0022) | 3.2e-5 (1.0e-4) |
| < -7.5% | 0.9888 (0.0525) | 1.0446 (0.0885) | ±0.2472 (25%) | 0.0036 (0.0048) | 7.0e-5 (2.8e-4) |
| < -10% | 0.5640 (0.0346) | 0.5901 (0.0589) | ±0.1410 (25%) | 0.0017 (0.0026) | 6.5e-6 (3.5e-5) |
| < -20% | 0.0862 (0.0084) | 0.0916 (0.0121) | ±0.0252 (3 s.e.) | 0.0002 (0.0005) | 1.1e-8 (9.6e-8) |

All Q tests pass:
- Our intensities are 4.6-14% above the paper's, within 1.1 of its standard
  errors.
- Our standard errors are 1.4-1.8 times the paper's (tolerance: a factor of 3).
- Falls are more likely than rises at every size, the "investor fears" of
  page 18.

Under P, 9 of the 14 tests pass and the other 5 are expected failures:
- **Pass, but only because the band is wide:** every P intensity is within
  the tolerance, because the paper's own P standard errors are larger than its
  estimates. Ours are 39%, 19% and 3% of the paper's for rises beyond 7.5%,
  10% and 20%, and 2%, 0.4% and about 0.005% for falls.
- **Pass:** Q is above P at every size, by far more than 10 times for falls
  (the paper's "orders of magnitude"), and the left and right P tails are
  within 2 standard errors of each other, as page 18 says.
- **Not met: standard errors within a factor of 3 of the paper's.** Only
  rises beyond 7.5% pass (0.49); the other five ratios run from 0.25 down to
  0.0002. Standard errors scale with the intensities, and ours are far lower.
  The check was meant to catch a units slip; here it fails because the P
  tails are thin. The tolerance stays, and the five tests are strict expected
  failures.
- **Why the P tails are thin:** the P tail fit sees mostly the 2008 crisis,
  when most 5-minute moves beyond 0.6% are ordinary volatility rather than
  jumps, so xi comes out 0.12 (falls) and 0.20 (rises) against the paper's
  0.39 and 0.44 (see "P tail estimates" and Figure 2's known differences).
  Extrapolated from 0.6% out to 7.5%-20%, a thin tail falls off very fast,
  most of all for falls.

The unit tests (`src/test_jump_intensities.py`,
`src/test_tail_extrapolation.py`) check:
- the delta-method gradient against finite differences;
- that the refit reproduces Table 7;
- the P-fit file format;
- the validation code, on synthetic data.

Data validation (`src/test_validation_tail_extrapolation.py`; levels and
tolerances in `src/validation_tolerances.py`, fixed before the first run;
exhibits `_output/tail_extrapolation_check.*`).
- **What is checked:** the ±20% rows extrapolate the fitted tails well beyond
  the options the fit uses (K/F = 0.9-0.925 and 1.075-1.1), so deeper
  options, which the fit never sees, test the extrapolation.
- **Why a ratio:** under the paper's model the tail's shape does not change
  over time. So on any set of days, the mean measure at a deeper level divided
  by the mean measure at K/F = 0.9 (puts) or 1.1 (calls) must equal the fitted
  tail's ratio.
- **Which days:** those in Table 7's window whose quotes reach the level.
- **Tolerance:** within 3 standard errors or 25%, whichever is wider.
- **Diagnostic:** we also compare, day by day, the first quoted option at or
  beyond each level with the fitted tail's value at that option's strike. Is
  the fitted value inside the bid-ask quotes, below the bid (the quotes say
  the tail is fatter than the fit) or above the ask (thinner)?

| Option | Days with quotes | Observed | Our fit | Gap | Fit vs. first quote: inside / below bid / above ask | Tolerance |
|---|---|---|---|---|---|---|
| Put, K/F = 0.85 | 2,524 (87%) | 0.426 (0.010) | 0.421 (0.012) | +1% | 63% / 13% / 24% | met |
| Put, K/F = 0.80 | 1,859 (64%) | 0.203 (0.009) | 0.194 (0.012) | +5% | 62% / 15% / 23% | met |
| Call, K/F = 1.15 | 390 (13%) | 0.277 (0.010) | 0.199 (0.014) | +39% | 59% / 39% / 1% | **not met** |
| Call, K/F = 1.20 | 103 (4%) | 0.108 (0.006) | 0.050 (0.007) | +117% | 45% / 55% / 0% | not judged (< 250 days) |

- **Puts:** the fitted left tail predicts the deeper puts within 1% and 5%.
  The quotes don't lean against it either: the fitted value is inside them on
  about 62% of days, and the misses go both ways. So Table 1's crash rows
  rest on an extrapolation the option prices support.
- **Not met, calls at K/F = 1.15:**
  - These calls are quoted on only 13% of days, mostly 1998-2003.
  - On those days they are richer than the fitted right tail: the observed
    ratio is 39% above the fit.
  - Day by day, the first call beyond 1.15 has its bid above the fitted value
    on 39% of the days, and its ask below it on only 1%.
  - On those days the median bid is 0.19 index points against a fitted 0.14
    (the minimum tick is 0.05). So these are not just calls quoted at the
    smallest possible bid.
  - So on the days we can check, the quotes point to a fatter right tail
    beyond 15% than the fit to the 7.5-10% calls. Either the tail's shape
    varies over time (these are mostly volatile years), or the generalized
    Pareto fit understates the far right tail.
  - As for Table 7, we kept the tolerance and mark this test as an expected
    failure (`xfail`, strict, failing only on the tolerance assertion).
- **Reading the > 20% row:** the intensity of rises above 20%, ours and the
  paper's (which extrapolates the same way), may be too low, at least on the
  days deep calls are quoted. Calls at K/F = 1.20 (103 days, too few to
  judge) point the same way.

Known differences from the paper: rows 25 (Q column), 26 (P column) and 27
(the paper's Table 6 against its Table 1) of "Deviations from the paper".

## SPY 5-minute bars from TAQ (P side)

Pipeline (`doit pull:taq_spy clean_taq`):

| Step | File | Output |
|---|---|---|
| Pull SPY 5-minute bars from WRDS TAQ (one query per month, aggregated on the server) | `src/pull_taq.py` | `_data/taq/bars/year=YYYY/month=MM/bars.parquet` |
| Complete the 5-minute grid (fill empty bars, early-close days) | `src/clean_taq.py` | `_data/taq/spy_bars_5min.parquet` |

The paper uses 5-minute S&P 500 futures prices from Tick Data (Section 4.1).
TAQ has no index futures, so SPY trades stand in for them. The WRDS
millisecond TAQ tables (`taqm_YYYY.ctm_YYYYMMDD`) start on 2003-09-10
(`SPY_START_DATE` in `src/settings.py`), so the bars cover 2003-09-10 to
`END_DATE`.

Implementation choices:

- **Session:** trades after 09:30:00 and at or before 16:15:00 ET. Bar t
  covers (t - 5 min, t] and is stamped with its end time, so a full day has
  81 bars (09:35-16:15 ET, the paper's "81 prices per day" from 8:35 to 15:15
  CST) and an early-close day 45 (to 13:15 ET). SPY trades for 15 minutes
  after the NYSE close, so the last bars include the closing auction print.
- **Trade filters (in the SQL):** `tr_corr = '00'` (never corrected or
  cancelled), and every sale condition on a trade must be blank, `@`, `E`,
  `F` or `6` (closing auction). Extended-hours, out-of-sequence, odd-lot and
  average-price trades are dropped.
- **Empty bars:** filled with the previous bar's close; `n_trades = 0` marks
  them.
- **Resuming:** a month whose file exists is skipped, so an interrupted pull
  can simply be rerun. Delete a month's file to re-pull it (e.g. after
  changing the query).
- **Update:** `doit pull:taq_spy_update` pulls the months after `END_DATE`
  through `UPDATE_END_DATE`.

Tests (`pytest src/test_taq.py`, or `doit test_taq`): unit tests always run;
data tests run once the bars are pulled. They check that every month and
every NYSE trading day is present, that bars lie on the 5-minute grid inside
the session with the bar count the NYSE calendar implies (81 on full days, 45
on early closes), that no 5-minute return exceeds 5%, and that SPY x 10 stays
within 0.5% (median) and 2% (maximum) of the SPX close, compared at the NYSE
close (needs `doit pull:optionmetrics_spx`).

Known item: the NYSE calendar has a 15:56 close on 2005-06-01, so that day's
grid ends at 16:10 (80 bars) and its last traded bar (16:15) is dropped.


## Figure 2: Equity and variance risk premia due to large jumps

Figure 2 plots ERP(k) and VRP(k): the parts of the equity and variance risk
premia that compensate for jumps larger than 10% (log moves above ln 1.1 or
below ln 0.9). Each is a P (statistical) expectation minus a Q (risk-neutral)
one, averaged over 22 trading days (equations 1.12-1.13, footnote 32).

Pipeline (`doit figure2`). The P side starts from the P
panel (`src/realized_measures.py`: realized CV, RJV, LJV, overnight returns and
every 5-minute increment, in `_data/p_panel/`), which also produces Figure 6:

| Step | File | Output |
|---|---|---|
| P tail parameters by GMM (the paper's Table 6 model, Appendix A.1) | `src/estimate_p_tails.py` | `_data/p_tail_parameters.csv` |
| VAR(22) forecast of volatility to each option's expiry (Appendix C) | `src/var_forecasts.py` | `_data/expected_cv.parquet` |
| P tail fit for Table 1: xi, sigma, the full-day rate beyond 0.6% and their covariance, per tail (read by `jump_intensities.py`) | `src/p_tail_fit.py` | `_data/p_tail_fit.parquet` |
| ERP(k), VRP(k): P part minus Q part | `src/jump_risk_premia.py` | `_data/jump_risk_premia.parquet` |
| Figure 2, and the same axes over 1996-2008 | `src/plot_figure2.py` | `_output/figure2_jump_risk_premia.{png,pdf}`, `_output/figure2_paper_window.{png,pdf}` |

### Sample (deviation from the paper, per the course instructions)

The paper estimates every P and Q parameter on data through June 2007 and
shows July 2007 - December 2008 as out of sample. TAQ starts in September 2003,
and SPY has only 2 five-minute moves larger than 0.6% before July 2007
against 560 from July 2007 to December 2008. So the P tail cannot be fit on
data through June 2007. Following the course staff's instructions, the P tails
and the VAR are estimated on **September 2003 - December 2008**
(`P_ESTIMATION_START_DATE`, `P_ESTIMATION_END_DATE` in `settings.py`), the
overlap with the paper's sample. Figure 2 therefore has **no separate
out-of-sample period**. The shaded area in our figure only marks where the
paper's out-of-sample period was. The Q side uses Table 7 as replicated
(January 1996 - June 2007).

### Method

- **Q part** (Section 2, Appendix A.2). Under (2.6) the time variation of the
  Q jump measure is the same for all jump sizes within a tail. So each day's
  Q expectation is that day's LT^Q(0.9) or RT^Q(1.1) from Figure 1, times a
  ratio of integrals over the GPD tail fitted in Table 7.
- **P part** (equations 3.6-3.8). The jump intensity is a + b E[CV] / (1 - π)
  per tail and full day (row 17 of the deviations), with a, b, π and the GPD
  shape estimated as in the paper's Table 6 and E[CV] the VAR forecast of the
  average daily continuous variation until the option expires. All tail
  integrals use `src/tail_integrals.py` (Table 7's code).
- **Inputs from the P panel:** the 5-minute increments beyond ±0.6% (the
  tail fit's exceedances), and daily CV, RV, RJV, LJV and the squared overnight
  return (the jump-count and π moments, and the VAR).
- **Units** as in the paper: annualized over 252 trading days; the P tail
  estimates and the VAR use daily percent squared.
- **Tables 6 and 8 are inputs here, not exhibits.** We estimate the P tails and
  the VAR only because Figure 2 needs them (the course staff asked for the P
  tails to be estimated on our window). Their estimators are tested on
  simulated data with known answers (`src/test_figure2_units.py`), not against
  the paper's Tables 6 and 8.

Our choices beyond the paper are rows 17-20 of "Deviations from the paper".

### Results

| Check (tolerances fixed before the first run) | Paper | Ours | Tolerance |
|---|---|---|---|
| Median ERP(k), Jan 1996 - Jun 2007 (options only) | 5.2% | 4.4% | ±25% |
| Median ERP(k), Jan 1996 - Dec 2008 (options only) | 5.6% | 4.6% | ±25% |
| Table 2: Q x² moment, right tail | 0.0032 | 0.0033 | ±25% |
| Table 2: Q x² moment, left tail | 0.0180 | 0.0210 | ±25% |
| VRP(k) trough, fall 2008 (22-day average) | about -0.41 | -0.47 | -0.60 to -0.25 |
| ERP(k), 2004-2006 (22-day median) | about 1-5% | 2.1% | 1-6% |
| P part / Q part (ERP and VRP) | 1-6% (Table 2) | 0.08% (ERP), 0.05% (VRP) | ≤ 10% |
| ERP(k) peak, fall 2008 vs. fall 1998 | about equal | 11% vs. 36% | ratio 0.67-1.5 (**not met**) |

Ten tests in `src/test_figure2_replication.py` pass, and the one marked
**not met** is an expected failure (see below). They include a check that the
VAR gives a volatility forecast on every option day. The P panel's own
validation (every NYSE day present, the 0.6% move counts against the course
staff's) is in the "SPY 5-minute bars" and P-panel tests.

**Over the paper's own window** (`figure2_paper_window.png`), the options-only
premia track the paper's Figure 2:
- **ERP(k) peaks:** 28% in October 1997 (paper about 32%), 36% in fall 1998
  (about 43%), 20% in fall 2001 (about 25%), and 19% in 2002 (about 25%).
- **Calm period:** flat at 1-5% in 2004-2006.
- **VRP(k):** -0.12 in 1998 and 2002 (paper about -0.10).

The options-only version is a close stand-in because the P part is tiny: 0.08%
of the Q part on our window.

### Known differences from the paper

- **P tail estimates, and the 0.6% threshold.** The paper chose 0.6%
  because it "exceeds the maximum threshold value for α_{t,i}". In other
  words, every 5-minute move larger than 0.6% was a jump, not ordinary
  diffusive noise. That holds in our data through June 2007, when the largest
  threshold is 0.55%. It fails in the crisis: the threshold exceeds 0.6% on 18%
  of July 2007 - December 2008's increments (peak 2.85%), and only 21% of our
  0.6% moves are classified as jumps (`_output/large_moves_06pct_monthly.png`).
  - So the tail fit mostly sees large ordinary moves. That gives thin tails
    (ξ = 0.12 and 0.20, against the paper's 0.39 and 0.44) and an exceedance count that rises with volatility
    faster than the linear model allows. The intercept a comes out negative
    (-0.22 and -0.24) and the slope b is about 10 times the paper's.
  - Because a < 0 would imply a negative jump rate on calm days, the P
    intensity is floored at zero when computing ERP(k) and VRP(k). It makes no
    visible difference, since the P part is 0.08% of the Q part.
  - How the estimates move with the estimation window and the 0.6% cutoff
    (the figures the course staff asked for): `p_tail_sensitivity`,
    `p_tail_sensitivity_full` and `p_tail_by_window` (`doit p_tail_sensitivity`).
- **Fall 2008 ERP(k).** The paper shows ERP(k) peaking at about 43% in
  October-November 2008, "about the same" as fall 1998. Ours peaks at 11% and
  falls to -22%. The P part is not the cause (it is 0.08% of the Q part): ERP(k)
  is a crash part (from puts, positive) minus a melt-up part (from calls,
  negative), and with the paper's own Table 7 it is negative whenever
  RT^Q/LT^Q exceeds 0.63. In fall 2008 that ratio is 0.6-0.7 in both the
  paper's Figure 1 and ours, so the two tails cancel. VRP(k), whose tails add
  (x² is positive for both), does match (trough -0.47 vs. about -0.41). The
  replication test is marked `xfail`; a full diagnostic of this follows in a
  separate PR.



## How much of the premia is due to tail risk (Sections 5.1-5.2, Table 2)

`doit tail_risk_shares` (`src/tail_risk_shares.py`) repeats the paper's two headline
numbers, with jumps beyond ±10% as the tail (as in Figure 2):

- **Equity premium:** the paper compares its median ERP(k), 5.2% a year (Jan 1996 -
  Jun 2007), with a typical equity premium of 8% (Cochrane 2005): "roughly
  two-thirds". Ours is Figure 2's median, 4.4%, so 55%.
- **Variance premium:** the paper's Table 2 splits the average variance risk
  premium, E(QV^Q) - E(QV^P), into the parts due to rises and falls beyond 10%:
  14.8% and 88.4%. The P side needs 5-minute data, so ours covers October 2003 -
  June 2007 only (deviation 31): 5% and 76%, 82% together (fear, falls minus
  rises: 71%, paper 74%).

| Variance split | Paper (Q from 1996, P from 1990, to Jun 2007) | Ours (Oct 2003 - Jun 2007) |
|---|---|---|
| E(QV^Q), option-implied variance | 0.0472 | 0.0199 |
| E(QV^P), expected realized variance | 0.0269 | 0.0111 |
| Variance risk premium | 0.0203 | 0.0088 |
| Due to rises beyond +10% | 0.0030 (14.8%) | 0.0005 (5.3%) |
| Due to falls beyond -10% | 0.0179 (88.4%) | 0.0067 (76.3%) |

Inputs: E(QV^Q) is Figure 1's QV; the tail parts are Figure 2's VRP(k) by tail
(Q part minus P part). E(QV^P) is the one new piece: the paper's VAR(22)
(Appendix C, `var_forecasts.py`) iterated to each option's settlement, summing all
four variables (CV, RJV, LJV, squared overnight return) where Figure 2 needs only
CV. As in the paper, the VAR is fitted on the same window as the averages.
Check that needs no model: realized total variance until settlement gives the same
E(QV^P) (0.0111). Outputs: `_output/tail_risk_shares.{csv,tex}` and
`tail_risk_share_macros.tex` (report macros). Unit tests:
`src/test_tail_risk_shares.py` (including that the paper's own Table 2 gives its
14.8% and 88.4%).

## Update: did the paper's results hold up?

`doit update` recomputes every assigned exhibit on the data after the paper:
SPX options (OptionMetrics) and SPY trades (TAQ) from January 2, 2009 through
August 29, 2025 (`UPDATE_END_DATE` in `src/settings.py`, the last OptionMetrics
date on WRDS). Each step writes its own `*_update` files, so the replication's
outputs stay byte for byte as they were; change `UPDATE_END_DATE` and `doit
update` reruns exactly the steps it feeds. `src/update_exhibits.py` sets the
paper, the replication and the update side by side and writes every number
below to `_output/update_summary.csv` (LaTeX macros: `_output/update_macros.tex`).
The checks and their tolerances were committed before any update exhibit was
computed (`src/test_validation_update.py`, `src/test_update_held_up.py`).

**Verdict.** Mostly yes. Through August 2025 the risk-neutral left tail stays
fatter than the right, risk-neutral crash intensities still exceed the
physical ones by three orders of magnitude, and the jump risk premium stays
positive and spikes in every stress episode after the paper. It is larger on
average: a mean of 6.8% over the update, against 3.5% in our replication
sample (Oct 2003 - Dec 2008). What did not hold is
the tail *shape*: re-estimated through 2025, both risk-neutral tails are fatter
than in the paper. The tail-shape parameter xi is 0.375 on the left in our
update against the paper's 0.258 (our replication: 0.279), and 0.170 on the
right against the paper's 0.079 (replication: 0.091).

| Exhibit | Update | Held up? | Output |
|---|---|---|---|
| Data | 4,191 option days; median 15 business days to the selected expiry | Implied volatility against the VIX: correlation 0.986, median ratio 0.995 (tolerances 0.95 and 0.90-1.10) | `_data/risk_neutral_measures_update.parquet` |
| Figure 1 | RT^Q, LT^Q and sqrt(QV^Q), Jan 1996 - Aug 2025, the update shaded | Yes. LT^Q exceeds RT^Q on every update day; its highest day in each event window, over the update's 90th percentile: 3.7x (Feb 2018), 18.0x (Mar 2020), 2.2x (Aug 2024) | `_output/figure1_update.{png,pdf,html}` |
| Table 7 | Q tails re-estimated on Jan 1996 - Aug 2025 | Partly. As in the paper, the left tail is heavier than the right: in the update, xi is 0.375 on the left and 0.170 on the right, and the intensity beyond 7.5% is 1.046 on the left and 0.545 on the right. But both xi are above the paper's (0.258 left, 0.079 right) by more than the tolerance: the shape is not stable (expected failure in `test_update_held_up.py`) | `_output/table7_update.{csv,tex}` |
| Table 1 | Q from Table 7's update; P tails on Sep 2003 - Aug 2025 (xi 0.21 left, 0.25 right) | Yes. Q intensities of falls are at least 1,187 times the P ones at every size (test: 10x). Falls beyond 20%: 0.107 a year under Q (replication 0.092, paper 0.086) | `_output/table1_update.{csv,tex}`, `table1_jump_intensities_update.html` |
| Figure 2 | ERP(k), VRP(k): parameters fixed at the replication's (out of sample after 2008, the paper's convention), and re-estimated through Aug 2025 | Yes. Fixed parameters: mean ERP(k) 6.8% (Oct 2003 - Dec 2008: 3.5%), median 4.1%, positive on 99.7% of days; mean VRP(k) -0.025, negative every day; peaks 4.7x, 6.6x and 2.9x the 90th percentile in the three events; the P part is 0.12% (ERP) and 0.07% (VRP) of the Q part. Re-estimated: mean ERP(k) 6.6% | `_output/figure2_update.{png,pdf,html}` |
| Figure 6 | TOD re-estimated on Jan 2009 - Aug 2025 | Yes. U-shape within the replication's tolerances (first bar 1.87, midday low 0.70, correlation with the paper's curve 0.80); the 16:10-16:15 bars are near zero (deviation 29) | `_output/figure6_update.{png,pdf,html}` |
| Table 5 | Not recomputed on new data: it simulates the paper's own models, with no market data | Unaffected. New data cannot change it, and rerun with the update's code its output is identical, so the tail estimators applied to 2009-2025 are the ones the Monte Carlo checked | `_output/table5.{csv,tex}` |

The P panel's own update checks are in the next section ("Update data").

## Extension: a live Investor Fears Index monitor

**What it is.** The paper's Investor Fears Index (eq. 32 of the paper's Section VI.D), computed
every trading day from CME E-mini S&P 500 options and futures (Databento), with the
replication's code and fixed parameters:

    FI = VRP^- - VRP^+ = (P left - Q left) - (P right - Q right)

where each term is the physical (P) or risk-neutral (Q) expectation of variation from
jumps beyond a 10% move. The index is negative when crash insurance costs more than
rally insurance, so a lower value means more fear. It is the replication's Figure 2 machinery run forward in
time on a data source that is current, so the paper's central quantity can be
watched today instead of only through 2008 (the replication's WRDS data end in August
2025 and arrive with a lag).

**Why someone would use it.** The index indicates how much more investors are paying to
insure against a crash than against a rally. A reader who wants that number for
yesterday's close, not for 2008, gets it without a WRDS login: a GitHub Actions job
adds each new session to a public CSV (`monitor_history.csv` on the `monitor_history`
branch), and the project site plots it (`docs_src/site/monitor.md`, which reads that
file in the browser, so the nightly job needs no site rebuild).

**How to run it.** It needs the Databento key (`DATABENTO_API_KEY` in `.env`, see
`.env.example`; the course subscription makes every query $0.00, and each pull is
priced first and aborts unless it is $0.00).

| Step | Command | What it does |
|---|---|---|
| Parameters | `doit monitor_parameters` | Writes `data_manual/monitor_parameters.json`: the replication's 2003-2008 P estimates and Table 7's Q tail shape, fixed (run by name; the file is committed) |
| History | `doit fill_history` | Backfills `LIVE_START_DATE` (2025-08-01) through the fixed `LIVE_BACKFILL_END_DATE` (2026-12-04) in `src/settings.py`, so everyone building a commit gets the same history; about 10 seconds a session (roughly an hour for the full backfill; sessions are pulled several at a time), cached per session so an interrupted run resumes |
| Validation | `doit validate_monitor` | `_output/monitor_checks.{csv,tex,png,pdf}`: the data checks below |
| Report | `doit monitor_report` | `_output/monitor_comparison.{csv,tex}`, `monitor_fi.{png,pdf}`, `monitor_macros.tex`: the index beside the replication's, and the numbers the report quotes |
| Nightly | `doit update_monitor` | Adds the sessions since the last one to the saved state (three CSVs); run by name, and by `.github/workflows/update_monitor.yml` on a schedule |

The cache keys sessions by date only, so after changing a query setting such as
`QUOTE_LOOKBACK_MINUTES` in `src/pull_databento.py`, delete
`_data/databento/options_sessions/` (and `futures_sessions/` for a futures setting) or pull with
`--refresh`.

**What it does, step by step** (`src/monitor_measures.py` is the entry point):

1. `src/pull_databento.py`: closing quotes of E-mini options (`ES.OPT` and `EW.OPT`) from
   the last 30 minutes before the NYSE close, one file per session.
2. `src/clean_databento.py`: the replication's option filters on those quotes (valid
   quote, at least 8 days to expiry, nearest expiry, a forward and rate, out-of-the-money
   only, no arbitrage), with the counts at each step in `_output/databento_filter_counts.*`.
   The forward is the traded price of the underlying future; the rate is from FRED.
3. `src/pull_databento_futures.py`, `src/clean_databento_futures.py`: 1-minute prices of the
   next three quarterly contracts, the 81-point 5-minute grid, the overnight return. The
   front contract is the one with the most volume that day, which changes four calendar
   days before expiry in the sample.
4. The Q parts: the replication's `risk_neutral_measures.daily_measures` on the cleaned
   quotes, times the ratio of integrals over Table 7's tail. The P parts: the replication's
   realized measures and VAR(22) forecast (`var_forecasts.py`) on the E-mini returns, with the
   fixed 2003-2008 P tail parameters.
5. A day with fewer than 10 valid puts or 10 valid calls is left out and listed
   (`_output/monitor_excluded_days.csv`); a session with no quotes at all (an outage) is
   retried every night until the quotes arrive.

**Tests and data validation.**

- Unit tests (`src/test_monitor.py`, `src/test_update_monitor.py`, `src/test_monitor_report.py`):
  the grid and the roll, the overnight return across a roll, the index's formula, the
  screen and outage handling, and that updating night by night gives exactly the same
  history as building it at once.
- Data validation, with tolerances in `src/monitor_tolerances.py` (asserted by
  `test_monitor.py` and printed beside each result in `monitor_checks`): put-call parity
  forward against the traded future (within 0.25% on at least 90% of days), the E-mini realized
  measures against the replication's SPY panel (continuous variation correlation of at
  least 0.9 and a ratio of means in 0.8-1.25; overnight-return correlation of at least 0.9), roll
  timing (3-14 days before expiry), and the largest overnight return (below 10%).
  `src/test_databento.py` also compares the E-mini tail measures with SPX options
  over the month they overlap.

**Where it stops being reliable.**

- *The P part is almost zero.* The replication's P tails are thin (README deviations 1, 17 and
  26), so the P part is about 0.0005% of the Q part on the left and about 2.6% on the
  right (`monitor_comparison.csv`). The index is in practice the Q left premium less the Q
  right one: it moves with option prices and does not separate fear from expected
  losses.
- *E-mini options are not SPX options.* Different contract, closing time (3:00 p.m.
  Central, not 4:15 p.m. Eastern) and liquidity; the validation compares them over one
  month only.
- *The parameters are fixed.* The update found the Q tail shape is not stable after 2008
  (see "Update"), so the level of the index can drift from what re-estimated parameters
  would give; its day-to-day changes are the informative part.
- *Short sample.* About sixteen months, with nothing like 2008 in it, so it has not been tested
  in a crisis. Thinly quoted days are excluded, and parity gaps of up to 7% occur on a few days.
- *Near expiry.* The lowest day so far (2026-11-20, -0.149) is on options 5 business days from
  expiry, with an implied volatility of 50% against 28% on the next expiry the following
  session, so a near-expiry value may reflect the contract more than a change in fear.

**What we would build next.** Re-estimate the P tail on E-mini data back to 2010 (which would
give the P part something to measure), refit the Q tail shape on a rolling window, and
compare the monitor with SPX options over a longer period.

## P tail estimates: checks, sensitivity, Table 1 input, update data

Pipeline (`doit p_tail_fit p_tail_sensitivity p_tail_simulation_exhibit validate_bpq`;
the update data: `doit pull:taq_spy_update clean_taq_update p_panel_update`):

| Step | File | Output |
|---|---|---|
| P tail fit for Table 1 (xi, sigma, full-day rate beyond 0.6%, covariance) | `src/p_tail_fit.py` | `_data/p_tail_fit.parquet` |
| Tail estimates by window and cutoff (the figures the course staff asked for) | `src/p_tail_sensitivity.py` | `_output/p_tail_sensitivity{,_full}.*`, `_output/p_tail_by_window.*`, `_output/p_tail_sensitivity.csv` |
| Monte Carlo of the tail estimator | `src/simulate_p_tails.py`, `src/p_tail_simulation_exhibit.py` | `_output/p_tail_simulation.{csv,png,pdf}`, `p_tail_simulation_macros.tex` |
| Comparison with Bollerslev, Patton and Quaedvlieg (2016) | `src/pull_bpq.py`, `src/validate_bpq.py` | `_output/validation_bpq.{csv,png,pdf}`, `validation_bpq_macros.tex` |
| Update bars and P panel, Jan 2009 - Aug 2025 | `src/clean_taq.py update`, `src/realized_measures.py update` | `_data/taq/spy_bars_5min_update.parquet`, `_data/p_panel_update/` |
| The live monitor's SPY panel: the update's, built to `LIVE_SPY_END_DATE` (2025-12-31), read only by the monitor's E-mini vs SPY check | `src/clean_taq.py live`, `src/realized_measures.py live` | `_data/taq/spy_bars_5min_live.parquet`, `_data/p_panel_live/` |

Tolerances were fixed before each first run.

- **Table 1 input.** `jump_intensities.py` (Table 1) reads `_data/p_tail_fit.parquet`:
  per tail, xi and sigma (psi scale), the truncation level, and the yearly rate of
  moves beyond it over full days, 252 (a + b mean CV / (1 - pi)), the same
  intensity as Figure 2 (deviation 17), with the covariance of the three for
  delta-method standard errors. The rate's covariance includes the sampling
  error of mean CV, most of its uncertainty since our moves bunch into late 2008:
  its standard error is that of 252 mean(N) / (1 - pi) computed directly
  (`test_p_tail_fit.py`).
- **Sensitivity.** The paper's GMM is re-fitted for each window (one pooled fit
  per window, not an average) and each cutoff from 0.4% to 1.4%, by the paper's
  method and by a jump-conditioned check (only moves also beyond their jump
  threshold). Outside the 2008 crisis xi moves toward the paper's 0.39 / 0.44;
  every cell, with its standard error and move counts, is in
  `_output/p_tail_sensitivity.csv`.
- **Monte Carlo.** The paper's own tails (Table A.I) are simulated on top of
  normal diffusive 5-minute returns with our CV path and time-of-day factor (50
  replications), and fitted as the paper does. Jumps are drawn from 0.5% up (the
  same GPD, extended below the cutoff), so diffusion can carry them across 0.6%
  both ways. On calm volatility (our pre-July-2007 path) the estimator recovers
  the paper's tails: median xi 0.38 / 0.41 against 0.39 / 0.44 (test: within
  0.10). On our 2003-2008 volatility it returns 0.09 / 0.11 (tests: below 0.30,
  and at least 0.15 below the calm path), close to our data's 0.12 / 0.20: the
  0.6% cutoff admits ordinary crisis moves, about 5-6 fitted per true jump beyond
  0.6% (test: at least 3). Fitting only the moves flagged as jumps leaves 1.3 per
  true jump but still gives 0.07 / 0.08, as crisis diffusion blurs the jumps too
  (reported, not tested). Drawing jumps only beyond 0.6% would bias xi down even
  on calm volatility, which is why they start at 0.5%.
- **BPQ (2016).** Our daily measures against BPQ's S&P 500 index measures, on
  their common hours (09:35-16:00 ET), 1,325 days: corr(log RV) 0.997 (≥ 0.95),
  median RV ratio 0.98 (0.80-1.25), corr(log CV, log BPV) 0.965 (≥ 0.90). Our
  truncation classifies more of RV as jumps than their bipower split (19% vs. 8%).
- **Update data** (`test_p_update.py`, 9 checks, all pass): every NYSE day from
  January 2009 to August 29, 2025 (`UPDATE_END_DATE`) has the full grid; the largest 5-minute move is
  3.8% (< 8%); TAQ's close is within 0.01% (median) and 0.96% (max) of CRSP's
  (< 0.1%, < 2%); realized variance on 2020-03-16 is 85 times the median day (> 5); and Figure 6's
  shape holds on 2009-2025 with the replication's tolerances (first bar 1.87, midday low 0.70, correlation with the paper's curve 0.80).

## Repository layout

| Path | What it holds |
|---|---|
| `dodo.py` | The pipeline: every pull, cleaning step, exhibit, test run, the report and the site (`doit list` shows the tasks) |
| `src/settings.py` | Configuration: secrets and machine facts from `.env`, and the sample dates as committed constants |
| `src/pull_*.py` | Downloads from WRDS (OptionMetrics, TAQ, CRSP), FRED, BPQ's website and Databento into `_data/` (`pull_*` functions query the source, `load_*` functions read the saved copy) |
| `src/clean_*.py` | Cleaning only: each turns a raw pull into a tidy panel in `_data/` |
| Other `src/*.py` | Analysis: the measures, estimates, validation checks, tables and figures (written to `_data/` and `_output/`) |
| `src/test_*.py` | Unit tests on synthetic data (they run in GitHub Actions), and replication and data-validation tests on the pulled data (skipped, with a message, when it is missing) |
| `src/01_walkthrough.ipynb.py` | The walkthrough notebook (jupytext percent format), executed by `doit` and published on the site |
| `reports/report.tex` | The LaTeX report; every number in it is a macro written by the pipeline |
| `chartbook.toml`, `docs_src/`, `src/chart_pages.py` | The ChartBook site: the catalog of dataframes, charts and the notebook, the site's pages, and the HTML pages that put the PNG figures (validation checks, monitor) on the site |
| `data_manual/` | Hand-made inputs kept in git: the digitized curve of the paper's Figure A.1 and the live monitor's parameters |
| `_data/`, `_output/`, `docs/` | Pulled data, generated output and the built site: git-ignored and rebuilt by `doit` |

Formatting: [Ruff](https://docs.astral.sh/ruff/), with `ruff format . && ruff check --fix .`.

## Deviations from the paper

Every place we depart from, or have to interpret, Bollerslev and Todorov (2011).
The LaTeX report draws on this section. **Add a row when you make a choice that
differs from the paper.** Page and equation references are to the published
version (*Journal of Finance* 66(6), 2011); exhibit numbers follow the course's
working-paper numbering (Figure 6 = JF Figure A.1, Table 7 = JF Table A.II).

| # | Item | Paper | Ours | Why | Affects | Ref |
|---|---|---|---|---|---|---|
| 1 | P-side sample and estimation window | 5-min futures Jan 1990–Dec 2008; P parameters estimated through Jun 2007 | SPY Sep 10, 2003–Dec 2008; P parameters (and TOD) estimated on the whole window (`P_ESTIMATION_START_DATE`, `P_ESTIMATION_END_DATE`) | WRDS Daily TAQ starts 2003-09-10; only 4 moves > 0.6% before Jul 2007, too few to fit a tail (instructor email, Dec 2) | Fig 2 has no clean out-of-sample period; Fig 6; Tables 1, A.I | p. 2180; App. A.1 |
| 2 | High-frequency instrument | S&P 500 futures (Tick Data) | SPY ETF trades (TAQ) | No index futures on TAQ; Databento futures start 2010 | All P-side exhibits | Sec. IV.A |
| 3 | Daily grid | 81 prices 8:35–15:15 CST | 81 bars 09:35–16:15 ET, last trade in each 5-min bar; SPY trades 15 min past the NYSE close | Same clock times; the last 3 bars are thin for SPY | Fig 6 end-of-day bars | p. 2180 |
| 4 | TOD formula (A10) | Denominator printed without the truncation indicator and with an undefined upper limit `M` | Truncation in both numerator and denominator; `M` = n−1 = 80 | `M` appears nowhere else; NOI_i only puts the two in "the same units" if both are truncated; the threshold uses jump-free CV, so TOD must average 1 over continuous variation; the paper's own Fig A.1 averages 0.998 (digitized) | Fig 6; all jump thresholds | p. 2205 |
| 5 | Δ_n | Δ_n = 1/n | n = 81 prices, Δ_n = 1/81 | Literal reading | Thresholds | p. 2205 |
| 6 | Threshold on the first day | "use ᾱ" | α_{1,i} = ᾱ · sqrt(TOD_i) · Δ_n^0.49 (ᾱ already contains the 3) | Literal reading | First day only | p. 2206 |
| 7 | Early-close days (14 in Sep 2003–Dec 2008) | Not discussed | Kept and flagged (`early_close`); measures on the bars they have; excluded from ᾱ and TOD; the next day's threshold uses CV_{t−1} scaled by ΣTOD / ΣTOD over the bars present | Measured values stay as measured; ᾱ and TOD are averages over full days; a half day's CV covers about half a day of variance, which would lower the next day's threshold and over-flag jumps. Dropping the days instead would make the next day's overnight return absorb the whole dropped day | P panel, thresholds | — |
| 8 | 2005-06-01 | — | NYSE calendar has a 15:56 close, so the grid ends 16:10 (80 prices, 79 increments); treated as an early close | Calendar data | One day | — |
| 9 | Overnight return and SPY dividends | (p_{t+π} − p_t) on futures (no dividend drop) | log(P_09:35 + D_t) − log(P_last, t−1), with D_t the CRSP ex-date dividend | SPY drops by its dividend (~0.4–0.5%) on ~4 ex-dates a year, about the size of a typical overnight move | HAR-VAR input; π | App. C |
| 10 | Empty 5-min bars | — | Previous close carried forward (zero return); `n_trades = 0` marks them | Last-price interpolation | Thin late bars | `clean_taq.py` |
| 11 | Figure 1 implied vols | OptionMetrics IVs | Backed out of mid quotes with our forward and maturity | Vendor IVs use different inputs; see Figure 1 section | Fig 1 | Sec. IV.B |
| 12 | Figure 1 day count | 3,237 days | 3,272 days | Likely OptionMetrics vintage; within the ±2% tolerance | Fig 1 | p. 2181 |
| 13 | Mar 14, 2008 spike | LT^Q ≈ 10 | ≈ 15 | 8-day rule read as calendar days to expiration (literal) | Fig 1 | fn. 28 |
| 14 | QV^Q at K_0 | — | Put/call average via put-call parity | Only OTM quotes kept | Fig 1 | — |
| 15 | Zero curve on bond holidays | — | Previous day's curve | OptionMetrics gaps | Fig 1 | — |
| 16 | Threshold after a day with no continuous variation | Not discussed | If CV_{t−1} = 0, the next day's threshold falls back to the first-day rule (row 6) | With CV_{t−1} = 0 the recursion would set every later α_{t,i} to 0 and flag every move as a jump. Never binds in Sep 2003–Dec 2008 (smallest daily CV ≈ 4e-6); a safeguard for the update sample | Thresholds (none in our sample) | p. 2206 |
| 17 | P jump intensity in ERP(k), VRP(k) | α_0 + α_1 σ² per full day (close to close), α_0, α_1 ≥ 0. Appendix C approximates expected integrated volatility "from the sum of the relevant forecasts for the first element in X_t" (CV), i.e. a + b E[CV] | a + b E[CV] / (1 − π) floored at zero | Our deviation from Appendix C. CV covers only the active part of the day, a share 1 − π of its variance, and the paper's own count moment is (1 − π) a + b CV; with the intensity per full day (eqs. 27–28), the model-consistent full-day rate scales CV by 1/(1 − π). At the mean CV it equals the observed moves per day / (1 − π) (`test_p_intensity_is_per_full_day_including_the_overnight`). Table I does not show which the paper's exhibits used: the daily rate at 0.6% that it implies with Table A.I's parameters is close to the trading-hours count of moves (p. 2201) for falls, but to the full-day rate for rises. Appendix C's version is one line in `p_intensity`. The floor: unrestricted a is negative on our window (the 0.6% cutoff admits diffusive crisis moves; see the Figure 2 section) | Fig 2 P part (negligible: 0.08% of the Q part, 0.05% with Appendix C's version); Table 1's P rate; the 10% rates in the P sensitivity figures | eq. (27)-(28); App. C (p. 2206); eq. 3.6 |
| 18 | P tail standard errors | Not stated | Exactly identified GMM sandwich, Parzen kernel, lag count by Newey and West's (1994) rule for the Parzen kernel, ⌊4(T/100)^{4/25}⌋ (6 lags for Sep 2003–Dec 2008) | Daily moment contributions are serially correlated, so a long-run covariance is needed. The rule is a convention, not a bound: the standard error of Table 1's P rate grows with the lag count (24 at 6 lags, 42 at 30, 55 at 70, for falls), because the moves bunch into late 2008. The paper's 70 lags are for its rank tests on 1990–2008 volatility series; our 0.6% moves are bunched into late 2008, and 70 lags of mostly empty days shrank the standard error of ξ to about half the textbook (1+ξ)/√n (checked on simulated data, `test_p_tail_standard_errors.py`). The lag count changes only standard errors, not estimates | Standard errors of the P tail estimates (`_data/p_tail_parameters.csv`) and the sensitivity figure's bands | App. A.1 |
| 19 | VAR(22) estimation | OLS, standard errors not stated | OLS on X = (CV, RJV, LJV, overnight²) in daily %², White standard errors; estimated on the P window (row 1) | Heteroskedastic residuals | Fig 2 P part | App. C |
| 20 | Figure 2 before Oct 2003 | P and Q on 1996-2008 | Options-only premia (P part set to 0) for the comparison with the paper's 1996-2007 numbers | No TAQ before Sep 2003; the P part is 0.08% of the Q part on our window | Fig 2 comparison, replication tests | Table 2 |
| 21 | Update data (after Dec 2008) | — | SPY 5-minute bars from TAQ through Aug 29, 2025 (`UPDATE_END_DATE`: the last OptionMetrics date, so options and SPY end together), the same source and grid as the replication; no E-mini futures and so no seam between sources. Kept apart from the replication data: `_data/taq/spy_bars_5min_update.parquet` and `_data/p_panel_update/`, with TOD and ᾱ re-estimated on Jan 2009–Aug 2025 | One instrument throughout keeps the 0.6% cutoff and the realized measures comparable across 2003–2025; the course suggests E-mini for the modern period, but Databento futures start in 2010 and would add a source change mid-sample; the update bars pass the replication's data checks with tolerances committed before the data were cleaned (`test_p_update.py`) | All P-side update exhibits | — |
| 22 | Windows spanning 2008/2009 in the P sensitivity figures | — | The replication and update panels joined (`realized_measures.join_panels`); each keeps its own jump thresholds α_{t,i} | The two panels have their own TOD and ᾱ (row 21); the paper's method does not use α_{t,i}, so only the jump-conditioned check is affected | `p_tail_sensitivity_full`, `p_tail_by_window` | — |
| 23 | Table 7 standard errors | Not stated | Delta method on the exactly identified GMM; Parzen kernel with 70 lags (`estimate_q_tails.py`) | The daily option measures are highly persistent, and 70-lag Parzen is the paper's own choice for its rank test on these measures (Table 4); ours are 0.9-1.8 times the paper's | Table 7, Table 1 (Q standard errors) | Table A.II |
| 24 | Level of the Q tail measures | The six mean tail measures implied by Table 7 | Our six sample means are 5.5-8% higher (`_output/table7_tail_means.csv`), so the jump rates (alpha nu_bar) are about 6% higher; xi and sigma are within one standard error | Not a choice: the OptionMetrics vintage and implied vols backed out of mid quotes (row 11) | Table 7, Table 1 (Q column), Fig 2 (Q part) | Table A.II |
| 25 | Table 1, Q column | Table 1 | From Table 7's fit: 4.6-14% above the paper, within 1.1 of its standard errors. Falls below -20% are 11.6 times as likely as rises above 20% (paper 12.5, "more than twelve times"); the gap is 6.8 standard errors, so it stays highly significant | Inherited from row 24, plus our larger xi+ (0.091 vs. 0.079) beyond 20% | Table 1 | Table I |
| 26 | Table 1, P column | The Table 6 fit on 5-minute futures, Jan 1990-Jun 2007 | The P tail fit on Sep 2003-Dec 2008 SPY (rows 1, 17, 18): intensities 3-39% of the paper's for rises and below 2% for falls, with standard errors far below the paper's (five pre-set tests not met, marked xfail) | Thin fitted tails (xi 0.12 / 0.20 vs. 0.39 / 0.44) from the crisis-heavy window, where most moves beyond 0.6% are not jumps | Table 1 | Table I; Table A.I |
| 27 | The paper's Table 6 against its Table 1 (P) | Table 1's P column, from Table 6 | Table 6's printed parameters reproduce the shape of Table 1's P column for rises but not for falls: the -10% / -7.5% ratio is 0.436 against Table 1's 0.47 (rounding allows 0.45-0.49), and no single mean variance matches both tails' levels (rises imply 0.84, falls 0.50, in daily %²) | An inconsistency in the paper, found while replicating Table 1 | Table 1 (P falls) | Tables I and A.I |
| 28 | Figure 2 after the paper | Parameters estimated through Jun 2007, premia plotted to Dec 2008 | Baseline: every parameter (Q tails, P tails, VAR) held at the replication's estimate, so 2009-2025 is out of sample; robustness line: all re-estimated through `UPDATE_END_DATE` | The paper's own out-of-sample convention; the robustness line shows the estimates do not drive the result | Figure 2 update | — |
| 29 | SPY after 16:00 ET in the update | Futures trade to 15:15 CST | SPY still trades after 16:00 (thousands of trades on sample days in 2009 and 2024), but from 2009 every trade after 16:05 carries the extended-hours code `T`, which our filter drops; in 2008 about half carried no `T` and were kept (checked on 2008-06-02, 2009-06-01, 2024-06-03). So the update's 16:10 and 16:15 bars are empty on 99.9% of days and TOD is near 0 there and the 12 stray late prints count as jumps, 4 of them beyond 0.6% (of 570 such moves) | Same filter as the replication: the update keeps regular-hours trades only, as intended; the 4 stray moves are 0.7% of the update's moves beyond 0.6%, so nothing is changed | Figure 6 update, P tails of the update | `pull_taq.py` |
| 30 | Update options pull | Not applicable | The update's SQL keeps only standard AM-settled monthlies (`expiry_indicator IS NULL AND am_settlement = 1`, the cleaning step's own rule); the replication's pull is unchanged | SPXW weeklies and dailies dominate the option rows after 2015; the cleaning step drops them anyway | Q-side update exhibits; the update's filter counts start after this filter | `pull_optionmetrics.py` |
| 31 | Variance split (Table 2) window and VAR | Q: Jan 1996-Jun 2007; P: Jan 1990-Jun 2007, with the VAR estimated on the P window | Oct 2003-Jun 2007 for both (first day with 22 lags of 5-minute data); the VAR refitted on Sep 2003-Jun 2007 for E(QV^P), not Figure 2's Sep 2003-Dec 2008 VAR | No TAQ before Sep 2003 (row 1). Fitted through 2008, the VAR reverts to a crisis-raised level and expects 0.0178 a year on 2003-2007 against 0.0111 realized, which would shrink the premium to a quarter; the paper fits its VAR on the window it averages over | The variance shares only (`tail_risk_shares.py`) | Table 2; App. C |

Not a deviation, but worth knowing: (A10) uses one truncation level for every
bar, so under a strong U-shape it trims some diffusive moves in the busiest bars
and TOD at the open and close is biased slightly down. We replicate the
estimator as printed (apart from row 4).

Also not a deviation, but it matters for the P tail estimation: the paper takes
the 0.6% tail cutoff to exceed the maximum threshold α_{t,i} (p. 2201), so every
increment beyond 0.6% is a jump. In our sample this holds before July 2007 but
not in the crisis, when α_{t,i} itself exceeds 0.6% on a large share of
increments and most 0.6% moves fall below their threshold (see
`_output/large_moves_06pct.csv` and `large_moves_06pct_monthly.png`).

