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

