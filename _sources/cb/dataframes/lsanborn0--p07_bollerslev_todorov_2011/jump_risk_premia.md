# Dataframe: `lsanborn0/p07_bollerslev_todorov_2011:jump_risk_premia` - Figure 2: daily jump risk premia


```{raw} html
<p class="cb-freshness">Data updated <time class="cb-relative-time" datetime="2026-12-07T02:33:24+00:00" title="2026-12-07 02:33 UTC">2026-12-07</time></p>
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
$ RT                             <f64> 3.6416299397181686e-06, 6.931349285599696e-06, 1.334670506149272e-07, 3.080085791124695e-05, 8.83310241812977e-06
$ LT                             <f64> 0.00840764600606422, 0.0086986369270146, 0.0053844216553988, 0.016211252847443083, 0.014374520295677868
$ expected_cv_avg                <f64> null, null, null, null, null
$ erp_q_left                     <f64> -0.0240051698323398, -0.024835995306205436, -0.015373382299105938, -0.04628571154365762, -0.0410415472662952
$ erp_p_left                     <f64> null, null, null, null, null
$ erp_left                       <f64> null, null, null, null, null
$ erp_q_right                    <f64> 1.639883895183298e-05, 3.121296851547986e-05, 6.01023361692737e-07, 0.00013870116316758968, 3.977686541405328e-05
$ erp_p_right                    <f64> null, null, null, null, null
$ erp_right                      <f64> null, null, null, null, null
$ erp                            <f64> null, null, null, null, null
$ erp_options_only               <f64> 0.023988770993387972, 0.024804782337689957, 0.015372781275744245, 0.04614701038049003, 0.04100177040088114
$ erp_ma22                       <f64> null, null, null, null, null
$ erp_options_only_ma22          <f64> null, null, null, null, null
$ vrp_q_left                     <f64> 0.00556369016200093, 0.005756250995670127, 0.003563096468452605, 0.010727662405859355, 0.00951221984070946
$ vrp_p_left                     <f64> null, null, null, null, null
$ vrp_left                       <f64> null, null, null, null, null
$ vrp_q_right                    <f64> 1.9473505691253e-06, 3.70651801516203e-06, 7.13711006546064e-08, 1.647066538223162e-05, 4.72347473681477e-06
$ vrp_p_right                    <f64> null, null, null, null, null
$ vrp_right                      <f64> null, null, null, null, null
$ vrp                            <f64> null, null, null, null, null
$ vrp_options_only               <f64> -0.005565637512570057, -0.00575995751368529, -0.00356316783955326, -0.010744133071241587, -0.00951694331544627
$ vrp_ma22                       <f64> null, null, null, null, null
$ vrp_options_only_ma22          <f64> null, null, null, null, null


```



## Provenance



What this is, where it is, what made it and from what, as `index.json` records it.

| | |
|--------------------------------|--------------------------------------------------------------------------------------|
| What                           | Dataframe `lsanborn0/p07_bollerslev_todorov_2011:jump_risk_premia`, of pipeline `lsanborn0/p07_bollerslev_todorov_2011`     |
| Where                          | `./_data/jump_risk_premia.parquet`                                                                 |
| Content                        | `sha256:9b799712542cf958ccf5d357bece7e17a990b0f658e18cd4deaf1c3a505a2afd` · 491,823 bytes · 3,272 rows · 24 columns                                                               |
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
| Pipeline Web Page               | <a href="file:///Users/jamesrosenberger/Desktop/FINM32800/p07_bollerslev_todorov_2011/docs/index.html">Pipeline Web Page</a> |
| OS Compatibility                | Windows, Linux, macOS |
| Linked Dataframes               |  [lsanborn0/p07_bollerslev_todorov_2011:bpq_sp500_rv_5min](../../dataframes/lsanborn0--p07_bollerslev_todorov_2011/bpq_sp500_rv_5min.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:crsp_spy_daily](../../dataframes/lsanborn0--p07_bollerslev_todorov_2011/crsp_spy_daily.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:fred_vix](../../dataframes/lsanborn0--p07_bollerslev_todorov_2011/fred_vix.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:jump_risk_premia](../../dataframes/lsanborn0--p07_bollerslev_todorov_2011/jump_risk_premia.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:jump_risk_premia_update](../../dataframes/lsanborn0--p07_bollerslev_todorov_2011/jump_risk_premia_update.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:jump_risk_premia_update_reestimated](../../dataframes/lsanborn0--p07_bollerslev_todorov_2011/jump_risk_premia_update_reestimated.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:monitor_history](../../dataframes/lsanborn0--p07_bollerslev_todorov_2011/monitor_history.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:optionmetrics_spx_forwards](../../dataframes/lsanborn0--p07_bollerslev_todorov_2011/optionmetrics_spx_forwards.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:optionmetrics_spx_index](../../dataframes/lsanborn0--p07_bollerslev_todorov_2011/optionmetrics_spx_index.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:optionmetrics_spx_options](../../dataframes/lsanborn0--p07_bollerslev_todorov_2011/optionmetrics_spx_options.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:optionmetrics_zero_curve](../../dataframes/lsanborn0--p07_bollerslev_todorov_2011/optionmetrics_zero_curve.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:p_daily_realized](../../dataframes/lsanborn0--p07_bollerslev_todorov_2011/p_daily_realized.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:p_daily_realized_update](../../dataframes/lsanborn0--p07_bollerslev_todorov_2011/p_daily_realized_update.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:p_increments](../../dataframes/lsanborn0--p07_bollerslev_todorov_2011/p_increments.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:p_tail_sensitivity](../../dataframes/lsanborn0--p07_bollerslev_todorov_2011/p_tail_sensitivity.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:p_tod_factor](../../dataframes/lsanborn0--p07_bollerslev_todorov_2011/p_tod_factor.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:p_tod_factor_update](../../dataframes/lsanborn0--p07_bollerslev_todorov_2011/p_tod_factor_update.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:risk_neutral_measures](../../dataframes/lsanborn0--p07_bollerslev_todorov_2011/risk_neutral_measures.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:risk_neutral_measures_update](../../dataframes/lsanborn0--p07_bollerslev_todorov_2011/risk_neutral_measures_update.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:spx_options_clean](../../dataframes/lsanborn0--p07_bollerslev_todorov_2011/spx_options_clean.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:spy_bars_5min](../../dataframes/lsanborn0--p07_bollerslev_todorov_2011/spy_bars_5min.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:table1_jump_intensities](../../dataframes/lsanborn0--p07_bollerslev_todorov_2011/table1_jump_intensities.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:table1_jump_intensities_update](../../dataframes/lsanborn0--p07_bollerslev_todorov_2011/table1_jump_intensities_update.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:table5_monte_carlo](../../dataframes/lsanborn0--p07_bollerslev_todorov_2011/table5_monte_carlo.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:table7_q_tail_parameters](../../dataframes/lsanborn0--p07_bollerslev_todorov_2011/table7_q_tail_parameters.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:taq_spy_bars_raw](../../dataframes/lsanborn0--p07_bollerslev_todorov_2011/taq_spy_bars_raw.md)<br>  |


**Build Commands:**
```
doit
```

