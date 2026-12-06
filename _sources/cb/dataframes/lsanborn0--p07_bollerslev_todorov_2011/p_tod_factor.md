# Dataframe: `lsanborn0/p07_bollerslev_todorov_2011:p_tod_factor` - P panel: time-of-day factor


```{raw} html
<p class="cb-freshness">Data updated <time class="cb-relative-time" datetime="2026-12-06T22:22:45+00:00" title="2026-12-06 22:22 UTC">2026-12-06</time></p>
```


TOD_i (eq. A10): the average truncated squared return in increment i relative to
the average increment, so the 80 values average 1. Estimated on the full trading
days of the P estimation window (`P_ESTIMATION_START_DATE` to
`P_ESTIMATION_END_DATE` in settings.py).

- `bar`: 1-80.
- `time_et`, `time_cst`: end of the increment in ET and in CST (the paper's axis).
- `tod`: the factor.

We truncate both sums of (A10); the printed denominator has no truncation
indicator and an undefined limit M (see the README's deviations section).



## DataFrame Glimpse

```text
Rows: 80
Columns: 4
$ bar      <i64> 1, 2, 3, 4, 5
$ time_et  <str> '09:40', '09:45', '09:50', '09:55', '10:00'
$ time_cst <str> '08:40', '08:45', '08:50', '08:55', '09:00'
$ tod      <f64> 1.4419974936613682, 1.47550596744472, 1.3589324111015488, 1.3412089267200231, 1.2155011202962123


```



## Provenance



What this is, where it is, what made it and from what, as `index.json` records it.

| | |
|--------------------------------|--------------------------------------------------------------------------------------|
| What                           | Dataframe `lsanborn0/p07_bollerslev_todorov_2011:p_tod_factor`, of pipeline `lsanborn0/p07_bollerslev_todorov_2011`     |
| Where                          | `./_data/p_panel/tod_factor.parquet`                                                                 |
| Content                        | `sha256:d3677dd8b6c2452a4146a923bf6a3e81657a0389476bb3e0f0016bc7cebedd7c` · 4,689 bytes · 80 rows · 4 columns                                                               |
| Built by                       | `doit` in `lsanborn0/p07_bollerslev_todorov_2011`                                 |
| Series                         | 4 columns documented                                             |



**Used by:** `lsanborn0/p07_bollerslev_todorov_2011:chart/figure6_time_of_day`



## Dataframe Manifest

| Dataframe Name                 | P panel: time-of-day factor                                                          |
|--------------------------------|--------------------------------------------------------------------------------------|
| Dataframe ID                   | [p_tod_factor](../lsanborn0--p07_bollerslev_todorov_2011/p_tod_factor.md)                                       |
| Sources                        | WRDS Daily TAQ (SPY trades)                                          |
| Providers                      | Wharton Research Data Services (WRDS)                                        |
| Provider Links                 | https://wrds-www.wharton.upenn.edu/                                   |
| Tags                           | P Side, Intraday Pattern, Figure 6                                             |
| Access Types                   | University subscription                                      |
| How is data pulled?            | src/realized_measures.py                                                   |
| Dataframe Path                 | `./_data/p_panel/tod_factor.parquet`                                                        |


**Linked Charts:**


- [lsanborn0/p07_bollerslev_todorov_2011:chart/figure6_time_of_day](../../charts/lsanborn0--p07_bollerslev_todorov_2011.figure6_time_of_day.md)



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

