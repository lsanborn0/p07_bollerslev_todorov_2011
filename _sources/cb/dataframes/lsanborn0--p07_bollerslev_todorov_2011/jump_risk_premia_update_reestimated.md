# Dataframe: `lsanborn0/p07_bollerslev_todorov_2011:jump_risk_premia_update_reestimated` - Update: ERP(k) and VRP(k), parameters re-estimated


```{raw} html
<p class="cb-freshness">Data updated <time class="cb-relative-time" datetime="2026-12-06T22:23:46+00:00" title="2026-12-06 22:23 UTC">2026-12-06</time></p>
```


The robustness line of Figure 2's update: Q tails from Table 7's update (Jan 1996
- `UPDATE_END_DATE`), P tails from Sep 2003 - `UPDATE_END_DATE`, and the VAR
re-estimated on the joined P panels. `erp` and `vrp` start with the P panel (Oct
2003); `erp_options_only` and `vrp_options_only` (P part set to zero) cover the
whole span from 1996.



## DataFrame Glimpse

```text
Rows: 7463
Columns: 24
$ date                  <datetime[ns]> 1996-01-04 00:00:00, 1996-01-05 00:00:00, 1996-01-08 00:00:00, 1996-01-09 00:00:00, 1996-01-10 00:00:00
$ RT                             <f64> 3.64162993972043e-06, 6.93134928559954e-06, 1.33467050615043e-07, 3.0800857911260875e-05, 8.83310241812831e-06
$ LT                             <f64> 0.00840764600606429, 0.00869863692701435, 0.005384421655398933, 0.016211252847442976, 0.014374520295678615
$ expected_cv_avg                <f64> null, null, null, null, null
$ erp_q_left                     <f64> -0.022389452507087466, -0.0231643575637354, -0.0143386451861477, -0.04317035653575488, -0.03827916152037387
$ erp_p_left                     <f64> null, null, null, null, null
$ erp_left                       <f64> null, null, null, null, null
$ erp_q_right                    <f64> 1.3793609354768026e-05, 2.625426688862031e-05, 5.055407574055395e-07, 0.00011666616565994762, 3.3457645659534655e-05
$ erp_p_right                    <f64> null, null, null, null, null
$ erp_right                      <f64> null, null, null, null, null
$ erp                            <f64> null, null, null, null, null
$ erp_options_only               <f64> 0.0223756588977327, 0.023138103296846787, 0.0143381396453903, 0.04305369037009493, 0.038245703874714335
$ erp_ma22                       <f64> null, null, null, null, null
$ erp_options_only_ma22          <f64> null, null, null, null, null
$ vrp_q_left                     <f64> 0.005993495175207935, 0.0062009316775875, 0.00383835204165848, 0.011556393508378449, 0.010247055831791346
$ vrp_p_left                     <f64> null, null, null, null, null
$ vrp_left                       <f64> null, null, null, null, null
$ vrp_q_right                    <f64> 1.7654759515554512e-06, 3.3603443178239276e-06, 6.4705330329084e-08, 1.4932372270034162e-05, 4.282321420618878e-06
$ vrp_p_right                    <f64> null, null, null, null, null
$ vrp_right                      <f64> null, null, null, null, null
$ vrp                            <f64> null, null, null, null, null
$ vrp_options_only               <f64> -0.00599526065115949, -0.006204292021905326, -0.003838416746988808, -0.011571325880648483, -0.010251338153211964
$ vrp_ma22                       <f64> null, null, null, null, null
$ vrp_options_only_ma22          <f64> null, null, null, null, null


```



## Provenance



What this is, where it is, what made it and from what, as `index.json` records it.

| | |
|--------------------------------|--------------------------------------------------------------------------------------|
| What                           | Dataframe `lsanborn0/p07_bollerslev_todorov_2011:jump_risk_premia_update_reestimated`, of pipeline `lsanborn0/p07_bollerslev_todorov_2011`     |
| Where                          | `./_data/jump_risk_premia_update_reestimated.parquet`                                                                 |
| Content                        | `sha256:debbd420a42d9e53f8185eb4dbea1a1e02db9b02bf9fa4724161b0e2cd1c7444` · 1,375,635 bytes · 7,463 rows · 24 columns                                                               |
| Built by                       | `doit` in `lsanborn0/p07_bollerslev_todorov_2011`                                 |
| Series                         | 23 columns documented                                             |





## Dataframe Manifest

| Dataframe Name                 | Update: ERP(k) and VRP(k), parameters re-estimated                                                          |
|--------------------------------|--------------------------------------------------------------------------------------|
| Dataframe ID                   | [jump_risk_premia_update_reestimated](../lsanborn0--p07_bollerslev_todorov_2011/jump_risk_premia_update_reestimated.md)                                       |
| Sources                        | OptionMetrics IvyDB US (SPX options), WRDS Daily TAQ (SPY trades)                                          |
| Providers                      | Wharton Research Data Services (WRDS), Wharton Research Data Services (WRDS)                                        |
| Provider Links                 | https://wrds-www.wharton.upenn.edu/, https://wrds-www.wharton.upenn.edu/                                   |
| Tags                           | Update, Figure 2, Jump Risk Premia, Robustness                                             |
| Access Types                   | University subscription,University subscription                                      |
| How is data pulled?            | src/jump_risk_premia.py update                                                   |
| Data available up to (min)     | 2025-08-29 00:00:00                                                             |
| Data available up to (max)     | 2025-08-29 00:00:00                                                             |
| Dataframe Path                 | `./_data/jump_risk_premia_update_reestimated.parquet`                                                        |


**Linked Charts:**

- None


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

