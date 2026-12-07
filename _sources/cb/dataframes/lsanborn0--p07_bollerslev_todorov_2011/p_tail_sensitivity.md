# Dataframe: `lsanborn0/p07_bollerslev_todorov_2011:p_tail_sensitivity` - P tail estimates by window and cutoff


```{raw} html
<p class="cb-freshness">Data updated <time class="cb-relative-time" datetime="2026-12-07T02:38:34+00:00" title="2026-12-07 02:38 UTC">2026-12-07</time></p>
```


One row per window, cutoff (`move`, a log move) and `method`: `paper` (every
5-minute move beyond the cutoff, the paper's method) or `jump_conditioned` (only
moves also beyond their jump threshold, our robustness check).

- `n_left`, `n_right`: moves fitted in each tail.
- `xi_*`, `se_xi_*`, `sigma_*`: the GPD tail index (with its GMM standard error) and scale.
- `a_*`, `b_*`: the count equation; `mean_cv`: the window's mean daily CV (%^2).
- `rate_*`: yearly rate of moves beyond the cutoff, per full day (README deviation 17).
- `intensity_*_10`: yearly rate of moves beyond -10% / +10%, as in Table 1.

Cells with fewer than 10 moves in a tail are left empty. Windows after 2008 use
the update panel (README deviations 21-22).



## DataFrame Glimpse

```text
Rows: 132
Columns: 22
$ window                      <str> 'Sep 2003–Dec 2008', 'Sep 2003–Dec 2008', 'Sep 2003–Dec 2008', 'Sep 2003–Dec 2008', 'Sep 2003–Dec 2008'
$ start              <datetime[ns]> 2003-09-10 00:00:00, 2003-09-10 00:00:00, 2003-09-10 00:00:00, 2003-09-10 00:00:00, 2003-09-10 00:00:00
$ end                <datetime[ns]> 2008-12-31 00:00:00, 2008-12-31 00:00:00, 2008-12-31 00:00:00, 2008-12-31 00:00:00, 2008-12-31 00:00:00
$ move                        <f64> 0.004, 0.004, 0.005, 0.005, 0.006
$ method                      <str> 'paper', 'jump_conditioned', 'paper', 'jump_conditioned', 'paper'
$ n_left                      <i64> 751, 111, 457, 65, 267
$ n_right                     <i64> 731, 145, 457, 97, 295
$ mean_cv                     <f64> 0.8916908752025153, 0.8916908752025153, 0.8916908752025153, 0.8916908752025153, 0.8916908752025153
$ xi_left                     <f64> 0.10745368247339976, 0.506029912445634, 0.13804013268418291, 0.0888668301413554, 0.11763042592612842
$ se_xi_left                  <f64> 0.05911559700924324, 0.2147761821761499, 0.06598310756037006, 0.16999170151412818, 0.0760659765100633
$ sigma_left                  <f64> 0.0019120088373281955, 0.0018414560673640481, 0.0019153251274673692, 0.0039157409587823435, 0.002160489494637741
$ a_left                      <f64> -0.4094893065684494, 0.0799624285492391, -0.34950478128746665, 0.03065054312941335, -0.22229270128446982
$ b_left                      <f64> 0.9567230662612316, 0.029292411958753282, 0.662247961874463, 0.030061011458671155, 0.4013567091209194
$ rate_left                   <f64> 198.91529218876985, 29.400262893413387, 121.04432560621544, 17.216370162809643, 70.7195512841565
$ intensity_left_10           <f64> 2.6477337492819366e-06, 0.0344387086450989, 1.97768581664271e-05, 1.7538896808958228e-05, 6.529091982252562e-06
$ xi_right                    <f64> 0.1666871598113481, 0.308228808713633, 0.16789905060121177, 0.14013556620839426, 0.19660063243452366
$ se_xi_right                 <f64> 0.06515724840743006, 0.16016454678245978, 0.05859902214559957, 0.18261377337717907, 0.0685154689292238
$ sigma_right                 <f64> 0.0020217915895760345, 0.002798622266007153, 0.00217287424299407, 0.00399432088172005, 0.0022403974384941636
$ a_right                     <f64> -0.3714720506749776, 0.0812272022696481, -0.3025966261423117, 0.030646422545232515, -0.24278201094315227
$ b_right                     <f64> 0.909607801879736, 0.05680199486535613, 0.6248132125855985, 0.0569056432802007, 0.4411942454298474
$ rate_right                  <f64> 193.61794752329, 38.4057488247292, 121.04432560621545, 25.692121627577464, 78.13583381582836
$ intensity_right_10          <f64> 0.0003865321254532825, 0.013624305865587345, 0.00039500316239385027, 0.000734612350028718, 0.00095344081354803


```



## Provenance



What this is, where it is, what made it and from what, as `index.json` records it.

| | |
|--------------------------------|--------------------------------------------------------------------------------------|
| What                           | Dataframe `lsanborn0/p07_bollerslev_todorov_2011:p_tail_sensitivity`, of pipeline `lsanborn0/p07_bollerslev_todorov_2011`     |
| Where                          | `./_data/p_tail_sensitivity.parquet`                                                                 |
| Content                        | `sha256:01b103d26b871c97e86a0b41ff090ac1af1271c3ffb1824a003f30b6e545a236` · 26,888 bytes · 132 rows · 22 columns                                                               |
| Built by                       | `doit` in `lsanborn0/p07_bollerslev_todorov_2011`                                 |
| Series                         | 22 columns documented                                             |



**Used by:** `lsanborn0/p07_bollerslev_todorov_2011:chart/p_tail_by_window`, `lsanborn0/p07_bollerslev_todorov_2011:chart/p_tail_sensitivity`, `lsanborn0/p07_bollerslev_todorov_2011:chart/p_tail_sensitivity_full`



## Dataframe Manifest

| Dataframe Name                 | P tail estimates by window and cutoff                                                          |
|--------------------------------|--------------------------------------------------------------------------------------|
| Dataframe ID                   | [p_tail_sensitivity](../lsanborn0--p07_bollerslev_todorov_2011/p_tail_sensitivity.md)                                       |
| Sources                        | WRDS Daily TAQ (SPY trades), CRSP (SPY dividends)                                          |
| Providers                      | Wharton Research Data Services (WRDS)                                        |
| Provider Links                 | https://wrds-www.wharton.upenn.edu/                                   |
| Tags                           | P Side, Tail Estimates, Sensitivity, Update                                             |
| Access Types                   | University subscription                                      |
| How is data pulled?            | src/p_tail_sensitivity.py                                                   |
| Dataframe Path                 | `./_data/p_tail_sensitivity.parquet`                                                        |


**Linked Charts:**


- [lsanborn0/p07_bollerslev_todorov_2011:chart/p_tail_by_window](../../charts/lsanborn0--p07_bollerslev_todorov_2011.p_tail_by_window.md)

- [lsanborn0/p07_bollerslev_todorov_2011:chart/p_tail_sensitivity](../../charts/lsanborn0--p07_bollerslev_todorov_2011.p_tail_sensitivity.md)

- [lsanborn0/p07_bollerslev_todorov_2011:chart/p_tail_sensitivity_full](../../charts/lsanborn0--p07_bollerslev_todorov_2011.p_tail_sensitivity_full.md)



## Pipeline Manifest

| Pipeline Name                   | Tails, Fears, and Risk Premia                       |
|---------------------------------|--------------------------------------------------------|
| Pipeline ID                     | [lsanborn0/p07_bollerslev_todorov_2011](../../../index.md)              |
| Maintainer                      | Landin Sanborn, James Rosenberger, Henry Felgenhauer, Shawn You               |
| Contributors                    | Landin Sanborn, James Rosenberger, Henry Felgenhauer, Shawn You |
| Repository                     | https://github.com/lsanborn0/p07_bollerslev_todorov_2011                  |
| Pipeline Web Page               | <a href="file:///Users/jamesrosenberger/Desktop/FINM32800/p07_bollerslev_todorov_2011/docs/index.html">Pipeline Web Page</a> |
| OS Compatibility                | Windows, Linux, macOS |
| Linked Dataframes               |  [lsanborn0/p07_bollerslev_todorov_2011:bpq_sp500_rv_5min](../../dataframes/lsanborn0--p07_bollerslev_todorov_2011/bpq_sp500_rv_5min.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:crsp_spy_daily](../../dataframes/lsanborn0--p07_bollerslev_todorov_2011/crsp_spy_daily.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:fred_vix](../../dataframes/lsanborn0--p07_bollerslev_todorov_2011/fred_vix.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:jump_risk_premia](../../dataframes/lsanborn0--p07_bollerslev_todorov_2011/jump_risk_premia.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:jump_risk_premia_update](../../dataframes/lsanborn0--p07_bollerslev_todorov_2011/jump_risk_premia_update.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:jump_risk_premia_update_reestimated](../../dataframes/lsanborn0--p07_bollerslev_todorov_2011/jump_risk_premia_update_reestimated.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:monitor_history](../../dataframes/lsanborn0--p07_bollerslev_todorov_2011/monitor_history.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:optionmetrics_spx_forwards](../../dataframes/lsanborn0--p07_bollerslev_todorov_2011/optionmetrics_spx_forwards.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:optionmetrics_spx_index](../../dataframes/lsanborn0--p07_bollerslev_todorov_2011/optionmetrics_spx_index.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:optionmetrics_spx_options](../../dataframes/lsanborn0--p07_bollerslev_todorov_2011/optionmetrics_spx_options.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:optionmetrics_zero_curve](../../dataframes/lsanborn0--p07_bollerslev_todorov_2011/optionmetrics_zero_curve.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:p_daily_realized](../../dataframes/lsanborn0--p07_bollerslev_todorov_2011/p_daily_realized.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:p_daily_realized_update](../../dataframes/lsanborn0--p07_bollerslev_todorov_2011/p_daily_realized_update.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:p_increments](../../dataframes/lsanborn0--p07_bollerslev_todorov_2011/p_increments.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:p_tail_sensitivity](../../dataframes/lsanborn0--p07_bollerslev_todorov_2011/p_tail_sensitivity.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:p_tod_factor](../../dataframes/lsanborn0--p07_bollerslev_todorov_2011/p_tod_factor.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:p_tod_factor_update](../../dataframes/lsanborn0--p07_bollerslev_todorov_2011/p_tod_factor_update.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:risk_neutral_measures](../../dataframes/lsanborn0--p07_bollerslev_todorov_2011/risk_neutral_measures.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:risk_neutral_measures_update](../../dataframes/lsanborn0--p07_bollerslev_todorov_2011/risk_neutral_measures_update.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:spx_options_clean](../../dataframes/lsanborn0--p07_bollerslev_todorov_2011/spx_options_clean.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:spy_bars_5min](../../dataframes/lsanborn0--p07_bollerslev_todorov_2011/spy_bars_5min.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:table1_jump_intensities](../../dataframes/lsanborn0--p07_bollerslev_todorov_2011/table1_jump_intensities.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:table1_jump_intensities_update](../../dataframes/lsanborn0--p07_bollerslev_todorov_2011/table1_jump_intensities_update.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:table5_monte_carlo](../../dataframes/lsanborn0--p07_bollerslev_todorov_2011/table5_monte_carlo.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:table7_q_tail_parameters](../../dataframes/lsanborn0--p07_bollerslev_todorov_2011/table7_q_tail_parameters.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:taq_spy_bars_raw](../../dataframes/lsanborn0--p07_bollerslev_todorov_2011/taq_spy_bars_raw.md)<br>  |


**Build Commands:**
```
doit
```

