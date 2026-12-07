---
date: "2026-12-07 01:56:18"
tags: "Databento CME Globex MDP 3.0 (E-mini S&P 500 options and futures), FRED (1- and 3-month Treasury yields)"
category: "Live Monitor, Investor Fears Index"
---

# Chart: Live monitor: the index beside the replication's
The Investor Fears Index of the replication (SPX options and SPY, 2003-2008) and of the live monitor (E-mini options and futures), daily with 22-day averages


```{raw} html
<p class="cb-freshness">Chart updated <time class="cb-relative-time" datetime="2026-12-07T07:56:18+00:00" title="2026-12-07 07:56 UTC">2026-12-07</time> · Data updated <time class="cb-relative-time" datetime="2026-12-07T07:56:11+00:00" title="2026-12-07 07:56 UTC">2026-12-07</time></p>
```


## Chart
```{raw} html
<iframe src="../../_static/lsanborn0--p07_bollerslev_todorov_2011/monitor_index.html" height="500px" width="100%"></iframe>

<p style="text-align: center;">Sources: Databento CME Globex MDP 3.0 (E-mini S&P 500 options and futures), FRED (1- and 3-month Treasury yields)</p>
```
[Full Screen Chart](../download_chart/lsanborn0--p07_bollerslev_todorov_2011/monitor_index.html)




Written by `doit monitor_report` from `monitor_history.csv` and the replication's
`jump_risk_premia` (the PNG; `doit chart_pages` wraps it in this page). Both indexes
are eq. 32 with the replication's fixed parameters.
`_output/monitor_comparison.csv` sets them side by side.




## Provenance



What this is, where it is, what made it and from what, as `index.json` records it.

| | |
|--------------------------------|--------------------------------------------------------------------------------------|
| What                           | Chart `lsanborn0/p07_bollerslev_todorov_2011:chart/monitor_index`, of pipeline `lsanborn0/p07_bollerslev_todorov_2011`     |
| Where                          | `./_output/monitor_fi.html`                                                                 |
| Content                        | `sha256:c6f42693123324b79a36e40d1970ae84047759589569701ec1d18c6c1c2e01c3` · 166,169 bytes                                                               |
| Built by                       | `doit` in `lsanborn0/p07_bollerslev_todorov_2011`                                 |


**Made from:**

- `lsanborn0/p07_bollerslev_todorov_2011:monitor_history`: now at `sha256:e834f32824f6…`





## Chart Specs

| Chart Name             | Live monitor: the index beside the replication's                                                   |
|------------------------|------------------------------------------------------------|
| Chart ID               | monitor_index                                               |
| Tags                   | Live Monitor, Investor Fears Index                                      |
| Data Frequency         | Daily                                              |
| Observation Period     | Replication Oct 2003 - Dec 2008; monitor LIVE_START_DATE to LIVE_BACKFILL_END_DATE                                     |
| Lag in Data Release    | None: rebuilt from the pulled data by doit                                            |
| Data Release Timing    | Not applicable                                         |
| Units                  | Investor Fears Index (eq. 32), decimal variance units                                                  |
| Data Series            | Investor Fears Index, 22-day average                                            |
| HTML Chart             | [HTML](../download_chart/lsanborn0--p07_bollerslev_todorov_2011/monitor_index.html)    |


## Dataframe Manifest

| Dataframe Name                 | Live monitor: Investor Fears Index history                                                          |
|--------------------------------|--------------------------------------------------------------------------------------|
| Dataframe ID                   | [monitor_history](../dataframes/lsanborn0--p07_bollerslev_todorov_2011/monitor_history.md)                                       |
| Sources                        | Databento CME Globex MDP 3.0 (E-mini S&P 500 options and futures), FRED (1- and 3-month Treasury yields)                                          |
| Providers                      | Databento, Federal Reserve Bank of St. Louis (FRED)                                        |
| Provider Links                 | https://databento.com/, https://fred.stlouisfed.org/                                   |
| Tags                           | Live Monitor, Investor Fears Index, Q Side, P Side                                             |
| Access Types                   | Course subscription,Public                                      |
| How is data pulled?            | src/pull_databento.py, src/pull_databento_futures.py, src/pull_fred.py, src/monitor_measures.py (nightly: src/update_monitor.py)                                                   |
| Dataframe Path                 | `./_output/monitor_history.csv`                                                        |


**Linked Charts:**


- [lsanborn0/p07_bollerslev_todorov_2011:chart/monitor_index](../charts/lsanborn0--p07_bollerslev_todorov_2011.monitor_index.md)

- [lsanborn0/p07_bollerslev_todorov_2011:chart/monitor_validation](../charts/lsanborn0--p07_bollerslev_todorov_2011.monitor_validation.md)



## Pipeline Manifest

| Pipeline Name                   | Tails, Fears, and Risk Premia                       |
|---------------------------------|--------------------------------------------------------|
| Pipeline ID                     | [lsanborn0/p07_bollerslev_todorov_2011](../../index.md)              |
| Maintainer                      | Landin Sanborn, James Rosenberger, Henry Felgenhauer, Shawn You               |
| Contributors                    | Landin Sanborn, James Rosenberger, Henry Felgenhauer, Shawn You |
| Repository                     | https://github.com/lsanborn0/p07_bollerslev_todorov_2011                  |
| Pipeline Web Page               | <a href="file:///Users/jamesrosenberger/Desktop/FINM32800/p07_bollerslev_todorov_2011/docs/index.html">Pipeline Web Page</a> |
| OS Compatibility                | Windows, Linux, macOS |
| Linked Dataframes               |  [lsanborn0/p07_bollerslev_todorov_2011:bpq_sp500_rv_5min](../dataframes/lsanborn0--p07_bollerslev_todorov_2011/bpq_sp500_rv_5min.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:crsp_spy_daily](../dataframes/lsanborn0--p07_bollerslev_todorov_2011/crsp_spy_daily.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:fred_vix](../dataframes/lsanborn0--p07_bollerslev_todorov_2011/fred_vix.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:jump_risk_premia](../dataframes/lsanborn0--p07_bollerslev_todorov_2011/jump_risk_premia.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:jump_risk_premia_update](../dataframes/lsanborn0--p07_bollerslev_todorov_2011/jump_risk_premia_update.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:jump_risk_premia_update_reestimated](../dataframes/lsanborn0--p07_bollerslev_todorov_2011/jump_risk_premia_update_reestimated.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:monitor_history](../dataframes/lsanborn0--p07_bollerslev_todorov_2011/monitor_history.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:optionmetrics_spx_forwards](../dataframes/lsanborn0--p07_bollerslev_todorov_2011/optionmetrics_spx_forwards.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:optionmetrics_spx_index](../dataframes/lsanborn0--p07_bollerslev_todorov_2011/optionmetrics_spx_index.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:optionmetrics_spx_options](../dataframes/lsanborn0--p07_bollerslev_todorov_2011/optionmetrics_spx_options.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:optionmetrics_zero_curve](../dataframes/lsanborn0--p07_bollerslev_todorov_2011/optionmetrics_zero_curve.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:p_daily_realized](../dataframes/lsanborn0--p07_bollerslev_todorov_2011/p_daily_realized.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:p_daily_realized_update](../dataframes/lsanborn0--p07_bollerslev_todorov_2011/p_daily_realized_update.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:p_increments](../dataframes/lsanborn0--p07_bollerslev_todorov_2011/p_increments.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:p_tail_sensitivity](../dataframes/lsanborn0--p07_bollerslev_todorov_2011/p_tail_sensitivity.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:p_tod_factor](../dataframes/lsanborn0--p07_bollerslev_todorov_2011/p_tod_factor.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:p_tod_factor_update](../dataframes/lsanborn0--p07_bollerslev_todorov_2011/p_tod_factor_update.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:risk_neutral_measures](../dataframes/lsanborn0--p07_bollerslev_todorov_2011/risk_neutral_measures.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:risk_neutral_measures_update](../dataframes/lsanborn0--p07_bollerslev_todorov_2011/risk_neutral_measures_update.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:spx_options_clean](../dataframes/lsanborn0--p07_bollerslev_todorov_2011/spx_options_clean.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:spy_bars_5min](../dataframes/lsanborn0--p07_bollerslev_todorov_2011/spy_bars_5min.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:table1_jump_intensities](../dataframes/lsanborn0--p07_bollerslev_todorov_2011/table1_jump_intensities.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:table1_jump_intensities_update](../dataframes/lsanborn0--p07_bollerslev_todorov_2011/table1_jump_intensities_update.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:table5_monte_carlo](../dataframes/lsanborn0--p07_bollerslev_todorov_2011/table5_monte_carlo.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:table7_q_tail_parameters](../dataframes/lsanborn0--p07_bollerslev_todorov_2011/table7_q_tail_parameters.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:taq_spy_bars_raw](../dataframes/lsanborn0--p07_bollerslev_todorov_2011/taq_spy_bars_raw.md)<br>  |


**Build Commands:**
```
doit
```
