# Tolerances, Deviations, and Assumptions

One place for every test tolerance and every place we depart from, or have to
interpret, Bollerslev and Todorov (2011). The LaTeX report and the presentation
draw on this page. **Add yours when you add a test or make a choice.**

Page and equation references are to the published version (Journal of Finance
66(6), 2011). Exhibit numbers follow the course's working-paper numbering
(Figure 6 = JF Figure A.1, Table 7 = JF Table A.II).

## Test tolerances

### Policy (proposed; to be agreed by the group)

The rubric asks for a "reasonable tolerance", fixed "before you see your
results, not after." We hold every replication and validation test to this:

1. **Each tolerance has one of three sources, named in its comment:**
   - **(a) Paper's uncertainty:** ±2 of the paper's reported standard errors
     (Tables 1, 5, 7 / A.I–A.III report them).
   - **(b) Comparison precision:** how exactly the paper's value can be read
     (a number read off a figure, a digitized curve).
   - **(c) Documented data difference:** a known reason we cannot match exactly
     (SPY instead of futures, the Sep 2003–Dec 2008 P window, OptionMetrics
     vintage). These are honest "same sign / same order of magnitude / same
     shape" checks rather than point matches.
2. **Each is a named constant at the top of its test file**, with a one-line
   reason.
3. **Tolerances are committed before the test is run against real data.** The
   commit that adds them must come before the commit or run that reports
   results, so git history shows they were fixed first.
4. **This table lists them all.**

Unit tests on synthetic data (e.g., `RV = CV + RJV + LJV` to 1e-12) use
numerical tolerances that check code, not the paper; they are not listed here.

### Tolerances in the repository

| Exhibit / check | Test file | Quantity | Paper / reference | Tolerance | Source |
|---|---|---|---|---|---|
| Figure 1 | `test_figure1_replication.py` | Trading days 1996–2008 | 3,237 | ±2% | (c) vintage |
| Figure 1 | `test_figure1_replication.py` | Median trading days to expiry | 14 (fn. 28) | ±1 day | (b) |
| Figure 1 | `test_figure1_replication.py` | Mean QV^Q, Jan 1996–Jun 2007 | 0.0472 (Table 2) | ±2 s.e. (0.0092) | (a) |
| Figure 1 | `test_figure1_replication.py` | LT^Q > RT^Q | "substantially exceeds" | ≥ 90% of days | (b) |
| Figure 1 | `test_figure1_replication.py` | Fall 2008 peak of sqrt(QV^Q) | ~100 (figure) | 80–120 | (b) |
| Options validation | `test_validation_options.py` | sqrt(QV^Q) vs CBOE VIX | VIX (FRED) | see file | (c) |
| TAQ bars | `test_taq.py` | Bars per day | 81 full / 45 early close | exact | grid definition |
| TAQ bars | `test_taq.py` | SPY × 10 vs SPX close | SPX (OptionMetrics) | median ≤ 0.5%, max ≤ 2% | (c) |
| TAQ bars | `test_taq.py` | Largest 5-min move | — | < 5% | bad-print screen |
| TAQ bars | `test_taq.py` | RV on 2008-10-13 | crisis day | ≥ 5× median day | plausibility |
| Figure 6 (TOD) | `test_figure6_replication.py` | Mean TOD over bars | 1.00 (digitized Fig A.1: 0.998) | 1 ± 0.05 | (b) |
| Figure 6 (TOD) | `test_figure6_replication.py` | First bar (09:40 ET) | ≈ 1.44 | > 1.2 | (b)+(c) |
| Figure 6 (TOD) | `test_figure6_replication.py` | Midday minimum (11:00–13:00 ET) | ≈ 0.70 | in [0.60, 0.85] | (b)+(c) |
| Figure 6 (TOD) | `test_figure6_replication.py` | Correlation with digitized Fig A.1, bars ending 09:40–16:00 ET | 1 | ≥ 0.70 | (c) SPY vs futures |
| P panel validation | `test_validation_p_panel.py` | Count of 5-min abs(r) > 0.6%, Sep 2003–Jun 2007 | 4 (instructor's count) | ≤ 10 | independent count |
| P panel validation | `test_validation_p_panel.py` | Same, Jul 2007–Dec 2008 | 548 (instructor's count) | 493–603 (±10%) | independent count |
| P panel validation | `test_validation_p_panel.py` | TAQ 16:00 close-to-close vs CRSP SPY `retx` | CRSP daily | corr ≥ 0.99; median abs diff ≤ 5 bp; ≤ 1% of days > 50 bp | (c) |

**Open question for #5 (P-tail estimation):** because the email moves our P
window to Sep 2003–Dec 2008 (vs. the paper's Jan 1990–Jun 2007), matching
Table A.I within ±2 s.e. is not really expected. Those tests will likely need
source (c) tolerances (sign, symmetry of the tails, order of magnitude).

## Deviations and assumptions

| # | Item | Paper | Ours | Why | Affects | Ref |
|---|---|---|---|---|---|---|
| 1 | P-side sample and estimation window | 5-min futures Jan 1990–Dec 2008; P parameters estimated through Jun 2007 | SPY Sep 10, 2003–Dec 2008; P parameters (and TOD) estimated on the whole window (`P_ESTIMATION_START_DATE`, `P_ESTIMATION_END_DATE`) | WRDS Daily TAQ starts 2003-09-10; only 4 moves > 0.6% before Jul 2007, too few to fit a tail (instructor email, Dec 2) | Fig 2 has no clean out-of-sample period; Fig 6; Tables 1, A.I | p. 2180; App. A.1 |
| 2 | High-frequency instrument | S&P 500 futures (Tick Data) | SPY ETF trades (TAQ), the WRDS proxy | No index futures on TAQ; Databento futures start 2010 | All P-side exhibits | Sec. IV.A |
| 3 | Daily grid | 81 prices 8:35–15:15 CST | 81 bars 09:35–16:15 ET, last trade in each 5-min bar; SPY trades 15 min past the NYSE close | Same clock times; the last 3 bars are thin for SPY | Fig 6 end-of-day bars | p. 2180 |
| 4 | TOD formula (A10) | Denominator printed without the truncation indicator and with an undefined upper limit `M` | Truncation in both numerator and denominator; `M` = n−1 = 80 | `M` appears nowhere else; NOI_i only puts the two in "the same units" if both are truncated; the threshold uses jump-free CV, so TOD must average 1 over continuous variation; the paper's own Fig A.1 averages 0.998 (digitized) | Fig 6; all jump thresholds | p. 2205 |
| 5 | Δ_n | Δ_n = 1/n | n = 81 prices, Δ_n = 1/81 | Literal reading | Thresholds | p. 2205 |
| 6 | Threshold on the first day | "use ᾱ" | α_{1,i} = ᾱ · sqrt(TOD_i) · Δ_n^0.49 (ᾱ already contains the 3) | Literal reading | First day only | p. 2206 |
| 7 | Early-close days (~3/yr) | Futures have 81 prices every day | Kept and flagged; measures on the bars they have; excluded from ᾱ and TOD; the next day's threshold uses CV_{t−1} scaled by ΣTOD / ΣTOD over the bars present | A half day's CV covers about half a day of variance, which would lower the next day's threshold and over-flag jumps | P panel, thresholds | — |
| 8 | 2005-06-01 | — | NYSE calendar has a 15:56 close, so the grid ends 16:10 (80 bars); treated as an early close | Calendar data | One day | — |
| 9 | Overnight return and SPY dividends | (p_{t+π} − p_t) on futures (no dividend drop) | log(P_09:35 + D_t) − log(P_last, t−1), with D_t the CRSP ex-date dividend | SPY drops by its dividend (~0.4–0.5%) on ~4 ex-dates a year, about the size of a typical overnight move | HAR-VAR input; π | App. C |
| 10 | Empty 5-min bars | — | Previous close carried forward (zero return); `n_trades = 0` marks them | Last-price interpolation | Thin late bars | `clean_taq.py` |
| 11 | TOD truncation (property of the paper's estimator, not a deviation) | One truncation level for every bar | Same | Under a strong U-shape this trims some diffusive moves in the busiest bars, so TOD at the open/close is biased slightly down; we replicate it as is | Fig 6 | p. 2205 |
| 12 | Figure 1 implied vols | OptionMetrics IVs | Backed out of mid quotes with our forward and maturity | Vendor IVs use different inputs; see README | Fig 1 | Sec. IV.B |
| 13 | Figure 1 day count | 3,237 days | 3,272 days | Likely OptionMetrics vintage; within the ±2% tolerance | Fig 1 | p. 2181 |
| 14 | Mar 14, 2008 spike | LT^Q ≈ 10 | ≈ 15 | 8-day rule read as calendar days to expiration (literal) | Fig 1 | fn. 28 |
| 15 | QV^Q at K_0 | — | put/call average via put-call parity | Only OTM quotes kept | Fig 1 | — |
| 16 | Zero curve on bond holidays | — | Previous day's curve | OptionMetrics gaps | Fig 1 | — |
