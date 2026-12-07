---
date: "2026-12-06 20:38:09"
tags: "WRDS Daily TAQ (SPY trades)"
category: "P Side, Intraday Pattern, Replication"
---

# Chart: Figure 6: time-of-day factor
Our intraday volatility pattern for SPY against the paper's (digitized from JF Figure A.1)


```{raw} html
<p class="cb-freshness">Chart updated <time class="cb-relative-time" datetime="2026-12-07T02:38:09+00:00" title="2026-12-07 02:38 UTC">2026-12-07</time> · Data updated <time class="cb-relative-time" datetime="2026-12-07T02:33:16+00:00" title="2026-12-07 02:33 UTC">2026-12-07</time></p>
```


## Chart
```{raw} html
<iframe src="../../_static/lsanborn0--p07_bollerslev_todorov_2011/figure6_time_of_day.html" height="500px" width="100%"></iframe>

<p style="text-align: center;">Sources: WRDS Daily TAQ (SPY trades)</p>
```
[Full Screen Chart](../download_chart/lsanborn0--p07_bollerslev_todorov_2011/figure6_time_of_day.html)




Volatility is highest at the open, falls to a midday trough and rises into the
close: the U-shape the paper reports. The chart compares our time-of-day factor
for SPY, estimated on the P estimation window, with the paper's S&P 500 futures
curve (January 1990 to June 2007). The comparison statistics under the chart
(first increment, midday low, correlation) are computed by `src/plot_figure6.py`,
which also writes them to `_output/figure6_summary.csv` and, as LaTeX macros, to
`_output/figure6_summary.tex` for the report.

The paper's curve was digitized from its figure
(`data_manual/figure_a1_tod_digitized.csv`), so its values are accurate to about
0.01-0.03. The three increments after the NYSE close (16:05-16:15 ET) are
after-hours trading, for SPY and for the paper's futures.




## Provenance



What this is, where it is, what made it and from what, as `index.json` records it.

| | |
|--------------------------------|--------------------------------------------------------------------------------------|
| What                           | Chart `lsanborn0/p07_bollerslev_todorov_2011:chart/figure6_time_of_day`, of pipeline `lsanborn0/p07_bollerslev_todorov_2011`     |
| Where                          | `./_output/figure6_time_of_day.html`                                                                 |
| Content                        | `sha256:957f33240a287f1cf45ae43bc81f1a9a748adb8b7985fb8efc65ec44cab3aff9` · 4,830,506 bytes                                                               |
| Built by                       | `doit` in `lsanborn0/p07_bollerslev_todorov_2011`                                 |


**Made from:**

- `lsanborn0/p07_bollerslev_todorov_2011:p_tod_factor`: now at `sha256:d4ed2e132b99…`





## Chart Specs

| Chart Name             | Figure 6: time-of-day factor                                                   |
|------------------------|------------------------------------------------------------|
| Chart ID               | figure6_time_of_day                                               |
| Tags                   | P Side, Intraday Pattern, Replication                                      |
| Data Frequency         | 5-minute (one value per intraday increment)                                              |
| Observation Period     | Pooled over the P estimation window (Sep 2003 - Dec 2008)                                     |
| Lag in Data Release    | None: rebuilt from the pulled data by doit                                            |
| Data Release Timing    | Not applicable (historical replication)                                         |
| Units                  | Ratio to the average 5-minute increment                                                  |
| Data Series            | Ours: SPY (TAQ), Paper: S&P 500 futures (digitized)                                            |
| HTML Chart             | [HTML](../download_chart/lsanborn0--p07_bollerslev_todorov_2011/figure6_time_of_day.html)    |


## Dataframe Manifest

| Dataframe Name                 | P panel: time-of-day factor                                                          |
|--------------------------------|--------------------------------------------------------------------------------------|
| Dataframe ID                   | [p_tod_factor](../dataframes/lsanborn0--p07_bollerslev_todorov_2011/p_tod_factor.md)                                       |
| Sources                        | WRDS Daily TAQ (SPY trades)                                          |
| Providers                      | Wharton Research Data Services (WRDS)                                        |
| Provider Links                 | https://wrds-www.wharton.upenn.edu/                                   |
| Tags                           | P Side, Intraday Pattern, Figure 6                                             |
| Access Types                   | University subscription                                      |
| How is data pulled?            | src/realized_measures.py                                                   |
| Dataframe Path                 | `./_data/p_panel/tod_factor.parquet`                                                        |


**Linked Charts:**


- [lsanborn0/p07_bollerslev_todorov_2011:chart/figure6_time_of_day](../charts/lsanborn0--p07_bollerslev_todorov_2011.figure6_time_of_day.md)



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
