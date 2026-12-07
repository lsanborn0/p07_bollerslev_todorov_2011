---
date: "2026-12-06 20:38:39"
tags: "OptionMetrics IvyDB US (SPX options), WRDS Daily TAQ (SPY trades), CRSP daily stock file (SPY dividends)"
category: "Risk Premia, Jumps, Replication"
---

# Chart: Figure 2: equity and variance risk premia due to large jumps
22-day averages of ERP(k) and VRP(k), P part minus Q part, on the window with TAQ data (Nov 2003 - Dec 2008)


```{raw} html
<p class="cb-freshness">Chart updated <time class="cb-relative-time" datetime="2026-12-07T02:38:39+00:00" title="2026-12-07 02:38 UTC">2026-12-07</time> · Data updated <time class="cb-relative-time" datetime="2026-12-07T02:33:24+00:00" title="2026-12-07 02:33 UTC">2026-12-07</time></p>
```


## Chart
```{raw} html
<iframe src="../../_static/lsanborn0--p07_bollerslev_todorov_2011/figure2_jump_risk_premia.html" height="500px" width="100%"></iframe>

<p style="text-align: center;">Sources: OptionMetrics IvyDB US (SPX options), WRDS Daily TAQ (SPY trades), CRSP daily stock file (SPY dividends)</p>
```
[Full Screen Chart](../download_chart/lsanborn0--p07_bollerslev_todorov_2011/figure2_jump_risk_premia.html)




The paper's headline exhibit: the part of the equity premium (ERP(k)) and of
the variance premium (VRP(k)) that compensates for jumps beyond +-10%. The P
part needs SPY intraday data (TAQ), which start in September 2003. The shaded
span is the paper's out-of-sample period (July 2007 - December 2008). Here it is
out of sample for the Q side, as in the paper (Table 7 is estimated on January
1996 - June 2007), and in sample for the P side (following the course staff,
the P tails and the VAR are estimated through December 2008). The P part is
tiny next to the Q part, so the plotted premia are effectively out of sample
there.

VRP(k) matches the paper (a fall 2008 trough near -0.4). ERP(k) does not in
fall 2008: ours peaks near 11% and turns negative, against about 43% in the
paper. ERP(k) adds a positive crash part (puts) and a negative melt-up part
(calls), and in fall 2008 calls were nearly as expensive as puts (Figure 1).
Applying the paper's own Table 7 to its own Figure 1 gives the same cancellation;
see the README ("Known differences from the paper"). The replication test of
this peak is an expected failure (`src/test_figure2_replication.py`).

The numbers under the chart are computed by `src/plot_figure2.py`
(`_output/figure2_summary.csv`; LaTeX macros in `_output/figure2_summary.tex`).




## Provenance



What this is, where it is, what made it and from what, as `index.json` records it.

| | |
|--------------------------------|--------------------------------------------------------------------------------------|
| What                           | Chart `lsanborn0/p07_bollerslev_todorov_2011:chart/figure2_jump_risk_premia`, of pipeline `lsanborn0/p07_bollerslev_todorov_2011`     |
| Where                          | `./_output/figure2_jump_risk_premia.html`                                                                 |
| Content                        | `sha256:f2f940000259370e7d6d6afd54357fb59a6d6cf2932a4acfd653a013467dd460` · 5,080,730 bytes                                                               |
| Built by                       | `doit` in `lsanborn0/p07_bollerslev_todorov_2011`                                 |


**Made from:**

- `lsanborn0/p07_bollerslev_todorov_2011:jump_risk_premia`: now at `sha256:9b799712542c…`





## Chart Specs

| Chart Name             | Figure 2: equity and variance risk premia due to large jumps                                                   |
|------------------------|------------------------------------------------------------|
| Chart ID               | figure2_jump_risk_premia                                               |
| Tags                   | Risk Premia, Jumps, Replication                                      |
| Data Frequency         | Daily (22-day moving average)                                              |
| Observation Period     | Nov 2003 - Dec 2008                                     |
| Lag in Data Release    | None: rebuilt from the pulled data by doit                                            |
| Data Release Timing    | Not applicable (historical replication)                                         |
| Units                  | ERP(k): annualized percent; VRP(k): annualized decimal units                                                  |
| Data Series            | P minus Q                                            |
| HTML Chart             | [HTML](../download_chart/lsanborn0--p07_bollerslev_todorov_2011/figure2_jump_risk_premia.html)    |


## Dataframe Manifest

| Dataframe Name                 | Figure 2: daily jump risk premia                                                          |
|--------------------------------|--------------------------------------------------------------------------------------|
| Dataframe ID                   | [jump_risk_premia](../dataframes/lsanborn0--p07_bollerslev_todorov_2011/jump_risk_premia.md)                                       |
| Sources                        | OptionMetrics IvyDB US (SPX options), WRDS Daily TAQ (SPY trades), CRSP daily stock file (SPY dividends)                                          |
| Providers                      | Wharton Research Data Services (WRDS), Wharton Research Data Services (WRDS), Wharton Research Data Services (WRDS)                                        |
| Provider Links                 | https://wrds-www.wharton.upenn.edu/, https://wrds-www.wharton.upenn.edu/, https://wrds-www.wharton.upenn.edu/                                   |
| Tags                           | Risk Premia, Jumps, P And Q, Figure 2                                             |
| Access Types                   | University subscription,University subscription,University subscription                                      |
| How is data pulled?            | src/jump_risk_premia.py (from risk_neutral_measures, Table 7, the P tails and the VAR forecasts)                                                   |
| Dataframe Path                 | `./_data/jump_risk_premia.parquet`                                                        |


**Linked Charts:**


- [lsanborn0/p07_bollerslev_todorov_2011:chart/figure2_jump_risk_premia](../charts/lsanborn0--p07_bollerslev_todorov_2011.figure2_jump_risk_premia.md)

- [lsanborn0/p07_bollerslev_todorov_2011:chart/figure2_paper_window](../charts/lsanborn0--p07_bollerslev_todorov_2011.figure2_paper_window.md)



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
