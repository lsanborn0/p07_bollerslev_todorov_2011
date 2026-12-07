---
date: "2026-12-06 16:41:22"
tags: "Simulation (no market data)"
category: "Q Side, Table 5, Simulation, Replication"
---

# Chart: Table 5: Monte Carlo check of the tail measures
How far the option-based tail measures LT^Q and RT^Q are from the true jump tails in four simulated models, ours next to the paper's


```{raw} html
<p class="cb-freshness">Chart updated <time class="cb-relative-time" datetime="2026-12-06T22:41:22+00:00" title="2026-12-06 22:41 UTC">2026-12-06</time> · Data updated <time class="cb-relative-time" datetime="2026-12-06T22:41:22+00:00" title="2026-12-06 22:41 UTC">2026-12-06</time></p>
```


## Chart
```{raw} html
<iframe src="../../_static/lsanborn0--p07_bollerslev_todorov_2011/table5_monte_carlo.html" height="500px" width="100%"></iframe>

<p style="text-align: center;">Sources: Simulation (no market data)</p>
```
[Full Screen Chart](../download_chart/lsanborn0--p07_bollerslev_todorov_2011/table5_monte_carlo.html)




Real options have a few weeks to expiry, so part of their value comes from
ordinary volatility rather than jumps, and the option-based tail measures
overstate the true jump tails. The paper (Section VI.C) measures that bias by
simulating option prices from four models whose jump tails are known; we redo
the simulation (`src/table5_monte_carlo.py`, which documents the choices the
paper leaves open) and show each model's true value, median estimate and median
absolute deviation next to the paper's. The notes under the table are computed by
`src/table_pages.py`. No market data is used.




## Provenance



What this is, where it is, what made it and from what, as `index.json` records it.

| | |
|--------------------------------|--------------------------------------------------------------------------------------|
| What                           | Chart `lsanborn0/p07_bollerslev_todorov_2011:chart/table5_monte_carlo`, of pipeline `lsanborn0/p07_bollerslev_todorov_2011`     |
| Where                          | `./_output/table5_monte_carlo.html`                                                                 |
| Content                        | `sha256:f9130c53a3f98b834d8972ee07a88bd7754e66a1b17b14a5a0da29da3fd055c8` · 4,460 bytes                                                               |
| Built by                       | `doit` in `lsanborn0/p07_bollerslev_todorov_2011`                                 |


**Made from:**

- `lsanborn0/p07_bollerslev_todorov_2011:table5_monte_carlo`: now at `sha256:37ff214c4ab3…`





## Chart Specs

| Chart Name             | Table 5: Monte Carlo check of the tail measures                                                   |
|------------------------|------------------------------------------------------------|
| Chart ID               | table5_monte_carlo                                               |
| Tags                   | Q Side, Table 5, Simulation, Replication                                      |
| Data Frequency         | One row per model                                              |
| Observation Period     | Simulated (no market data)                                     |
| Lag in Data Release    | None: rebuilt by doit                                            |
| Data Release Timing    | Not applicable (simulation)                                         |
| Units                  | Annualized, as a fraction of the forward                                                  |
| HTML Chart             | [HTML](../download_chart/lsanborn0--p07_bollerslev_todorov_2011/table5_monte_carlo.html)    |


## Dataframe Manifest

| Dataframe Name                 | Table 5: Monte Carlo check of the tail measures                                                          |
|--------------------------------|--------------------------------------------------------------------------------------|
| Dataframe ID                   | [table5_monte_carlo](../dataframes/lsanborn0--p07_bollerslev_todorov_2011/table5_monte_carlo.md)                                       |
| Sources                        | Simulation (no market data)                                          |
| Providers                      | This project (src/table5_monte_carlo.py)                                        |
| Provider Links                 | https://github.com/lsanborn0/p07_bollerslev_todorov_2011                                   |
| Tags                           | Table 5, Simulation, Replication                                             |
| Access Types                   | Public                                      |
| How is data pulled?            | src/table5_monte_carlo.py (simulation); src/table_pages.py writes this file                                                   |
| Dataframe Path                 | `./_data/table5_monte_carlo.parquet`                                                        |


**Linked Charts:**


- [lsanborn0/p07_bollerslev_todorov_2011:chart/table5_monte_carlo](../charts/lsanborn0--p07_bollerslev_todorov_2011.table5_monte_carlo.md)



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
