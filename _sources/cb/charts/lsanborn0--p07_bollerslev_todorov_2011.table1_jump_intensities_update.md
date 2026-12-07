---
date: "2026-12-06 16:43:44"
tags: "OptionMetrics IvyDB US (SPX options), WRDS Daily TAQ (SPY trades)"
category: "Update, Table 1, Jump Intensities"
---

# Chart: Update: Table 1 re-estimated
Yearly intensity of large jumps under Q and P, tails re-estimated through UPDATE_END_DATE, against the paper's (log scale)


```{raw} html
<p class="cb-freshness">Chart updated <time class="cb-relative-time" datetime="2026-12-06T22:43:44+00:00" title="2026-12-06 22:43 UTC">2026-12-06</time> · Data updated <time class="cb-relative-time" datetime="2026-12-06T22:43:43+00:00" title="2026-12-06 22:43 UTC">2026-12-06</time></p>
```


## Chart
```{raw} html
<iframe src="../../_static/lsanborn0--p07_bollerslev_todorov_2011/table1_jump_intensities_update.html" height="500px" width="100%"></iframe>

<p style="text-align: center;">Sources: OptionMetrics IvyDB US (SPX options), WRDS Daily TAQ (SPY trades)</p>
```
[Full Screen Chart](../download_chart/lsanborn0--p07_bollerslev_todorov_2011/table1_jump_intensities_update.html)




Risk-neutral intensities of falls stay far above the physical ones at every
jump size, as in the paper. `_output/table1_update.tex` sets the paper, the
replication and the update side by side with standard errors.




## Provenance



What this is, where it is, what made it and from what, as `index.json` records it.

| | |
|--------------------------------|--------------------------------------------------------------------------------------|
| What                           | Chart `lsanborn0/p07_bollerslev_todorov_2011:chart/table1_jump_intensities_update`, of pipeline `lsanborn0/p07_bollerslev_todorov_2011`     |
| Where                          | `./_output/table1_jump_intensities_update.html`                                                                 |
| Content                        | `sha256:8abd091961930f951013635911f71ae9b5285713b641d65d31b90c834705fd74` · 4,828,348 bytes                                                               |
| Built by                       | `doit` in `lsanborn0/p07_bollerslev_todorov_2011`                                 |


**Made from:**

- `lsanborn0/p07_bollerslev_todorov_2011:table1_jump_intensities_update`: now at `sha256:3b67bd95fed3…`





## Chart Specs

| Chart Name             | Update: Table 1 re-estimated                                                   |
|------------------------|------------------------------------------------------------|
| Chart ID               | table1_jump_intensities_update                                               |
| Tags                   | Update, Table 1, Jump Intensities                                      |
| Data Frequency         | One estimate per measure (Q, P), side and jump size                                              |
| Observation Period     | Q: Jan 1996 - UPDATE_END_DATE; P: Sep 2003 - UPDATE_END_DATE                                     |
| Lag in Data Release    | None: rebuilt from the pulled data by doit update                                            |
| Data Release Timing    | Not applicable (historical update)                                         |
| Units                  | Jumps per year                                                  |
| HTML Chart             | [HTML](../download_chart/lsanborn0--p07_bollerslev_todorov_2011/table1_jump_intensities_update.html)    |


## Dataframe Manifest

| Dataframe Name                 | Update: Table 1 re-estimated                                                          |
|--------------------------------|--------------------------------------------------------------------------------------|
| Dataframe ID                   | [table1_jump_intensities_update](../dataframes/lsanborn0--p07_bollerslev_todorov_2011/table1_jump_intensities_update.md)                                       |
| Sources                        | OptionMetrics IvyDB US (SPX options), WRDS Daily TAQ (SPY trades)                                          |
| Providers                      | Wharton Research Data Services (WRDS), Wharton Research Data Services (WRDS)                                        |
| Provider Links                 | https://wrds-www.wharton.upenn.edu/, https://wrds-www.wharton.upenn.edu/                                   |
| Tags                           | Update, Table 1, Jump Intensities                                             |
| Access Types                   | University subscription,University subscription                                      |
| How is data pulled?            | src/jump_intensities.py update                                                   |
| Dataframe Path                 | `./_data/table1_jump_intensities_update.parquet`                                                        |


**Linked Charts:**


- [lsanborn0/p07_bollerslev_todorov_2011:chart/table1_jump_intensities_update](../charts/lsanborn0--p07_bollerslev_todorov_2011.table1_jump_intensities_update.md)



## Pipeline Manifest

| Pipeline Name                   | Tails, Fears, and Risk Premia                       |
|---------------------------------|--------------------------------------------------------|
| Pipeline ID                     | [lsanborn0/p07_bollerslev_todorov_2011](../../index.md)              |
| Maintainer                      | Landin Sanborn, James Rosenberger, Henry Felgenhauer, Shawn You               |
| Contributors                    | Landin Sanborn, James Rosenberger, Henry Felgenhauer, Shawn You |
| Repository                     | https://github.com/lsanborn0/p07_bollerslev_todorov_2011                  |
| Pipeline Web Page               | <a href="file:///Users/jamesrosenberger/Desktop/FINM32800/p07_bollerslev_todorov_2011/docs/index.html">Pipeline Web Page</a> |
| OS Compatibility                | Windows, Linux, macOS |
| Linked Dataframes               |  [lsanborn0/p07_bollerslev_todorov_2011:jump_risk_premia](../dataframes/lsanborn0--p07_bollerslev_todorov_2011/jump_risk_premia.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:jump_risk_premia_update](../dataframes/lsanborn0--p07_bollerslev_todorov_2011/jump_risk_premia_update.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:jump_risk_premia_update_reestimated](../dataframes/lsanborn0--p07_bollerslev_todorov_2011/jump_risk_premia_update_reestimated.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:monitor_history](../dataframes/lsanborn0--p07_bollerslev_todorov_2011/monitor_history.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:p_daily_realized](../dataframes/lsanborn0--p07_bollerslev_todorov_2011/p_daily_realized.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:p_daily_realized_update](../dataframes/lsanborn0--p07_bollerslev_todorov_2011/p_daily_realized_update.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:p_increments](../dataframes/lsanborn0--p07_bollerslev_todorov_2011/p_increments.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:p_tail_sensitivity](../dataframes/lsanborn0--p07_bollerslev_todorov_2011/p_tail_sensitivity.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:p_tod_factor](../dataframes/lsanborn0--p07_bollerslev_todorov_2011/p_tod_factor.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:p_tod_factor_update](../dataframes/lsanborn0--p07_bollerslev_todorov_2011/p_tod_factor_update.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:risk_neutral_measures](../dataframes/lsanborn0--p07_bollerslev_todorov_2011/risk_neutral_measures.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:risk_neutral_measures_update](../dataframes/lsanborn0--p07_bollerslev_todorov_2011/risk_neutral_measures_update.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:table1_jump_intensities](../dataframes/lsanborn0--p07_bollerslev_todorov_2011/table1_jump_intensities.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:table1_jump_intensities_update](../dataframes/lsanborn0--p07_bollerslev_todorov_2011/table1_jump_intensities_update.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:table5_monte_carlo](../dataframes/lsanborn0--p07_bollerslev_todorov_2011/table5_monte_carlo.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:table7_q_tail_parameters](../dataframes/lsanborn0--p07_bollerslev_todorov_2011/table7_q_tail_parameters.md)<br>  |


**Build Commands:**
```
doit
```
