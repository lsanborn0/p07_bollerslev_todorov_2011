---
date: "2026-12-06 16:41:27"
tags: "OptionMetrics IvyDB US (SPX options), WRDS Daily TAQ (SPY trades)"
category: "Table 1, Jump Intensities, Replication"
---

# Chart: Table 1: mean jump intensities
Yearly intensity of large jumps under Q and P against jump size, ours and the paper's (log scale)


```{raw} html
<p class="cb-freshness">Chart updated <time class="cb-relative-time" datetime="2026-12-06T22:41:27+00:00" title="2026-12-06 22:41 UTC">2026-12-06</time> · Data updated <time class="cb-relative-time" datetime="2026-12-06T22:41:27+00:00" title="2026-12-06 22:41 UTC">2026-12-06</time></p>
```


## Chart
```{raw} html
<iframe src="../../_static/lsanborn0--p07_bollerslev_todorov_2011/table1_jump_intensities.html" height="500px" width="100%"></iframe>

<p style="text-align: center;">Sources: OptionMetrics IvyDB US (SPX options), WRDS Daily TAQ (SPY trades)</p>
```
[Full Screen Chart](../download_chart/lsanborn0--p07_bollerslev_todorov_2011/table1_jump_intensities.html)




Under Q our intensities are 4.6-14% above the paper's, within 1.1 of its
standard errors. Under P they are far below it: our 2003-2008 P tails are thin
(README, deviation 26).




## Provenance



What this is, where it is, what made it and from what, as `index.json` records it.

| | |
|--------------------------------|--------------------------------------------------------------------------------------|
| What                           | Chart `lsanborn0/p07_bollerslev_todorov_2011:chart/table1_jump_intensities`, of pipeline `lsanborn0/p07_bollerslev_todorov_2011`     |
| Where                          | `./_output/table1_jump_intensities.html`                                                                 |
| Content                        | `sha256:744f272b405b1b3f0a50ca3614e8027299565296a7929955908bf3330e407fc9` · 4,828,348 bytes                                                               |
| Built by                       | `doit` in `lsanborn0/p07_bollerslev_todorov_2011`                                 |


**Made from:**

- `lsanborn0/p07_bollerslev_todorov_2011:table1_jump_intensities`: now at `sha256:47b2275f9529…`





## Chart Specs

| Chart Name             | Table 1: mean jump intensities                                                   |
|------------------------|------------------------------------------------------------|
| Chart ID               | table1_jump_intensities                                               |
| Tags                   | Table 1, Jump Intensities, Replication                                      |
| Data Frequency         | One estimate per measure (Q, P), side and jump size                                              |
| Observation Period     | Q: Jan 1996 - Jun 2007; P: Sep 2003 - Dec 2008                                     |
| Lag in Data Release    | None: rebuilt from the pulled data by doit                                            |
| Data Release Timing    | Not applicable (historical replication)                                         |
| Units                  | Jumps per year                                                  |
| HTML Chart             | [HTML](../download_chart/lsanborn0--p07_bollerslev_todorov_2011/table1_jump_intensities.html)    |


## Dataframe Manifest

| Dataframe Name                 | Table 1: mean jump intensities                                                          |
|--------------------------------|--------------------------------------------------------------------------------------|
| Dataframe ID                   | [table1_jump_intensities](../dataframes/lsanborn0--p07_bollerslev_todorov_2011/table1_jump_intensities.md)                                       |
| Sources                        | OptionMetrics IvyDB US (SPX options), WRDS Daily TAQ (SPY trades)                                          |
| Providers                      | Wharton Research Data Services (WRDS), Wharton Research Data Services (WRDS)                                        |
| Provider Links                 | https://wrds-www.wharton.upenn.edu/, https://wrds-www.wharton.upenn.edu/                                   |
| Tags                           | Table 1, Jump Intensities, P And Q                                             |
| Access Types                   | University subscription,University subscription                                      |
| How is data pulled?            | src/jump_intensities.py (from Table 7's fit and _data/p_tail_fit.parquet)                                                   |
| Dataframe Path                 | `./_data/table1_jump_intensities.parquet`                                                        |


**Linked Charts:**


- [lsanborn0/p07_bollerslev_todorov_2011:chart/table1_jump_intensities](../charts/lsanborn0--p07_bollerslev_todorov_2011.table1_jump_intensities.md)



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
