# Dataframe: `lsanborn0/p07_bollerslev_todorov_2011:jump_risk_premia_update` - Update: ERP(k) and VRP(k), parameters fixed


```{raw} html
<p class="cb-freshness">Data updated <time class="cb-relative-time" datetime="2026-12-07T02:39:51+00:00" title="2026-12-07 02:39 UTC">2026-12-07</time></p>
```


Same columns as the replication's premia. The Q tails (Table 7, Jan 1996 - Jun
2007), the P tails (Sep 2003 - Dec 2008) and the VAR for expected continuous
variation keep the replication's estimates, so the update days are out of
sample, the paper's own convention. Rows start on the update's first option
day; the 22-day averages reach back into December 2008.



## DataFrame Glimpse

```text
Rows: 4191
Columns: 24
$ date                  <datetime[ns]> 2009-01-02 00:00:00, 2009-01-05 00:00:00, 2009-01-06 00:00:00, 2009-01-07 00:00:00, 2009-01-08 00:00:00
$ RT                             <f64> 0.034310622305007074, 0.03856054627580316, 0.03114630403661025, 0.046485000881269355, 0.03546602455177252
$ LT                             <f64> 0.11874718952294379, 0.11971830752061573, 0.10865140526947344, 0.15952612687650478, 0.13959030127847244
$ expected_cv_avg                <f64> 0.5774070738560435, 0.631311042772443, 0.7895198068140156, 0.495112465406807, 0.521763341051075
$ erp_q_left                     <f64> -0.3390421587154457, -0.34181485543038137, -0.31021708503603335, -0.4554725265078715, -0.3985525659287155
$ erp_p_left                     <f64> -2.715301353690808e-07, -3.513888306249362e-07, -5.85775012725854e-07, -1.4961072591817338e-07, -1.8909398103206154e-07
$ erp_left                       <f64> 0.3390418871853103, 0.3418145040415507, 0.31021649926102063, 0.4554723768971456, 0.3985523768347345
$ erp_q_right                    <f64> 0.15450619058797727, 0.1736442743329756, 0.14025676202583223, 0.209329354093224, 0.1597091507137826
$ erp_p_right                    <f64> 4.456183410982718e-05, 5.748859432876926e-05, 9.54287831202922e-05, 2.4826688588634337e-05, 3.121785951730197e-05
$ erp_right                      <f64> -0.15446162875386743, -0.17358678573864683, -0.140161333242712, -0.20930452740463532, -0.15967793285426532
$ erp                            <f64> 0.18458025843144288, 0.1682277183029039, 0.1700551660183087, 0.24616784949251028, 0.23887444398046917
$ erp_options_only               <f64> 0.18453596812746842, 0.16817058109740576, 0.16996032301020111, 0.24614317241464756, 0.2388434152149329
$ erp_ma22                       <f64> 0.080205096851095, 0.0939848362591922, 0.10158901543568775, 0.11736492929863047, 0.12468817367564448
$ erp_options_only_ma22          <f64> 0.07979000104329484, 0.09359346225394725, 0.10122908040517715, 0.117043132892217, 0.124410185923299
$ vrp_q_left                     <f64> 0.07857996990329236, 0.0792225992011829, 0.07189916822726995, 0.1055650942064821, 0.0923727266078537
$ vrp_p_left                     <f64> 3.52311936608781e-08, 4.559290601460924e-08, 7.600465004370895e-08, 1.9412079073297322e-08, 2.453505448591021e-08
$ vrp_left                       <f64> -0.0785799346720987, -0.0792225536082769, -0.0718990922226199, -0.105565074794403, -0.0923727020727992
$ vrp_q_right                    <f64> 0.01834750125046194, 0.020620135208405926, 0.016655391650403834, 0.024857713282348412, 0.01896534909882994
$ vrp_p_right                    <f64> 5.2142750710233875e-06, 6.72686280232285e-06, 1.116632505870093e-05, 2.905023682030822e-06, 3.652868197718112e-06
$ vrp_right                      <f64> -0.018342286975390917, -0.0206134083456036, -0.01664422532534513, -0.024854808258666383, -0.018961696230632222
$ vrp                            <f64> -0.0969222216474896, -0.0998359619538805, -0.08854331754796504, -0.1304198830530694, -0.11133439830343145
$ vrp_options_only               <f64> -0.0969274711537543, -0.09984273440958885, -0.0885545598776738, -0.1304228074888305, -0.11133807570668365
$ vrp_ma22                       <f64> -0.2597200453632875, -0.24339487412404284, -0.22923672150764515, -0.213178290737298, -0.2015303896937784
$ vrp_options_only_ma22          <f64> -0.25976925239773235, -0.24344126903247132, -0.22927938944977033, -0.2132164374961447, -0.20156334310968418


```



## Provenance



What this is, where it is, what made it and from what, as `index.json` records it.

| | |
|--------------------------------|--------------------------------------------------------------------------------------|
| What                           | Dataframe `lsanborn0/p07_bollerslev_todorov_2011:jump_risk_premia_update`, of pipeline `lsanborn0/p07_bollerslev_todorov_2011`     |
| Where                          | `./_data/jump_risk_premia_update.parquet`                                                                 |
| Content                        | `sha256:24dd2fc09f174c98904577aa82525ee2382272f862d329eda6a69550ac5d99c7` · 944,833 bytes · 4,191 rows · 24 columns                                                               |
| Built by                       | `doit` in `lsanborn0/p07_bollerslev_todorov_2011`                                 |
| Series                         | 23 columns documented                                             |



**Used by:** `lsanborn0/p07_bollerslev_todorov_2011:chart/figure2_update`



## Dataframe Manifest

| Dataframe Name                 | Update: ERP(k) and VRP(k), parameters fixed                                                          |
|--------------------------------|--------------------------------------------------------------------------------------|
| Dataframe ID                   | [jump_risk_premia_update](../lsanborn0--p07_bollerslev_todorov_2011/jump_risk_premia_update.md)                                       |
| Sources                        | OptionMetrics IvyDB US (SPX options), WRDS Daily TAQ (SPY trades)                                          |
| Providers                      | Wharton Research Data Services (WRDS), Wharton Research Data Services (WRDS)                                        |
| Provider Links                 | https://wrds-www.wharton.upenn.edu/, https://wrds-www.wharton.upenn.edu/                                   |
| Tags                           | Update, Figure 2, Jump Risk Premia                                             |
| Access Types                   | University subscription,University subscription                                      |
| How is data pulled?            | src/jump_risk_premia.py update                                                   |
| Data available up to (min)     | 2025-08-29 00:00:00                                                             |
| Data available up to (max)     | 2025-08-29 00:00:00                                                             |
| Dataframe Path                 | `./_data/jump_risk_premia_update.parquet`                                                        |


**Linked Charts:**


- [lsanborn0/p07_bollerslev_todorov_2011:chart/figure2_update](../../charts/lsanborn0--p07_bollerslev_todorov_2011.figure2_update.md)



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

