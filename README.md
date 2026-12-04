p07_bollerslev_todorov_2011
===========================

## About this project

Replication of "Tails, Fears, and Risk Premia" by Bollerslev and Todorov
(Journal of Finance, 2011). Exhibit numbers follow the January 2011 working
paper version linked from the course site.

## Quick Start

### 1. Prerequisites

- **Python 3.12.** Use 3.12 specifically: pandas 2.2 crashes on Python 3.14
  (segmentation fault when reading dates), and CI tests against 3.12.
- **A WRDS account with OptionMetrics and TAQ access.** The first time you connect,
  the `wrds` package asks for your password and offers to save it to
  `~/.pgpass`; say yes so `doit` can run unattended afterwards.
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
Then edit `.env` and set `WRDS_USERNAME` to your WRDS username. `.env` is
git-ignored; never commit it. Sample dates are *not* in `.env`: they are
committed constants in `src/settings.py` (`START_DATE`, `END_DATE`,
`ESTIMATION_END_DATE`, `SPY_START_DATE`, `UPDATE_END_DATE`) so everyone builds
the same sample.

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
Only Table 1 and its data validation (reuses Table 7's six measures; pricing
the deeper options for the validation takes about four minutes):
```bash
doit table1 validate_tail_extrapolation
```
Only the SPY 5-minute bars from TAQ (one WRDS login, then one query per month
from September 2003 to December 2008; an interrupted pull resumes where it
stopped):
```bash
doit pull:taq_spy clean_taq
```
Plain `doit` also pulls the TAQ months after `END_DATE`, through
`UPDATE_END_DATE`.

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

Known differences from the paper:

- **Level:** our six sample means are 5.5-8% above the means implied by
  Table 7 (`_output/table7_tail_means.csv`), so our jump rates are about 6%
  higher. The shape parameters depend only on how the means fall across
  moneyness, and xi and sigma are within one of the paper's standard errors.
- **Standard errors:** ours are 0.9 to 1.8 times the paper's; the paper does
  not state its method (see above).

## Table 1: Mean jump intensities

Pipeline (`doit table1 validate_tail_extrapolation`), starting from Table 7's
six daily measures:

| Step | File | Output |
|---|---|---|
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
- **Standard errors:** delta method on that covariance (Parzen kernel, 70
  lags, as for Table 7).
- **Under P (step 5): not yet in the repository.** The P column comes from
  Table 6's P tail fit on high-frequency data. Step 5 should save its fit to
  `_data/p_tail_fit.parquet` in the format of
  `jump_intensities.tail_fits_to_frame`: per tail, xi, sigma, tr (e^0.006 - 1
  for rises, e^0.006 for falls), the average yearly rate of jumps beyond tr
  (under the paper's (3.6), Table 6's alpha_0 and alpha_1 terms combined with
  the mean variance), and the covariance of the three. Add that file to the
  `table1` task's `file_dep`; `doit table1` then fills the P column, and the
  P tests, whose tolerances are already fixed, stop skipping.

Replication tests (`src/test_table1_replication.py`). Our Q intensities are a
function of our Table 7 estimates, which were known when these tolerances were
set, so for Q they cannot be blind: we applied Table 7's pre-registered rule
unchanged (3 of the paper's standard errors or 25%, whichever is wider).
Standard errors in parentheses:

| Jump size | Paper, Q | Ours, Q | Tolerance | Paper, P | Ours, P |
|---|---|---|---|---|---|
| > 7.5% | 0.5551 (0.0443) | 0.5881 (0.0794) | ±0.1388 (25%) | 0.0098 (0.0142) | step 5 |
| > 10% | 0.2026 (0.0206) | 0.2144 (0.0362) | ±0.0618 (3 s.e.) | 0.0050 (0.0083) | step 5 |
| > 20% | 0.0069 (0.0014) | 0.0079 (0.0020) | ±0.0042 (3 s.e.) | 0.0010 (0.0022) | step 5 |
| < -7.5% | 0.9888 (0.0525) | 1.0446 (0.0885) | ±0.2472 (25%) | 0.0036 (0.0048) | step 5 |
| < -10% | 0.5640 (0.0346) | 0.5901 (0.0589) | ±0.1410 (25%) | 0.0017 (0.0026) | step 5 |
| < -20% | 0.0862 (0.0084) | 0.0916 (0.0121) | ±0.0252 (3 s.e.) | 0.0002 (0.0005) | step 5 |

All Q tests pass:
- Our intensities are 5-14% above the paper's, within 1.1 of its standard
  errors.
- Our standard errors are 1.4-1.8 times the paper's (tolerance: a factor of 3).
- Falls are more likely than rises at every size, the "investor fears" of
  page 18.

The P tests skip until step 5 is in. Their tolerances are already fixed:
- each intensity within the same rule, and standard errors within a factor of
  3;
- Q above P at every size, and by at least 10 times for falls;
- the left and right P tails within 2 standard errors of each other, as page
  18 says.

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

Known differences from the paper:

- **Level:** the Q intensities inherit Table 7's level difference: about 6%
  higher at ±7.5% and ±10%, and 14% higher for rises above 20%, where our
  larger xi+ fattens the far tail.
- **"Twelve times":** page 18 says the Q intensity of falls below -20% is more
  than twelve times that of rises above 20% (12.5 in Table 1). Ours is 11.6,
  and the gap is 6.8 standard errors, so the paper's point that it is "highly
  statistically significant" holds.
- **Heads-up for step 5:** Table 6's printed P parameters reproduce the shape
  of Table 1's P column for rises, but not for falls. They put the < -10%
  intensity at 0.436 of the < -7.5% one, against Table 1's 0.47 (rounding
  allows 0.45 to 0.49). Also, no single mean variance matches both tails'
  levels: the rises imply 0.84 and the falls 0.50, in Table 6's daily units.
  Expect the P falls to differ from Table 1 even with a perfect step 5.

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
on early closes), that no 5-minute return exceeds 5%, that SPY x 10 stays
within 0.5% (median) and 2% (maximum) of the SPX close, compared at the NYSE
close (needs `doit pull:optionmetrics_spx`), and that realized variance on
2008-10-13 is at least 5 times the median day.

Known item: the NYSE calendar has a 15:56 close on 2005-06-01, so that day's
grid ends at 16:10 (80 bars) and its last traded bar (16:15) is dropped.


### Other commands

#### Unit Tests and Doc Tests

You can run the unit test, including doctests, with the following command:
```
pytest --doctest-modules
```

You can build the documentation with:
```
rm ./src/.pytest_cache/README.md
jupyter-book build -W ./
```
Use `del` instead of rm on Windows


#### Setting Environment Variables

You can [export your environment variables](https://stackoverflow.com/questions/43267413/how-to-set-environment-variables-from-env-file)
from your `.env` files like so, if you wish. This can be done easily in a Linux or Mac terminal with the following command:
```bash
set -a  # automatically export all variables
source .env
set +a
```
On Windows (PowerShell):
```powershell
Get-Content .env | ForEach-Object { if ($_ -match '^([^=]+)=(.*)$') { [Environment]::SetEnvironmentVariable($matches[1], $matches[2], 'Process') } }
```

### Formatting

This project uses [Ruff](https://docs.astral.sh/ruff/) for linting and formatting Python code.

```bash
# Auto-fix linting issues (e.g., unused imports, undefined names)
ruff check . --fix

# Format code (consistent style, spacing, line length)
ruff format .

# Sort imports, then fix linting issues, then format
ruff format . && ruff check --select I --fix . && ruff check --fix .
```

- `ruff check --fix` applies safe auto-fixes for linting violations
- `ruff format` formats code similar to Black
- `--select I` targets only import sorting rules (isort-compatible)

### General Directory Structure

 - The `assets` folder is used for things like hand-drawn figures or other
   pictures that were not generated from code. These things cannot be easily
   recreated if they are deleted.

 - The `_output` folder, on the other hand, contains dataframes and figures that are
   generated from code. The entire folder should be able to be deleted, because
   the code can be run again, which would again generate all of the contents.

 - The `data_manual` is for data that cannot be easily recreated. This data
   should be version controlled. Anything in the `_data` folder or in
   the `_output` folder should be able to be recreated by running the code
   and can safely be deleted.

 - I'm using the `doit` Python module as a task runner. It works like `make` and
   the associated `Makefile`s. To rerun the code, install `doit`
   (https://pydoit.org/) and execute the command `doit` from the `src`
   directory. Note that doit is very flexible and can be used to run code
   commands from the command prompt, thus making it suitable for projects that
   use scripts written in multiple different programming languages.

 - I'm using the `.env` file as a container for absolute paths that are private
   to each collaborator in the project. You can also use it for private
   credentials, if needed. It should not be tracked in Git.

### Data and Output Storage

I'll often use a separate folder for storing data. Any data in the data folder
can be deleted and recreated by rerunning the PyDoit command (the pulls are in
the dodo.py file). Any data that cannot be automatically recreated should be
stored in the "data_manual" folder. Because of the risk of manually-created data
getting changed or lost, I prefer to keep it under version control if I can.
Thus, data in the "_data" folder is excluded from Git (see the .gitignore file),
while the "data_manual" folder is tracked by Git.

Output is stored in the "_output" directory. This includes dataframes, charts, and
rendered notebooks. When the output is small enough, I'll keep this under
version control. I like this because I can keep track of how dataframes change as my
analysis progresses, for example.

Of course, the _data directory and _output directory can be kept elsewhere on the
machine. To make this easy, I always include the ability to customize these
locations by defining the path to these directories in environment variables,
which I intend to be defined in the `.env` file, though they can also simply be
defined on the command line or elsewhere. The `settings.py` is responsible for
loading these environment variables and doing some preprocessing on them.
The `settings.py` file is the entry point for all other scripts to these
definitions. That is, all code that references these variables and others are
loaded by importing `config`.

### Naming Conventions

 - **`pull_` vs `load_`**: Files or functions that pull data from an external
 data source are prepended with "pull_", as in "pull_fred.py". Functions that
 load data that has been cached in the "_data" folder are prepended with "load_".
 For example, inside of the `pull_CRSP_Compustat.py` file there is both a
 `pull_compustat` function and a `load_compustat` function. The first pulls from
 the web, whereas the other loads cached data from the "_data" directory.


### Dependencies and Virtual Environments

#### Working with `pip` requirements

This project uses `pip` with a virtual environment. Install requirements with:
```bash
pip install -r requirements.txt
```

To update the requirements file after adding new packages:
```bash
pip freeze > requirements.txt
```

