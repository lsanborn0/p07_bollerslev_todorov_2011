---
date: "2026-12-06 16:24:04"
tags: "OptionMetrics IvyDB US (SPX options, forwards, zero curve)"
category: "Update, Figure 1, Q Side"
---

# Chart: Update: Figure 1 through 2025
RT^Q, LT^Q and sqrt(QV^Q) from January 1996 to UPDATE_END_DATE, the update shaded and the events after the paper marked


```{raw} html
<p class="cb-freshness">Chart updated <time class="cb-relative-time" datetime="2026-12-06T22:24:04+00:00" title="2026-12-06 22:24 UTC">2026-12-06</time> · Data updated <time class="cb-relative-time" datetime="2026-12-06T22:15:54+00:00" title="2026-12-06 22:15 UTC">2026-12-06</time></p>
```


## Chart
```{raw} html
<iframe src="../../_static/lsanborn0--p07_bollerslev_todorov_2011/figure1_update.html" height="500px" width="100%"></iframe>

<p style="text-align: center;">Sources: OptionMetrics IvyDB US (SPX options, forwards, zero curve)</p>
```
[Full Screen Chart](../download_chart/lsanborn0--p07_bollerslev_todorov_2011/figure1_update.html)




The paper's left tail stays fatter than its right after 2008 and spikes in each
stress episode after the paper (February 2018, March 2020, August 2024). The
statistics behind these words (share of days with LT above RT, each event's
peak over the update's 90th percentile, agreement with the VIX) are computed by
`src/update_exhibits.py` and written to `_output/update_summary.csv` and, as
LaTeX macros, `_output/update_macros.tex`.




## Provenance



What this is, where it is, what made it and from what, as `index.json` records it.

| | |
|--------------------------------|--------------------------------------------------------------------------------------|
| What                           | Chart `lsanborn0/p07_bollerslev_todorov_2011:chart/figure1_update`, of pipeline `lsanborn0/p07_bollerslev_todorov_2011`     |
| Where                          | `./_output/figure1_update.html`                                                                 |
| Content                        | `sha256:109304fadb9eefadcb33ac0c487300baa3a1a595c464da885694f82ed5a94843` · 5,822,324 bytes                                                               |
| Built by                       | `doit` in `lsanborn0/p07_bollerslev_todorov_2011`                                 |


**Made from:**

- `lsanborn0/p07_bollerslev_todorov_2011:risk_neutral_measures_update`: now at `sha256:29e0436aa1be…`





## Chart Specs

| Chart Name             | Update: Figure 1 through 2025                                                   |
|------------------------|------------------------------------------------------------|
| Chart ID               | figure1_update                                               |
| Tags                   | Update, Figure 1, Q Side                                      |
| Data Frequency         | Daily                                              |
| Observation Period     | Jan 1996 - UPDATE_END_DATE (replication to Dec 2008, update after)                                     |
| Lag in Data Release    | None: rebuilt from the pulled data by doit update                                            |
| Data Release Timing    | Not applicable (historical update)                                         |
| Units                  | Annualized percent                                                  |
| Data Series            | RT^Q (k = 1.1), LT^Q (k = 0.9), sqrt(QV^Q)                                            |
| HTML Chart             | [HTML](../download_chart/lsanborn0--p07_bollerslev_todorov_2011/figure1_update.html)    |


## Dataframe Manifest

| Dataframe Name                 | Update: daily risk-neutral measures (2009 onward)                                                          |
|--------------------------------|--------------------------------------------------------------------------------------|
| Dataframe ID                   | [risk_neutral_measures_update](../dataframes/lsanborn0--p07_bollerslev_todorov_2011/risk_neutral_measures_update.md)                                       |
| Sources                        | OptionMetrics IvyDB US (SPX options, forwards, zero curve)                                          |
| Providers                      | Wharton Research Data Services (WRDS)                                        |
| Provider Links                 | https://wrds-www.wharton.upenn.edu/                                   |
| Tags                           | Update, Q Side, Figure 1                                             |
| Access Types                   | University subscription                                      |
| How is data pulled?            | src/pull_optionmetrics.py update, src/clean_optionmetrics.py update, src/risk_neutral_measures.py update                                                   |
| Dataframe Path                 | `./_data/risk_neutral_measures_update.parquet`                                                        |


**Linked Charts:**


- [lsanborn0/p07_bollerslev_todorov_2011:chart/figure1_update](../charts/lsanborn0--p07_bollerslev_todorov_2011.figure1_update.md)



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
