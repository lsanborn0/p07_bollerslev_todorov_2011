# Data Sources

## Overview

All data are pulled by code from WRDS (and FRED, for one validation check). The
pulled and derived files live in `_data/`, which is git-ignored: **no data is
committed to the repository**. A WRDS account with OptionMetrics and TAQ access
is required to rebuild them.

## Datasets

| Dataset | Source | Frequency | Used for |
|---------|--------|-----------|----------|
| S&P 500 index options (`secid = 108105`), forward prices, zero-coupon curve | OptionMetrics IvyDB US, via [WRDS](https://wrds-www.wharton.upenn.edu/) (`pull_optionmetrics.py`) | Daily, Jan 1996 - Dec 2008 | The Q side: Figure 1, Table 7, Figure 2, Table 1's Q column |
| SPY trades, aggregated to 5-minute bars | WRDS Daily TAQ, millisecond tables (`pull_taq.py`) | 5-minute, Sep 2003 - Dec 2008 | The P side: realized measures, Figure 6, Figure 2's P part, Table 1's P column |
| SPY daily records (dividends) | CRSP daily stock file, via WRDS (`pull_crsp_spy.py`) | Daily | Overnight returns with dividends added back |
| CBOE VIX | [FRED](https://fred.stlouisfed.org/series/VIXCLS) (`pull_fred.py`) | Daily | Validation of the option-implied volatility |

## Data pipeline

### Options (the Q side)

- **Pull.** Every SPX option quote with at most 60 days to expiry, with
  OptionMetrics' forward prices and zero-coupon curve (about 730,000 rows).
- **Clean** (`clean_optionmetrics.py`, Section 4.2 of the paper). Standard
  AM-settled monthly contracts; valid quotes (bid > 0, ask > bid, implied
  volatility available); the nearest expiry with at least 8 calendar days
  left; out-of-the-money options only. Each filter's row count is an exhibit
  (`optionmetrics_filter_counts`), and every trading day survives every filter.
- **Measures** (`risk_neutral_measures.py`). Each day, implied volatilities
  backed out of the mid quotes are interpolated to the strikes 10% above and
  below the forward and priced with Black's formula, giving RT<sup>Q</sup> and
  LT<sup>Q</sup>; QV<sup>Q</sup> follows the VIX formula. Table 7 uses the same
  construction at six strikes (`q_tail_measures.py`).
- **Validation.** √QV<sup>Q</sup> against the CBOE VIX (correlation 0.99);
  put-call parity against OptionMetrics' forward; coverage and no-arbitrage
  checks on the deep out-of-the-money quotes.

### Intraday returns (the P side)

- **Instrument.** The paper uses 5-minute S&P 500 futures prices, which are not
  on WRDS. SPY (the S&P 500 ETF) trades from TAQ stand in for them. TAQ's
  millisecond tables start on September 10, 2003, so the P side covers Sep 2003 -
  Dec 2008, and the P estimates use that window (per the course staff).
- **Pull** (`pull_taq.py`). One query per month, aggregated to 5-minute bars on
  the WRDS server: regular trades from 09:30 to 16:15 ET, filtered on
  correction and sale-condition codes. An interrupted pull resumes by month.
- **Clean** (`clean_taq.py`). The full 81-price grid on every NYSE day (45 on
  early closes); empty bars carry the previous price and are flagged.
- **P panel** (`realized_measures.py`). Each 5-minute return with its jump
  threshold; each day's realized variance split into continuous variation and
  up- and down-jump variation; the overnight return with dividends from CRSP;
  and the time-of-day factor (Figure 6).

## Notes

- Every derived dataset is documented on its dataframe page on this site, with
  its source, license and columns.
- The data are licensed through WRDS for course use; the site publishes charts
  and summary statistics, not the underlying data.
