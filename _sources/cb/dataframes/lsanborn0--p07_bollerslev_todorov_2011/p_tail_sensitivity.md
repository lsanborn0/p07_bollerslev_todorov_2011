# Dataframe: `lsanborn0/p07_bollerslev_todorov_2011:p_tail_sensitivity` - P tail estimates by window and cutoff


```{raw} html
<p class="cb-freshness">Data updated <time class="cb-relative-time" datetime="2026-12-06T22:25:03+00:00" title="2026-12-06 22:25 UTC">2026-12-06</time></p>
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
$ se_xi_left                  <f64> 0.05911559700924324, 0.2147761821761498, 0.06598310755560015, 0.1699917015141282, 0.0760659765105323
$ sigma_left                  <f64> 0.0019120088373281955, 0.0018414560673640481, 0.0019153251274673692, 0.0039157409587823435, 0.002160489494637741
$ a_left                      <f64> -0.40948930656844984, 0.0799624285492391, -0.349504781287467, 0.03065054312941335, -0.22229270128447
$ b_left                      <f64> 0.956723066261232, 0.02929241195875329, 0.6622479618744634, 0.030061011458671155, 0.4013567091209196
$ rate_left                   <f64> 198.91529218876985, 29.400262893413384, 121.04432560621547, 17.216370162809643, 70.7195512841565
$ intensity_left_10           <f64> 2.6477337492819366e-06, 0.0344387086450989, 1.977685816642711e-05, 1.7538896808958228e-05, 6.52909198225256e-06
$ xi_right                    <f64> 0.16668715847112173, 0.308228808713633, 0.16789905060121177, 0.14013556576279074, 0.19660065390962833
$ se_xi_right                 <f64> 0.06515724640921555, 0.16016454671846614, 0.05859902213323454, 0.1826137721209423, 0.06851547412194295
$ sigma_right                 <f64> 0.00202179154776817, 0.002798622266007153, 0.00217287424299407, 0.003994320875507087, 0.0022403974083648414
$ a_right                     <f64> -0.3714720506749778, 0.0812272022696481, -0.3025966261423122, 0.0306464225452325, -0.2427820109431525
$ b_right                     <f64> 0.909607801879736, 0.056801994865356135, 0.624813212585599, 0.05690564328020072, 0.4411942454298476
$ rate_right                  <f64> 193.61794752329, 38.4057488247292, 121.04432560621544, 25.692121627577464, 78.13583381582836
$ intensity_right_10          <f64> 0.00038653205864592186, 0.013624305865587345, 0.0003950031623938502, 0.0007346123321391894, 0.000953441461232549


```



## Provenance



What this is, where it is, what made it and from what, as `index.json` records it.

| | |
|--------------------------------|--------------------------------------------------------------------------------------|
| What                           | Dataframe `lsanborn0/p07_bollerslev_todorov_2011:p_tail_sensitivity`, of pipeline `lsanborn0/p07_bollerslev_todorov_2011`     |
| Where                          | `./_data/p_tail_sensitivity.parquet`                                                                 |
| Content                        | `sha256:07264806e897f106be406ce7e78450a2704920b022b087e2947c66562609b9e2` · 26,873 bytes · 132 rows · 22 columns                                                               |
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
| OS Compatibility                | Windows, Linux, macOS |
| Linked Dataframes               |  [lsanborn0/p07_bollerslev_todorov_2011:jump_risk_premia](../../dataframes/lsanborn0--p07_bollerslev_todorov_2011/jump_risk_premia.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:jump_risk_premia_update](../../dataframes/lsanborn0--p07_bollerslev_todorov_2011/jump_risk_premia_update.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:jump_risk_premia_update_reestimated](../../dataframes/lsanborn0--p07_bollerslev_todorov_2011/jump_risk_premia_update_reestimated.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:p_daily_realized](../../dataframes/lsanborn0--p07_bollerslev_todorov_2011/p_daily_realized.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:p_daily_realized_update](../../dataframes/lsanborn0--p07_bollerslev_todorov_2011/p_daily_realized_update.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:p_increments](../../dataframes/lsanborn0--p07_bollerslev_todorov_2011/p_increments.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:p_tail_sensitivity](../../dataframes/lsanborn0--p07_bollerslev_todorov_2011/p_tail_sensitivity.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:p_tod_factor](../../dataframes/lsanborn0--p07_bollerslev_todorov_2011/p_tod_factor.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:p_tod_factor_update](../../dataframes/lsanborn0--p07_bollerslev_todorov_2011/p_tod_factor_update.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:risk_neutral_measures](../../dataframes/lsanborn0--p07_bollerslev_todorov_2011/risk_neutral_measures.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:risk_neutral_measures_update](../../dataframes/lsanborn0--p07_bollerslev_todorov_2011/risk_neutral_measures_update.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:table1_jump_intensities](../../dataframes/lsanborn0--p07_bollerslev_todorov_2011/table1_jump_intensities.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:table1_jump_intensities_update](../../dataframes/lsanborn0--p07_bollerslev_todorov_2011/table1_jump_intensities_update.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:table5_monte_carlo](../../dataframes/lsanborn0--p07_bollerslev_todorov_2011/table5_monte_carlo.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:table7_q_tail_parameters](../../dataframes/lsanborn0--p07_bollerslev_todorov_2011/table7_q_tail_parameters.md)<br>  |


**Build Commands:**
```
doit
```

