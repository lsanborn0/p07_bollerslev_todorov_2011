# Dataframe: `lsanborn0/p07_bollerslev_todorov_2011:table7_q_tail_parameters` - Table 7: risk-neutral tail parameters


```{raw} html
<p class="cb-freshness">Data updated <time class="cb-relative-time" datetime="2026-12-06T22:24:12+00:00" title="2026-12-06 22:24 UTC">2026-12-06</time></p>
```


One row per tail (`side`) and `parameter` (`xi`, `sigma`, `rate`): our
`estimate` and `std_error`, and the paper's `paper_estimate` and
`paper_std_error`. Estimated on January 1996 - June 2007.



## DataFrame Glimpse

```text
Rows: 6
Columns: 6
$ side            <str> 'left', 'left', 'left', 'right', 'right'
$ parameter       <str> 'xi', 'sigma', 'rate', 'xi', 'sigma'
$ estimate        <f64> 0.2787331429398463, 0.048510779541047, 1.0446041281796594, 0.0913735709994595, 0.0236530048943013
$ std_error       <f64> 0.0246269785469889, 0.0024140688814743, 0.0884890602032179, 0.0193071611923605, 0.0012783632298531
$ paper_estimate  <f64> 0.2581, 0.0497, 0.9888, 0.0793, 0.0238
$ paper_std_error <f64> 0.02816, 0.0021, 0.0525, 0.0147, 0.001


```



## Provenance



What this is, where it is, what made it and from what, as `index.json` records it.

| | |
|--------------------------------|--------------------------------------------------------------------------------------|
| What                           | Dataframe `lsanborn0/p07_bollerslev_todorov_2011:table7_q_tail_parameters`, of pipeline `lsanborn0/p07_bollerslev_todorov_2011`     |
| Where                          | `./_data/table7_q_tail_parameters.parquet`                                                                 |
| Content                        | `sha256:32cb4accab425ceb93891579f93af6c9a4b1106f21470dcb1824e731164cde6d` · 4,219 bytes · 6 rows · 6 columns                                                               |
| Built by                       | `doit` in `lsanborn0/p07_bollerslev_todorov_2011`                                 |
| Series                         | 6 columns documented                                             |



**Used by:** `lsanborn0/p07_bollerslev_todorov_2011:chart/table7_q_tail_parameters`



## Dataframe Manifest

| Dataframe Name                 | Table 7: risk-neutral tail parameters                                                          |
|--------------------------------|--------------------------------------------------------------------------------------|
| Dataframe ID                   | [table7_q_tail_parameters](../lsanborn0--p07_bollerslev_todorov_2011/table7_q_tail_parameters.md)                                       |
| Sources                        | OptionMetrics IvyDB US (SPX options)                                          |
| Providers                      | Wharton Research Data Services (WRDS)                                        |
| Provider Links                 | https://wrds-www.wharton.upenn.edu/                                   |
| Tags                           | Table 7, Q Side, Replication                                             |
| Access Types                   | University subscription                                      |
| How is data pulled?            | src/estimate_q_tails.py (GMM); src/table_pages.py writes this file                                                   |
| Dataframe Path                 | `./_data/table7_q_tail_parameters.parquet`                                                        |


**Linked Charts:**


- [lsanborn0/p07_bollerslev_todorov_2011:chart/table7_q_tail_parameters](../../charts/lsanborn0--p07_bollerslev_todorov_2011.table7_q_tail_parameters.md)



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

