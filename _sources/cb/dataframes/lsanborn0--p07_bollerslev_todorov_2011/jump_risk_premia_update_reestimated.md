# Dataframe: `lsanborn0/p07_bollerslev_todorov_2011:jump_risk_premia_update_reestimated` - Update: ERP(k) and VRP(k), parameters re-estimated


```{raw} html
<p class="cb-freshness">Data updated <time class="cb-relative-time" datetime="2026-12-07T02:39:51+00:00" title="2026-12-07 02:39 UTC">2026-12-07</time></p>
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
$ RT                             <f64> 3.6416299397181686e-06, 6.931349285599696e-06, 1.334670506149272e-07, 3.080085791124695e-05, 8.83310241812977e-06
$ LT                             <f64> 0.00840764600606422, 0.0086986369270146, 0.0053844216553988, 0.016211252847443083, 0.014374520295677868
$ expected_cv_avg                <f64> null, null, null, null, null
$ erp_q_left                     <f64> -0.022389452507087185, -0.023164357563735964, -0.014338645186147286, -0.043170356535755, -0.03827916152037173
$ erp_p_left                     <f64> null, null, null, null, null
$ erp_left                       <f64> null, null, null, null, null
$ erp_q_right                    <f64> 1.3793609354759461e-05, 2.625426688862091e-05, 5.055407574051007e-07, 0.00011666616565989488, 3.34576456595402e-05
$ erp_p_right                    <f64> null, null, null, null, null
$ erp_right                      <f64> null, null, null, null, null
$ erp                            <f64> null, null, null, null, null
$ erp_options_only               <f64> 0.022375658897732426, 0.023138103296847342, 0.01433813964538988, 0.0430536903700951, 0.0382457038747122
$ erp_ma22                       <f64> null, null, null, null, null
$ erp_options_only_ma22          <f64> null, null, null, null, null
$ vrp_q_left                     <f64> 0.00599349517520797, 0.006200931677587767, 0.00383835204165844, 0.0115563935083787, 0.010247055831790966
$ vrp_p_left                     <f64> null, null, null, null, null
$ vrp_left                       <f64> null, null, null, null, null
$ vrp_q_right                    <f64> 1.7654759515543534e-06, 3.3603443178240017e-06, 6.47053303290278e-08, 1.49323722700274e-05, 4.282321420619582e-06
$ vrp_p_right                    <f64> null, null, null, null, null
$ vrp_right                      <f64> null, null, null, null, null
$ vrp                            <f64> null, null, null, null, null
$ vrp_options_only               <f64> -0.005995260651159526, -0.00620429202190559, -0.003838416746988769, -0.011571325880648726, -0.010251338153211585
$ vrp_ma22                       <f64> null, null, null, null, null
$ vrp_options_only_ma22          <f64> null, null, null, null, null


```



## Provenance



What this is, where it is, what made it and from what, as `index.json` records it.

| | |
|--------------------------------|--------------------------------------------------------------------------------------|
| What                           | Dataframe `lsanborn0/p07_bollerslev_todorov_2011:jump_risk_premia_update_reestimated`, of pipeline `lsanborn0/p07_bollerslev_todorov_2011`     |
| Where                          | `./_data/jump_risk_premia_update_reestimated.parquet`                                                                 |
| Content                        | `sha256:735e51b581a6bdd7a3836b726feb9ac8461747b2ccb895bc893946c4aacbbe73` · 1,375,635 bytes · 7,463 rows · 24 columns                                                               |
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
| Pipeline Web Page               | <a href="file:///Users/jamesrosenberger/Desktop/FINM32800/p07_bollerslev_todorov_2011/docs/index.html">Pipeline Web Page</a> |
| OS Compatibility                | Windows, Linux, macOS |
| Linked Dataframes               |  [lsanborn0/p07_bollerslev_todorov_2011:bpq_sp500_rv_5min](../../dataframes/lsanborn0--p07_bollerslev_todorov_2011/bpq_sp500_rv_5min.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:crsp_spy_daily](../../dataframes/lsanborn0--p07_bollerslev_todorov_2011/crsp_spy_daily.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:fred_vix](../../dataframes/lsanborn0--p07_bollerslev_todorov_2011/fred_vix.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:jump_risk_premia](../../dataframes/lsanborn0--p07_bollerslev_todorov_2011/jump_risk_premia.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:jump_risk_premia_update](../../dataframes/lsanborn0--p07_bollerslev_todorov_2011/jump_risk_premia_update.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:jump_risk_premia_update_reestimated](../../dataframes/lsanborn0--p07_bollerslev_todorov_2011/jump_risk_premia_update_reestimated.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:monitor_history](../../dataframes/lsanborn0--p07_bollerslev_todorov_2011/monitor_history.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:optionmetrics_spx_forwards](../../dataframes/lsanborn0--p07_bollerslev_todorov_2011/optionmetrics_spx_forwards.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:optionmetrics_spx_index](../../dataframes/lsanborn0--p07_bollerslev_todorov_2011/optionmetrics_spx_index.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:optionmetrics_spx_options](../../dataframes/lsanborn0--p07_bollerslev_todorov_2011/optionmetrics_spx_options.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:optionmetrics_zero_curve](../../dataframes/lsanborn0--p07_bollerslev_todorov_2011/optionmetrics_zero_curve.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:p_daily_realized](../../dataframes/lsanborn0--p07_bollerslev_todorov_2011/p_daily_realized.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:p_daily_realized_update](../../dataframes/lsanborn0--p07_bollerslev_todorov_2011/p_daily_realized_update.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:p_increments](../../dataframes/lsanborn0--p07_bollerslev_todorov_2011/p_increments.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:p_tail_sensitivity](../../dataframes/lsanborn0--p07_bollerslev_todorov_2011/p_tail_sensitivity.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:p_tod_factor](../../dataframes/lsanborn0--p07_bollerslev_todorov_2011/p_tod_factor.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:p_tod_factor_update](../../dataframes/lsanborn0--p07_bollerslev_todorov_2011/p_tod_factor_update.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:risk_neutral_measures](../../dataframes/lsanborn0--p07_bollerslev_todorov_2011/risk_neutral_measures.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:risk_neutral_measures_update](../../dataframes/lsanborn0--p07_bollerslev_todorov_2011/risk_neutral_measures_update.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:spx_options_clean](../../dataframes/lsanborn0--p07_bollerslev_todorov_2011/spx_options_clean.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:spy_bars_5min](../../dataframes/lsanborn0--p07_bollerslev_todorov_2011/spy_bars_5min.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:table1_jump_intensities](../../dataframes/lsanborn0--p07_bollerslev_todorov_2011/table1_jump_intensities.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:table1_jump_intensities_update](../../dataframes/lsanborn0--p07_bollerslev_todorov_2011/table1_jump_intensities_update.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:table5_monte_carlo](../../dataframes/lsanborn0--p07_bollerslev_todorov_2011/table5_monte_carlo.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:table7_q_tail_parameters](../../dataframes/lsanborn0--p07_bollerslev_todorov_2011/table7_q_tail_parameters.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:taq_spy_bars_raw](../../dataframes/lsanborn0--p07_bollerslev_todorov_2011/taq_spy_bars_raw.md)<br>  |


**Build Commands:**
```
doit
```

