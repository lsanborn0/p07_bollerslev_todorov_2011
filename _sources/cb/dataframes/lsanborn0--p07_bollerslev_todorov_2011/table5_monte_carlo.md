# Dataframe: `lsanborn0/p07_bollerslev_todorov_2011:table5_monte_carlo` - Table 5: Monte Carlo check of the tail measures


```{raw} html
<p class="cb-freshness">Data updated <time class="cb-relative-time" datetime="2026-12-07T02:37:32+00:00" title="2026-12-07 02:37 UTC">2026-12-07</time></p>
```


One row per `model` (A-D): `lt_true`, `lt_median`, `lt_mad`, `rt_true`,
`rt_median`, `rt_mad`, and the paper's values with a `paper_` prefix. The MAD of
Model A is empty: its variance is constant, so every day's estimate is the same.



## DataFrame Glimpse

```text
Rows: 4
Columns: 13
$ model           <str> 'A', 'B', 'C', 'D'
$ lt_true         <f64> 0.048419, 0.041749, 0.040616, 0.03799
$ lt_median       <f64> 0.049598, 0.04508, 0.043586, 0.042206
$ lt_mad          <f64> null, 0.007085, 0.006837, 0.006837
$ rt_true         <f64> 0.020077, 0.017311, 0.011158, 0.010041
$ rt_median       <f64> 0.023806, 0.021298, 0.01394, 0.014616
$ rt_mad          <f64> null, 0.003924, 0.002692, 0.003138
$ paper_lt_true   <f64> 0.0484, 0.0418, 0.0407, 0.038
$ paper_lt_median <f64> 0.0496, 0.0437, 0.0406, 0.0408
$ paper_lt_mad    <f64> null, 0.0072, 0.0056, 0.007
$ paper_rt_true   <f64> 0.0201, 0.0173, 0.0112, 0.0101
$ paper_rt_median <f64> 0.0238, 0.0205, 0.0128, 0.0139
$ paper_rt_mad    <f64> null, 0.0039, 0.0021, 0.0032


```



## Provenance



What this is, where it is, what made it and from what, as `index.json` records it.

| | |
|--------------------------------|--------------------------------------------------------------------------------------|
| What                           | Dataframe `lsanborn0/p07_bollerslev_todorov_2011:table5_monte_carlo`, of pipeline `lsanborn0/p07_bollerslev_todorov_2011`     |
| Where                          | `./_data/table5_monte_carlo.parquet`                                                                 |
| Content                        | `sha256:37ff214c4ab3092ac2a5749380d99f4294a1a05a7323f99bd191a36d14184d1d` · 8,419 bytes · 4 rows · 13 columns                                                               |
| Built by                       | `doit` in `lsanborn0/p07_bollerslev_todorov_2011`                                 |
| Series                         | 13 columns documented                                             |



**Used by:** `lsanborn0/p07_bollerslev_todorov_2011:chart/table5_monte_carlo`



## Dataframe Manifest

| Dataframe Name                 | Table 5: Monte Carlo check of the tail measures                                                          |
|--------------------------------|--------------------------------------------------------------------------------------|
| Dataframe ID                   | [table5_monte_carlo](../lsanborn0--p07_bollerslev_todorov_2011/table5_monte_carlo.md)                                       |
| Sources                        | Simulation (no market data)                                          |
| Providers                      | This project (src/table5_monte_carlo.py)                                        |
| Provider Links                 | https://github.com/lsanborn0/p07_bollerslev_todorov_2011                                   |
| Tags                           | Table 5, Simulation, Replication                                             |
| Access Types                   | Public                                      |
| How is data pulled?            | src/table5_monte_carlo.py (simulation); src/table_pages.py writes this file                                                   |
| Dataframe Path                 | `./_data/table5_monte_carlo.parquet`                                                        |


**Linked Charts:**


- [lsanborn0/p07_bollerslev_todorov_2011:chart/table5_monte_carlo](../../charts/lsanborn0--p07_bollerslev_todorov_2011.table5_monte_carlo.md)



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

