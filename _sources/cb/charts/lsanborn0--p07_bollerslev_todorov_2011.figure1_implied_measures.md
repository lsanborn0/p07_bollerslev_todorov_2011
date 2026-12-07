---
date: "2026-12-06 16:37:34"
tags: "OptionMetrics IvyDB US (SPX options), OptionMetrics IvyDB US (zero-coupon curve)"
category: "Q Side, Options, Replication"
---

# Chart: Figure 1: implied measures
Daily option-implied prices of jumps beyond -10% and +10% (LT^Q, RT^Q) and implied volatility (sqrt QV^Q), S&P 500 options


```{raw} html
<p class="cb-freshness">Chart updated <time class="cb-relative-time" datetime="2026-12-06T22:37:34+00:00" title="2026-12-06 22:37 UTC">2026-12-06</time> · Data updated <time class="cb-relative-time" datetime="2026-12-06T18:10:33+00:00" title="2026-12-06 18:10 UTC">2026-12-06</time></p>
```


## Chart
```{raw} html
<iframe src="../../_static/lsanborn0--p07_bollerslev_todorov_2011/figure1_implied_measures.html" height="500px" width="100%"></iframe>

<p style="text-align: center;">Sources: OptionMetrics IvyDB US (SPX options), OptionMetrics IvyDB US (zero-coupon curve)</p>
```
[Full Screen Chart](../download_chart/lsanborn0--p07_bollerslev_todorov_2011/figure1_implied_measures.html)




The price of protection against a move of more than 10%, per unit of time to
expiry. Puts (LT^Q) are usually about ten times as expensive as calls (RT^Q);
both spike in fall 1998, 2001-2002 and, far more, in fall 2008, when calls
became nearly as expensive as puts. That call side is what offsets the put side
in Figure 2's ERP(k) in fall 2008.

The numbers under the chart are computed by `src/plot_figure1.py`, which also
writes them to `_output/figure1_summary.csv` and, as LaTeX macros, to
`_output/figure1_summary.tex` for the report. The paper's axes stop at 60 (tail
measures) and 100 (volatility); the static figure keeps them, while this chart
shows the full range (the peaks of October 10, 2008 are above 100).




## Provenance



What this is, where it is, what made it and from what, as `index.json` records it.

| | |
|--------------------------------|--------------------------------------------------------------------------------------|
| What                           | Chart `lsanborn0/p07_bollerslev_todorov_2011:chart/figure1_implied_measures`, of pipeline `lsanborn0/p07_bollerslev_todorov_2011`     |
| Where                          | `./_output/figure1_implied_measures.html`                                                                 |
| Content                        | `sha256:271f31abd76c1953d2bf3ed4f0f28fde913af6daeded88a1703ba090da0bb66e` · 5,490,835 bytes                                                               |
| Built by                       | `doit` in `lsanborn0/p07_bollerslev_todorov_2011`                                 |


**Made from:**

- `lsanborn0/p07_bollerslev_todorov_2011:risk_neutral_measures`: now at `sha256:c49f01a6178e…`





## Chart Specs

| Chart Name             | Figure 1: implied measures                                                   |
|------------------------|------------------------------------------------------------|
| Chart ID               | figure1_implied_measures                                               |
| Tags                   | Q Side, Options, Replication                                      |
| Data Frequency         | Daily (trading days)                                              |
| Observation Period     | Jan 1996 - Dec 2008                                     |
| Lag in Data Release    | None: rebuilt from the pulled data by doit                                            |
| Data Release Timing    | Not applicable (historical replication)                                         |
| Units                  | Annualized percent of the S&P 500 forward (sqrt QV^Q: annualized volatility, %)                                                  |
| Data Series            | RT^Q(1.1): calls 10% above the forward, LT^Q(0.9): puts 10% below the forward, sqrt QV^Q                                            |
| HTML Chart             | [HTML](../download_chart/lsanborn0--p07_bollerslev_todorov_2011/figure1_implied_measures.html)    |


## Dataframe Manifest

| Dataframe Name                 | Q side: daily option-implied measures                                                          |
|--------------------------------|--------------------------------------------------------------------------------------|
| Dataframe ID                   | [risk_neutral_measures](../dataframes/lsanborn0--p07_bollerslev_todorov_2011/risk_neutral_measures.md)                                       |
| Sources                        | OptionMetrics IvyDB US (SPX options), OptionMetrics IvyDB US (zero-coupon curve)                                          |
| Providers                      | Wharton Research Data Services (WRDS), Wharton Research Data Services (WRDS)                                        |
| Provider Links                 | https://wrds-www.wharton.upenn.edu/, https://wrds-www.wharton.upenn.edu/                                   |
| Tags                           | Q Side, Options, Tail Measures, Figure 1                                             |
| Access Types                   | University subscription,University subscription                                      |
| How is data pulled?            | src/risk_neutral_measures.py, from spx_options_clean (src/clean_optionmetrics.py), which is built from the raw pulls optionmetrics_spx_options, optionmetrics_spx_forwards and optionmetrics_zero_curve (src/pull_optionmetrics.py)                                                   |
| Dataframe Path                 | `./_data/risk_neutral_measures.parquet`                                                        |


**Linked Charts:**


- [lsanborn0/p07_bollerslev_todorov_2011:chart/figure1_implied_measures](../charts/lsanborn0--p07_bollerslev_todorov_2011.figure1_implied_measures.md)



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
