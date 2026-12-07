---
date: "2026-12-06 16:56:13"
tags: "OptionMetrics IvyDB US (SPX options), WRDS Daily TAQ (SPY trades)"
category: "Update, Figure 2, Jump Risk Premia"
---

# Chart: Update: Figure 2 through 2025
22-day averages of ERP(k) and VRP(k), parameters fixed at the replication's (solid) and re-estimated through UPDATE_END_DATE (dashed)


```{raw} html
<p class="cb-freshness">Chart updated <time class="cb-relative-time" datetime="2026-12-06T22:56:13+00:00" title="2026-12-06 22:56 UTC">2026-12-06</time> · Data updated <time class="cb-relative-time" datetime="2026-12-06T22:43:50+00:00" title="2026-12-06 22:43 UTC">2026-12-06</time></p>
```


## Chart
```{raw} html
<iframe src="../../_static/lsanborn0--p07_bollerslev_todorov_2011/figure2_update.html" height="500px" width="100%"></iframe>

<p style="text-align: center;">Sources: OptionMetrics IvyDB US (SPX options), WRDS Daily TAQ (SPY trades)</p>
```
[Full Screen Chart](../download_chart/lsanborn0--p07_bollerslev_todorov_2011/figure2_update.html)




The solid line keeps every parameter at the replication's estimate, so after
2008 it is out of sample, as the paper's own premia were. The dashed line
re-estimates the Q tails, P tails and VAR on all the data through
`UPDATE_END_DATE`; the two lines nearly coincide after 2008. Means and shares
are in `_output/update_summary.csv`.




## Provenance



What this is, where it is, what made it and from what, as `index.json` records it.

| | |
|--------------------------------|--------------------------------------------------------------------------------------|
| What                           | Chart `lsanborn0/p07_bollerslev_todorov_2011:chart/figure2_update`, of pipeline `lsanborn0/p07_bollerslev_todorov_2011`     |
| Where                          | `./_output/figure2_update.html`                                                                 |
| Content                        | `sha256:1e07fb222294133614586acfb830f63c256c88e6e788f8eaca77405fb48663c8` · 5,806,176 bytes                                                               |
| Built by                       | `doit` in `lsanborn0/p07_bollerslev_todorov_2011`                                 |


**Made from:**

- `lsanborn0/p07_bollerslev_todorov_2011:jump_risk_premia_update`: now at `sha256:24dd2fc09f17…`





## Chart Specs

| Chart Name             | Update: Figure 2 through 2025                                                   |
|------------------------|------------------------------------------------------------|
| Chart ID               | figure2_update                                               |
| Tags                   | Update, Figure 2, Jump Risk Premia                                      |
| Data Frequency         | Daily (22-day moving averages)                                              |
| Observation Period     | Nov 2003 - UPDATE_END_DATE (re-estimated line from Jan 1996)                                     |
| Lag in Data Release    | None: rebuilt from the pulled data by doit update                                            |
| Data Release Timing    | Not applicable (historical update)                                         |
| Units                  | ERP: annualized percent; VRP: variance units                                                  |
| Data Series            | Parameters fixed at the replication's, Re-estimated through UPDATE_END_DATE                                            |
| HTML Chart             | [HTML](../download_chart/lsanborn0--p07_bollerslev_todorov_2011/figure2_update.html)    |


## Dataframe Manifest

| Dataframe Name                 | Update: ERP(k) and VRP(k), parameters fixed                                                          |
|--------------------------------|--------------------------------------------------------------------------------------|
| Dataframe ID                   | [jump_risk_premia_update](../dataframes/lsanborn0--p07_bollerslev_todorov_2011/jump_risk_premia_update.md)                                       |
| Sources                        | OptionMetrics IvyDB US (SPX options), WRDS Daily TAQ (SPY trades)                                          |
| Providers                      | Wharton Research Data Services (WRDS), Wharton Research Data Services (WRDS)                                        |
| Provider Links                 | https://wrds-www.wharton.upenn.edu/, https://wrds-www.wharton.upenn.edu/                                   |
| Tags                           | Update, Figure 2, Jump Risk Premia                                             |
| Access Types                   | University subscription,University subscription                                      |
| How is data pulled?            | src/jump_risk_premia.py update                                                   |
| Dataframe Path                 | `./_data/jump_risk_premia_update.parquet`                                                        |


**Linked Charts:**


- [lsanborn0/p07_bollerslev_todorov_2011:chart/figure2_update](../charts/lsanborn0--p07_bollerslev_todorov_2011.figure2_update.md)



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
