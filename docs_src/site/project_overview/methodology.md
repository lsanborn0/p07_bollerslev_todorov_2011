# Methodology

## Approach

The paper's premia compare two expectations of the same jump payoffs: one under
the statistical measure P, one under the risk-neutral measure Q. We build each
side the way the paper describes, then combine them.

**Q side: what options price.**

- **Figure 1.** RT<sup>Q</sup>(k) and LT<sup>Q</sup>(k) are the forward prices of
  a call 10% above and a put 10% below the forward, divided by the time to
  expiry in trading days and by the forward (eqs. 2.4-2.5). For short-dated,
  far out-of-the-money options this is approximately the expected payoff from
  jumps beyond the strike, per year.
- **Table 7.** The paper assumes (eq. 19; working paper eq. 2.6) that the
  risk-neutral jump distribution has a fixed shape and a level that moves
  freely each day. Beyond moves of 7.5%, extreme value theory gives each tail a
  generalized Pareto shape (index ξ, scale σ). Three parameters per tail are
  estimated by exactly identified GMM from the average option measures at three
  strikes, over January 1996 - June 2007, with closed-form tail integrals
  (`tail_integrals.py`).
- **Table 5.** A Monte Carlo check of the option-based measures (Section VI.C).
  Option prices are simulated from four models whose true jump tails are known
  (Merton, and three square-root volatility models with normal or
  tempered-stable jumps), the measures are computed from those prices, and the
  estimates are compared with the truth. Real options have a few weeks to
  expiry, so some of their value comes from ordinary volatility rather than
  jumps; the table shows how large that bias is.

**P side: what jumps actually do.**

- **Figure 6 and the P panel.** Each 5-minute return is a jump if it exceeds a
  threshold that scales with the previous day's continuous variation and the
  time-of-day factor (Appendix B), which separates each day's continuous and
  jump variation.
- **P tails.** Moves beyond 0.6% are fitted with generalized Pareto tails and a
  jump rate that rises with volatility, by GMM (Appendix A.1); a VAR(22) on the
  daily realized measures forecasts volatility to each option's expiry
  (Appendix C).

**Table 1.** How often jumps beyond ±7.5%, 10% and 20% happen per year, under
each measure: the jump rate implied by each side's fitted generalized Pareto
tail (Table 7 for Q, the P tail fit for P), with delta-method standard errors.

**Figure 2.** For each tail, ERP(k) and VRP(k) are the P expectation minus the
Q expectation of the jump payoff (the percentage move for ERP, its square for
VRP) beyond ±10%. Under the fixed-shape assumption, each day's Q part is that
day's Figure 1 value times a constant set by Table 7's shape. The P part is
small next to the Q part (under 0.1%), so the premia are set by option prices,
and the options-only version extends the comparison back to 1996, before TAQ.

## Implementation notes

- **Orchestration.** `doit` (`dodo.py`) runs the whole pipeline: pulls, cleaning,
  exhibits, tests, the walkthrough notebook and this site. Each task declares
  its inputs and outputs, so only what changed is rebuilt.
- **Configuration.** Sample dates are committed constants in `src/settings.py`;
  `.env` holds only the WRDS username and directories, so two people building
  the same commit get the same results.
- **Tests.** Unit tests on synthetic data with known answers (for example, the
  tail estimators recover a known tail index) run in GitHub Actions. Replication
  and data-validation tests read the pulled data and skip without WRDS access.
  Tolerances are fixed before the first run and never loosened; a check that
  misses stays as a strict expected failure with its reason.
- **Captions and the report.** The numbers quoted under each chart are computed
  by the plotting scripts, which also write them as LaTeX macros for the report.

## Caveats

- **Fall 2008 ERP(k).** The paper shows ERP(k) peaking at about 43% in fall 2008;
  ours peaks near 11% and turns negative. In fall 2008 calls 10% out of the
  money were nearly as expensive as puts, and with the paper's own Table 7 the
  melt-up part then offsets the crash part. The paper's own Figure 1 and Table 7
  give the same cancellation. See the walkthrough and the README.
- **P tails.** In the 2008 crisis ordinary 5-minute moves exceed the paper's
  0.6% cutoff, so our P tails come out thinner than the paper's. This does not
  affect Figure 2 visibly, because the P part is so small, but it puts Table 1's
  P intensities far below the paper's (README, deviation 26).
- **Data vintage and instruments.** OptionMetrics has been revised since 2010,
  and SPY stands in for the paper's futures; both are documented with their
  effects in the README's deviations table.
