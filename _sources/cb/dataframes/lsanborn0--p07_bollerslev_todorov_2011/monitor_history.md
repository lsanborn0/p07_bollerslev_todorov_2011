# Dataframe: `lsanborn0/p07_bollerslev_todorov_2011:monitor_history` - Live monitor: Investor Fears Index history


```{raw} html
<p class="cb-freshness">Data updated <time class="cb-relative-time" datetime="2026-12-07T07:56:11+00:00" title="2026-12-07 07:56 UTC">2026-12-07</time></p>
```


One row per NYSE session with a usable index value. The nightly workflow appends
new sessions to the `monitor_history` branch; this file is the build from `doit
fill_history`, through LIVE_BACKFILL_END_DATE.

- `fi`: the Investor Fears Index of eq. 32, VRP^- - VRP^+ = (P left - Q left) - (P right - Q right).
- `fi_ma22`: its 22-day moving average.
- `LT`, `RT`, `QV`: risk-neutral left and right tail measures and variance (E-mini options).
- `exdate`, `bus_days_to_settlement`: the option expiry used and its business-time horizon.
- `vrp_q_left`, `vrp_p_left`, `vrp_q_right`, `vrp_p_right`: the Q and P parts of each tail's premium.
- `expected_cv_avg`, `cv`, `rjv`, `ljv`, `r_on_sq`: the VAR forecast and the day's E-mini realized measures.
- The P parameters are fixed 2003-2008 estimates (`data_manual/monitor_parameters.json`).

Sessions that could not be scored are listed in `monitor_excluded_days.csv`.



## DataFrame Glimpse

```text
Rows: 339
Columns: 17
$ date                   <str> '2025-08-01', '2025-08-04', '2025-08-05', '2025-08-06', '2025-08-07'
$ exdate                 <str> '2025-08-29', '2025-08-29', '2025-08-29', '2025-08-29', '2025-08-29'
$ bus_days_to_settlement <i64> 20, 19, 18, 17, 16
$ RT                     <f64> 0.000473723711188187, 0.00032819224608565635, 0.000370090015200163, 0.000291544816045919, 0.00041008750604510535
$ LT                     <f64> 0.03442329746635904, 0.020867017625525817, 0.02051691239869127, 0.0172425196297001, 0.0164588141804998
$ QV                     <f64> 0.04158685567154646, 0.0283571150744835, 0.02944826097621187, 0.025601738471469914, 0.02607488844288905
$ expected_cv_avg        <f64> 0.7057073243590416, 0.681575728729767, 0.679289689289008, 0.6800285205244245, 0.723216477536219
$ vrp_q_left             <f64> 0.022779332207738815, 0.01380857621618404, 0.013576896979831863, 0.0114100946641513, 0.010891484069167035
$ vrp_p_left             <f64> 5.989383699528085e-08, 5.52551253620077e-08, 5.48156899466759e-08, 5.495771226046743e-08, 6.325954532967726e-08
$ vrp_q_right            <f64> 0.0002533223182644026, 0.00017549980854091767, 0.00019790451354411993, 0.00015590270643932823, 0.0002192930505041687
$ vrp_p_right            <f64> 8.81448093219958e-06, 8.13732939365276e-06, 8.07318133033072e-06, 8.09391351544912e-06, 9.30580153091683e-06
$ fi                     <f64> -0.02253476447656962, -0.013641158481911414, -0.013387010831928127, -0.011262230913515164, -0.010681433560648454
$ fi_ma22                <f64> null, null, null, null, null
$ cv                     <f64> 3.2338539798730855e-05, 1.4991347022999386e-05, 1.849980087090667e-05, 1.9787197684317638e-05, 2.768350797738796e-05
$ rjv                    <f64> 8.582531035615134e-06, 0.0, 1.801863452578342e-06, 5.050867280098876e-06, 6.877457761416282e-06
$ ljv                    <f64> 1.2062157729097613e-05, 0.0, 3.56138765210391e-06, 3.14383056140237e-06, 8.92985241894285e-06
$ r_on_sq                <f64> 0.00014421211363582222, 5.6996531701817924e-05, 8.170862249431087e-07, 2.2495272339691817e-06, 4.26771493083404e-05


```



## Provenance



What this is, where it is, what made it and from what, as `index.json` records it.

| | |
|--------------------------------|--------------------------------------------------------------------------------------|
| What                           | Dataframe `lsanborn0/p07_bollerslev_todorov_2011:monitor_history`, of pipeline `lsanborn0/p07_bollerslev_todorov_2011`     |
| Where                          | `./_output/monitor_history.csv`                                                                 |
| Content                        | `sha256:e834f32824f6133b7006134765d3d1707a14c9f7ab51027ea8b4c395a010c42d` · 103,783 bytes · 339 rows · 17 columns                                                               |
| Built by                       | `doit` in `lsanborn0/p07_bollerslev_todorov_2011`                                 |
| Series                         | 16 columns documented                                             |



**Used by:** `lsanborn0/p07_bollerslev_todorov_2011:chart/monitor_index`, `lsanborn0/p07_bollerslev_todorov_2011:chart/monitor_validation`



## Dataframe Manifest

| Dataframe Name                 | Live monitor: Investor Fears Index history                                                          |
|--------------------------------|--------------------------------------------------------------------------------------|
| Dataframe ID                   | [monitor_history](../lsanborn0--p07_bollerslev_todorov_2011/monitor_history.md)                                       |
| Sources                        | Databento CME Globex MDP 3.0 (E-mini S&P 500 options and futures), FRED (1- and 3-month Treasury yields)                                          |
| Providers                      | Databento, Federal Reserve Bank of St. Louis (FRED)                                        |
| Provider Links                 | https://databento.com/, https://fred.stlouisfed.org/                                   |
| Tags                           | Live Monitor, Investor Fears Index, Q Side, P Side                                             |
| Access Types                   | Course subscription,Public                                      |
| How is data pulled?            | src/pull_databento.py, src/pull_databento_futures.py, src/pull_fred.py, src/monitor_measures.py (nightly: src/update_monitor.py)                                                   |
| Data available up to (min)     | 2026-12-04 00:00:00                                                             |
| Data available up to (max)     | 2026-12-04 00:00:00                                                             |
| Dataframe Path                 | `./_output/monitor_history.csv`                                                        |


**Linked Charts:**


- [lsanborn0/p07_bollerslev_todorov_2011:chart/monitor_index](../../charts/lsanborn0--p07_bollerslev_todorov_2011.monitor_index.md)

- [lsanborn0/p07_bollerslev_todorov_2011:chart/monitor_validation](../../charts/lsanborn0--p07_bollerslev_todorov_2011.monitor_validation.md)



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

