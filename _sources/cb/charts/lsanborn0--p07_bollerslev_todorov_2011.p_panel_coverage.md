---
date: "2026-12-07 01:56:18"
tags: "WRDS Daily TAQ (SPY trades), CRSP daily stock file (SPY dividends)"
category: "Validation, P Side, Coverage"
---

# Chart: Validation: coverage of the 5-minute SPY panel
SPY trades and 5-minute increments per day, Sep 2003 - Dec 2008


```{raw} html
<p class="cb-freshness">Chart updated <time class="cb-relative-time" datetime="2026-12-07T07:56:18+00:00" title="2026-12-07 07:56 UTC">2026-12-07</time> · Data updated <time class="cb-relative-time" datetime="2026-12-07T02:33:16+00:00" title="2026-12-07 02:33 UTC">2026-12-07</time></p>
```


## Chart
```{raw} html
<iframe src="../../_static/lsanborn0--p07_bollerslev_todorov_2011/p_panel_coverage.html" height="500px" width="100%"></iframe>

<p style="text-align: center;">Sources: WRDS Daily TAQ (SPY trades), CRSP daily stock file (SPY dividends)</p>
```
[Full Screen Chart](../download_chart/lsanborn0--p07_bollerslev_todorov_2011/p_panel_coverage.html)




The report's data-validation figure, with what the check found below it. The
tolerances are fixed in the tests (src/test_validation_*.py), and the report's
Section 3 discusses each check.




## Provenance



What this is, where it is, what made it and from what, as `index.json` records it.

| | |
|--------------------------------|--------------------------------------------------------------------------------------|
| What                           | Chart `lsanborn0/p07_bollerslev_todorov_2011:chart/p_panel_coverage`, of pipeline `lsanborn0/p07_bollerslev_todorov_2011`     |
| Where                          | `./_output/p_panel_coverage.html`                                                                 |
| Content                        | `sha256:a2caf1af9bdbafaf0a8c1beadefa5b91ee2b67df038470e22f499c2c787df29b` · 191,091 bytes                                                               |
| Built by                       | `doit` in `lsanborn0/p07_bollerslev_todorov_2011`                                 |


**Made from:**

- `lsanborn0/p07_bollerslev_todorov_2011:p_daily_realized`: now at `sha256:72b6fbcf122d…`





## Chart Specs

| Chart Name             | Validation: coverage of the 5-minute SPY panel                                                   |
|------------------------|------------------------------------------------------------|
| Chart ID               | p_panel_coverage                                               |
| Tags                   | Validation, P Side, Coverage                                      |
| HTML Chart             | [HTML](../download_chart/lsanborn0--p07_bollerslev_todorov_2011/p_panel_coverage.html)    |


## Dataframe Manifest

| Dataframe Name                 | P panel: daily realized measures                                                          |
|--------------------------------|--------------------------------------------------------------------------------------|
| Dataframe ID                   | [p_daily_realized](../dataframes/lsanborn0--p07_bollerslev_todorov_2011/p_daily_realized.md)                                       |
| Sources                        | WRDS Daily TAQ (SPY trades), CRSP daily stock file (SPY dividends)                                          |
| Providers                      | Wharton Research Data Services (WRDS), Wharton Research Data Services (WRDS)                                        |
| Provider Links                 | https://wrds-www.wharton.upenn.edu/, https://wrds-www.wharton.upenn.edu/                                   |
| Tags                           | P Side, Realized Measures, Jumps, Overnight                                             |
| Access Types                   | University subscription,University subscription                                      |
| How is data pulled?            | src/realized_measures.py, from spy_bars_5min (src/clean_taq.py, from the raw pull taq_spy_bars_raw) and crsp_spy_daily (src/pull_crsp_spy.py)                                                   |
| Dataframe Path                 | `./_data/p_panel/daily_realized.parquet`                                                        |


**Linked Charts:**


- [lsanborn0/p07_bollerslev_todorov_2011:chart/p_panel_coverage](../charts/lsanborn0--p07_bollerslev_todorov_2011.p_panel_coverage.md)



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
