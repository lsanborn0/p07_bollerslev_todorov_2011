---
date: "2026-12-06 16:25:15"
tags: "WRDS Daily TAQ (SPY trades), CRSP (SPY dividends)"
category: "P Side, Sensitivity, Update, Requested By The Course Staff"
---

# Chart: P tail estimates by cutoff, Sep 2003 - Aug 2025
The same as the cutoff chart, on the whole sample including the update to Aug 2025


```{raw} html
<p class="cb-freshness">Chart updated <time class="cb-relative-time" datetime="2026-12-06T22:25:15+00:00" title="2026-12-06 22:25 UTC">2026-12-06</time> · Data updated <time class="cb-relative-time" datetime="2026-12-06T22:25:03+00:00" title="2026-12-06 22:25 UTC">2026-12-06</time></p>
```


## Chart
```{raw} html
<iframe src="../../_static/lsanborn0--p07_bollerslev_todorov_2011/p_tail_sensitivity_full.html" height="500px" width="100%"></iframe>

<p style="text-align: center;">Sources: WRDS Daily TAQ (SPY trades), CRSP (SPY dividends)</p>
```
[Full Screen Chart](../download_chart/lsanborn0--p07_bollerslev_todorov_2011/p_tail_sensitivity_full.html)




As the Sep 2003 - Dec 2008 cutoff chart, on the whole sample: the replication
panel joined to the update panel (Jan 2009 - Aug 2025), which adds the large moves of
2009-2011, 2020 and 2025 to those of the 2008 crisis.




## Provenance



What this is, where it is, what made it and from what, as `index.json` records it.

| | |
|--------------------------------|--------------------------------------------------------------------------------------|
| What                           | Chart `lsanborn0/p07_bollerslev_todorov_2011:chart/p_tail_sensitivity_full`, of pipeline `lsanborn0/p07_bollerslev_todorov_2011`     |
| Where                          | `./_output/p_tail_sensitivity_full.html`                                                                 |
| Content                        | `sha256:1304fda1b8613a206c188d101f48c2e6d2bb17ec278fff84856935e6edf7f33d` · 4,843,259 bytes                                                               |
| Built by                       | `doit` in `lsanborn0/p07_bollerslev_todorov_2011`                                 |


**Made from:**

- `lsanborn0/p07_bollerslev_todorov_2011:p_tail_sensitivity`: now at `sha256:07264806e897…`





## Chart Specs

| Chart Name             | P tail estimates by cutoff, Sep 2003 - Aug 2025                                                   |
|------------------------|------------------------------------------------------------|
| Chart ID               | p_tail_sensitivity_full                                               |
| Tags                   | P Side, Sensitivity, Update, Requested By The Course Staff                                      |
| Data Frequency         | One estimate per cutoff (0.4% to 1.4%)                                              |
| Observation Period     | Sep 2003 - Aug 2025                                     |
| Lag in Data Release    | None: rebuilt from the pulled data by doit                                            |
| Data Release Timing    | Not applicable (historical replication and update)                                         |
| Units                  | Tail index xi; moves per year; number of moves                                                  |
| Data Series            | Paper's method: every move beyond the cutoff, Our check: only moves flagged as jumps, Paper's estimate (Table 6; Table 1)                                            |
| HTML Chart             | [HTML](../download_chart/lsanborn0--p07_bollerslev_todorov_2011/p_tail_sensitivity_full.html)    |


## Dataframe Manifest

| Dataframe Name                 | P tail estimates by window and cutoff                                                          |
|--------------------------------|--------------------------------------------------------------------------------------|
| Dataframe ID                   | [p_tail_sensitivity](../dataframes/lsanborn0--p07_bollerslev_todorov_2011/p_tail_sensitivity.md)                                       |
| Sources                        | WRDS Daily TAQ (SPY trades), CRSP (SPY dividends)                                          |
| Providers                      | Wharton Research Data Services (WRDS)                                        |
| Provider Links                 | https://wrds-www.wharton.upenn.edu/                                   |
| Tags                           | P Side, Tail Estimates, Sensitivity, Update                                             |
| Access Types                   | University subscription                                      |
| How is data pulled?            | src/p_tail_sensitivity.py                                                   |
| Dataframe Path                 | `./_data/p_tail_sensitivity.parquet`                                                        |


**Linked Charts:**


- [lsanborn0/p07_bollerslev_todorov_2011:chart/p_tail_by_window](../charts/lsanborn0--p07_bollerslev_todorov_2011.p_tail_by_window.md)

- [lsanborn0/p07_bollerslev_todorov_2011:chart/p_tail_sensitivity](../charts/lsanborn0--p07_bollerslev_todorov_2011.p_tail_sensitivity.md)

- [lsanborn0/p07_bollerslev_todorov_2011:chart/p_tail_sensitivity_full](../charts/lsanborn0--p07_bollerslev_todorov_2011.p_tail_sensitivity_full.md)



## Pipeline Manifest

| Pipeline Name                   | Tails, Fears, and Risk Premia                       |
|---------------------------------|--------------------------------------------------------|
| Pipeline ID                     | [lsanborn0/p07_bollerslev_todorov_2011](../../index.md)              |
| Maintainer                      | Landin Sanborn, James Rosenberger, Henry Felgenhauer, Shawn You               |
| Contributors                    | Landin Sanborn, James Rosenberger, Henry Felgenhauer, Shawn You |
| Repository                     | https://github.com/lsanborn0/p07_bollerslev_todorov_2011                  |
| OS Compatibility                | Windows, Linux, macOS |
| Linked Dataframes               |  [lsanborn0/p07_bollerslev_todorov_2011:jump_risk_premia](../dataframes/lsanborn0--p07_bollerslev_todorov_2011/jump_risk_premia.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:jump_risk_premia_update](../dataframes/lsanborn0--p07_bollerslev_todorov_2011/jump_risk_premia_update.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:jump_risk_premia_update_reestimated](../dataframes/lsanborn0--p07_bollerslev_todorov_2011/jump_risk_premia_update_reestimated.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:p_daily_realized](../dataframes/lsanborn0--p07_bollerslev_todorov_2011/p_daily_realized.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:p_daily_realized_update](../dataframes/lsanborn0--p07_bollerslev_todorov_2011/p_daily_realized_update.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:p_increments](../dataframes/lsanborn0--p07_bollerslev_todorov_2011/p_increments.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:p_tail_sensitivity](../dataframes/lsanborn0--p07_bollerslev_todorov_2011/p_tail_sensitivity.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:p_tod_factor](../dataframes/lsanborn0--p07_bollerslev_todorov_2011/p_tod_factor.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:p_tod_factor_update](../dataframes/lsanborn0--p07_bollerslev_todorov_2011/p_tod_factor_update.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:risk_neutral_measures](../dataframes/lsanborn0--p07_bollerslev_todorov_2011/risk_neutral_measures.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:risk_neutral_measures_update](../dataframes/lsanborn0--p07_bollerslev_todorov_2011/risk_neutral_measures_update.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:table1_jump_intensities](../dataframes/lsanborn0--p07_bollerslev_todorov_2011/table1_jump_intensities.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:table1_jump_intensities_update](../dataframes/lsanborn0--p07_bollerslev_todorov_2011/table1_jump_intensities_update.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:table5_monte_carlo](../dataframes/lsanborn0--p07_bollerslev_todorov_2011/table5_monte_carlo.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:table7_q_tail_parameters](../dataframes/lsanborn0--p07_bollerslev_todorov_2011/table7_q_tail_parameters.md)<br>  |


**Build Commands:**
```
doit
```
