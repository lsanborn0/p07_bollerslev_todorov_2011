---
date: "2026-12-06 16:42:37"
tags: "OptionMetrics IvyDB US (SPX options), WRDS Daily TAQ (SPY trades), CRSP daily stock file (SPY dividends)"
category: "Risk Premia, Jumps, Replication"
---

# Chart: Figure 2 over the paper's 1996-2008 window
22-day averages of ERP(k) and VRP(k) from options alone (P part set to 0) over 1996-2008, with the full P-minus-Q premia where TAQ data exist


```{raw} html
<p class="cb-freshness">Chart updated <time class="cb-relative-time" datetime="2026-12-06T22:42:37+00:00" title="2026-12-06 22:42 UTC">2026-12-06</time> · Data updated <time class="cb-relative-time" datetime="2026-12-06T22:42:35+00:00" title="2026-12-06 22:42 UTC">2026-12-06</time></p>
```


## Chart
```{raw} html
<iframe src="../../_static/lsanborn0--p07_bollerslev_todorov_2011/figure2_paper_window.html" height="500px" width="100%"></iframe>

<p style="text-align: center;">Sources: OptionMetrics IvyDB US (SPX options), WRDS Daily TAQ (SPY trades), CRSP daily stock file (SPY dividends)</p>
```
[Full Screen Chart](../download_chart/lsanborn0--p07_bollerslev_todorov_2011/figure2_paper_window.html)




The paper's Figure 2 covers 1996-2008, but TAQ data start in 2003. Because the
P part is tiny next to the Q part (Table 2 of the paper; under 0.1% here), the
premia from options alone are a close stand-in, and where both exist the two
lines coincide. Over the paper's window the timing of every spike matches
(1997, 1998, 2001, 2002) and the levels run somewhat below the paper's; the
numbers under the chart compare them (computed by `src/plot_figure2.py`).




## Provenance



What this is, where it is, what made it and from what, as `index.json` records it.

| | |
|--------------------------------|--------------------------------------------------------------------------------------|
| What                           | Chart `lsanborn0/p07_bollerslev_todorov_2011:chart/figure2_paper_window`, of pipeline `lsanborn0/p07_bollerslev_todorov_2011`     |
| Where                          | `./_output/figure2_paper_window.html`                                                                 |
| Content                        | `sha256:428d89c45cf7e843cd8340af0801dbaa9696e35495f4e85b0d447eb470310159` · 5,418,614 bytes                                                               |
| Built by                       | `doit` in `lsanborn0/p07_bollerslev_todorov_2011`                                 |


**Made from:**

- `lsanborn0/p07_bollerslev_todorov_2011:jump_risk_premia`: now at `sha256:9b799712542c…`





## Chart Specs

| Chart Name             | Figure 2 over the paper's 1996-2008 window                                                   |
|------------------------|------------------------------------------------------------|
| Chart ID               | figure2_paper_window                                               |
| Tags                   | Risk Premia, Jumps, Replication                                      |
| Data Frequency         | Daily (22-day moving average)                                              |
| Observation Period     | Jan 1996 - Dec 2008                                     |
| Lag in Data Release    | None: rebuilt from the pulled data by doit                                            |
| Data Release Timing    | Not applicable (historical replication)                                         |
| Units                  | ERP(k): annualized percent; VRP(k): annualized decimal units                                                  |
| Data Series            | Options only (P part set to 0), Full: P minus Q (TAQ window)                                            |
| HTML Chart             | [HTML](../download_chart/lsanborn0--p07_bollerslev_todorov_2011/figure2_paper_window.html)    |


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
| Linked Dataframes               |  [lsanborn0/p07_bollerslev_todorov_2011:jump_risk_premia](../dataframes/lsanborn0--p07_bollerslev_todorov_2011/jump_risk_premia.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:jump_risk_premia_update](../dataframes/lsanborn0--p07_bollerslev_todorov_2011/jump_risk_premia_update.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:jump_risk_premia_update_reestimated](../dataframes/lsanborn0--p07_bollerslev_todorov_2011/jump_risk_premia_update_reestimated.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:monitor_history](../dataframes/lsanborn0--p07_bollerslev_todorov_2011/monitor_history.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:p_daily_realized](../dataframes/lsanborn0--p07_bollerslev_todorov_2011/p_daily_realized.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:p_daily_realized_update](../dataframes/lsanborn0--p07_bollerslev_todorov_2011/p_daily_realized_update.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:p_increments](../dataframes/lsanborn0--p07_bollerslev_todorov_2011/p_increments.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:p_tail_sensitivity](../dataframes/lsanborn0--p07_bollerslev_todorov_2011/p_tail_sensitivity.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:p_tod_factor](../dataframes/lsanborn0--p07_bollerslev_todorov_2011/p_tod_factor.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:p_tod_factor_update](../dataframes/lsanborn0--p07_bollerslev_todorov_2011/p_tod_factor_update.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:risk_neutral_measures](../dataframes/lsanborn0--p07_bollerslev_todorov_2011/risk_neutral_measures.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:risk_neutral_measures_update](../dataframes/lsanborn0--p07_bollerslev_todorov_2011/risk_neutral_measures_update.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:table1_jump_intensities](../dataframes/lsanborn0--p07_bollerslev_todorov_2011/table1_jump_intensities.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:table1_jump_intensities_update](../dataframes/lsanborn0--p07_bollerslev_todorov_2011/table1_jump_intensities_update.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:table5_monte_carlo](../dataframes/lsanborn0--p07_bollerslev_todorov_2011/table5_monte_carlo.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:table7_q_tail_parameters](../dataframes/lsanborn0--p07_bollerslev_todorov_2011/table7_q_tail_parameters.md)<br>  |


**Build Commands:**
```
doit
```
