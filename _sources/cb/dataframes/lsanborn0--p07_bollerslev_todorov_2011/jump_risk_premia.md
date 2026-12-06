# Dataframe: `lsanborn0/p07_bollerslev_todorov_2011:jump_risk_premia` - Figure 2: daily jump risk premia


```{raw} html
<p class="cb-freshness">Data updated <time class="cb-relative-time" datetime="2026-12-06T22:23:41+00:00" title="2026-12-06 22:23 UTC">2026-12-06</time></p>
```


One row per option day, January 1996 to December 2008. Annualized decimals
(0.05 = 5% a year for ERP(k)).

For each premium (`erp`: payoff e^x - 1; `vrp`: payoff x^2) and tail (`left`:
jumps below -10%; `right`: above +10%):

- `<premium>_q_<tail>`: the Q part, that day's RT^Q or LT^Q times a ratio of
  integrals over Table 7's tail (eq. 19 / working paper 2.6).
- `<premium>_p_<tail>`: the P part, the P tail (estimate_p_tails.py) times the
  expected jump rate from the VAR(22) volatility forecast (`expected_cv_avg`).
- `<premium>_<tail>`: P part minus Q part.
- `<premium>`: the sum of the two tails; missing before the TAQ data start (Sep 2003).
- `<premium>_options_only`: the same with the P part set to 0, on every day since 1996.
- `*_ma22`: 22-day moving averages, as plotted (the paper's footnote 32).
- `RT`, `LT`: the option measures used (from `risk_neutral_measures`).

The P part is under 0.1% of the Q part, so ERP(k) and VRP(k) are set by option
prices; the options-only series is what we compare with the paper over 1996-2007.



## DataFrame Glimpse

```text
Rows: 3272
Columns: 24
$ date                  <datetime[ns]> 1996-01-04 00:00:00, 1996-01-05 00:00:00, 1996-01-08 00:00:00, 1996-01-09 00:00:00, 1996-01-10 00:00:00
$ RT                             <f64> 3.64162993972043e-06, 6.93134928559954e-06, 1.33467050615043e-07, 3.0800857911260875e-05, 8.83310241812831e-06
$ LT                             <f64> 0.00840764600606429, 0.00869863692701435, 0.005384421655398933, 0.016211252847442976, 0.014374520295678615
$ expected_cv_avg                <f64> null, null, null, null, null
$ erp_q_left                     <f64> -0.02400516983234035, -0.0248359953062051, -0.01537338229910654, -0.04628571154365796, -0.0410415472662979
$ erp_p_left                     <f64> null, null, null, null, null
$ erp_left                       <f64> null, null, null, null, null
$ erp_q_right                    <f64> 1.6398838951843e-05, 3.121296851547884e-05, 6.010233616932525e-07, 0.000138701163167651, 3.97768654140463e-05
$ erp_p_right                    <f64> null, null, null, null, null
$ erp_right                      <f64> null, null, null, null, null
$ erp                            <f64> null, null, null, null, null
$ erp_options_only               <f64> 0.0239887709933885, 0.024804782337689613, 0.015372781275744846, 0.0461470103804903, 0.041001770400883854
$ erp_ma22                       <f64> null, null, null, null, null
$ erp_options_only_ma22          <f64> null, null, null, null, null
$ vrp_q_left                     <f64> 0.00556369016200079, 0.00575625099566977, 0.003563096468452572, 0.010727662405858917, 0.00951221984070962
$ vrp_p_left                     <f64> null, null, null, null, null
$ vrp_left                       <f64> null, null, null, null, null
$ vrp_q_right                    <f64> 1.9473505691265e-06, 3.706518015161927e-06, 7.1371100654668e-08, 1.6470665382238978e-05, 4.723474736813966e-06
$ vrp_p_right                    <f64> null, null, null, null, null
$ vrp_right                      <f64> null, null, null, null, null
$ vrp                            <f64> null, null, null, null, null
$ vrp_options_only               <f64> -0.0055656375125699145, -0.00575995751368493, -0.0035631678395532263, -0.010744133071241155, -0.00951694331544644
$ vrp_ma22                       <f64> null, null, null, null, null
$ vrp_options_only_ma22          <f64> null, null, null, null, null


```



## Provenance



What this is, where it is, what made it and from what, as `index.json` records it.

| | |
|--------------------------------|--------------------------------------------------------------------------------------|
| What                           | Dataframe `lsanborn0/p07_bollerslev_todorov_2011:jump_risk_premia`, of pipeline `lsanborn0/p07_bollerslev_todorov_2011`     |
| Where                          | `./_data/jump_risk_premia.parquet`                                                                 |
| Content                        | `sha256:bf250ba08dc4616477f87b26c8f65d7611a22ca2a132befaeafc30668fb8f998` · 491,823 bytes · 3,272 rows · 24 columns                                                               |
| Built by                       | `doit` in `lsanborn0/p07_bollerslev_todorov_2011`                                 |
| Series                         | 23 columns documented                                             |



**Used by:** `lsanborn0/p07_bollerslev_todorov_2011:chart/figure2_jump_risk_premia`, `lsanborn0/p07_bollerslev_todorov_2011:chart/figure2_paper_window`



## Dataframe Manifest

| Dataframe Name                 | Figure 2: daily jump risk premia                                                          |
|--------------------------------|--------------------------------------------------------------------------------------|
| Dataframe ID                   | [jump_risk_premia](../lsanborn0--p07_bollerslev_todorov_2011/jump_risk_premia.md)                                       |
| Sources                        | OptionMetrics IvyDB US (SPX options), WRDS Daily TAQ (SPY trades), CRSP daily stock file (SPY dividends)                                          |
| Providers                      | Wharton Research Data Services (WRDS), Wharton Research Data Services (WRDS), Wharton Research Data Services (WRDS)                                        |
| Provider Links                 | https://wrds-www.wharton.upenn.edu/, https://wrds-www.wharton.upenn.edu/, https://wrds-www.wharton.upenn.edu/                                   |
| Tags                           | Risk Premia, Jumps, P And Q, Figure 2                                             |
| Access Types                   | University subscription,University subscription,University subscription                                      |
| How is data pulled?            | src/jump_risk_premia.py (from risk_neutral_measures, Table 7, the P tails and the VAR forecasts)                                                   |
| Data available up to (min)     | 2008-12-31 00:00:00                                                             |
| Data available up to (max)     | 2008-12-31 00:00:00                                                             |
| Dataframe Path                 | `./_data/jump_risk_premia.parquet`                                                        |


**Linked Charts:**


- [lsanborn0/p07_bollerslev_todorov_2011:chart/figure2_jump_risk_premia](../../charts/lsanborn0--p07_bollerslev_todorov_2011.figure2_jump_risk_premia.md)

- [lsanborn0/p07_bollerslev_todorov_2011:chart/figure2_paper_window](../../charts/lsanborn0--p07_bollerslev_todorov_2011.figure2_paper_window.md)



## Pipeline Manifest

| Pipeline Name                   | Tails, Fears, and Risk Premia                       |
|---------------------------------|--------------------------------------------------------|
| Pipeline ID                     | [lsanborn0/p07_bollerslev_todorov_2011](../../../index.md)              |
| Maintainer                      | Landin Sanborn, James Rosenberger, Henry Felgenhauer, Shawn You               |
| Contributors                    | Landin Sanborn, James Rosenberger, Henry Felgenhauer, Shawn You |
| Repository                     | https://github.com/lsanborn0/p07_bollerslev_todorov_2011                  |
| OS Compatibility                | Windows, Linux, macOS |
| Linked Dataframes               |  [lsanborn0/p07_bollerslev_todorov_2011:jump_risk_premia](../../dataframes/lsanborn0--p07_bollerslev_todorov_2011/jump_risk_premia.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:jump_risk_premia_update](../../dataframes/lsanborn0--p07_bollerslev_todorov_2011/jump_risk_premia_update.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:jump_risk_premia_update_reestimated](../../dataframes/lsanborn0--p07_bollerslev_todorov_2011/jump_risk_premia_update_reestimated.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:p_daily_realized](../../dataframes/lsanborn0--p07_bollerslev_todorov_2011/p_daily_realized.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:p_daily_realized_update](../../dataframes/lsanborn0--p07_bollerslev_todorov_2011/p_daily_realized_update.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:p_increments](../../dataframes/lsanborn0--p07_bollerslev_todorov_2011/p_increments.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:p_tail_sensitivity](../../dataframes/lsanborn0--p07_bollerslev_todorov_2011/p_tail_sensitivity.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:p_tod_factor](../../dataframes/lsanborn0--p07_bollerslev_todorov_2011/p_tod_factor.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:p_tod_factor_update](../../dataframes/lsanborn0--p07_bollerslev_todorov_2011/p_tod_factor_update.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:risk_neutral_measures](../../dataframes/lsanborn0--p07_bollerslev_todorov_2011/risk_neutral_measures.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:risk_neutral_measures_update](../../dataframes/lsanborn0--p07_bollerslev_todorov_2011/risk_neutral_measures_update.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:table1_jump_intensities](../../dataframes/lsanborn0--p07_bollerslev_todorov_2011/table1_jump_intensities.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:table1_jump_intensities_update](../../dataframes/lsanborn0--p07_bollerslev_todorov_2011/table1_jump_intensities_update.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:table5_monte_carlo](../../dataframes/lsanborn0--p07_bollerslev_todorov_2011/table5_monte_carlo.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:table7_q_tail_parameters](../../dataframes/lsanborn0--p07_bollerslev_todorov_2011/table7_q_tail_parameters.md)<br>  |


**Build Commands:**
```
doit
```

