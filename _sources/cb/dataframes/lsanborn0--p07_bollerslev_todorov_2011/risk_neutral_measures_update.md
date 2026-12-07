# Dataframe: `lsanborn0/p07_bollerslev_todorov_2011:risk_neutral_measures_update` - Update: daily risk-neutral measures (2009 onward)


```{raw} html
<p class="cb-freshness">Data updated <time class="cb-relative-time" datetime="2026-12-07T02:39:39+00:00" title="2026-12-07 02:39 UTC">2026-12-07</time></p>
```


One row per option day, January 2, 2009 to `UPDATE_END_DATE` (settings.py), built
exactly as the replication's file (same expiry rule, same moneyness levels), from
standard AM-settled SPX monthlies (SPXW weeklies and dailies are excluded in the
pull's SQL). `doit update` builds it; the replication's file is unchanged.

- `exdate`, `bus_days_to_settlement`, `cal_days_to_expiry`: the selected expiry.
- `forward`: OptionMetrics' forward price for that expiry.
- `RT`, `LT`: right and left tail measures at k = 1.1 and 0.9 (annualized).
- `QV`: risk-neutral quadratic variation (annualized).
- `n_puts`, `n_calls`: OTM options used that day.



## DataFrame Glimpse

```text
Rows: 4191
Columns: 10
$ date                   <datetime[ns]> 2009-01-02 00:00:00, 2009-01-05 00:00:00, 2009-01-06 00:00:00, 2009-01-07 00:00:00, 2009-01-08 00:00:00
$ exdate                 <datetime[ns]> 2009-01-17 00:00:00, 2009-01-17 00:00:00, 2009-01-17 00:00:00, 2009-01-17 00:00:00, 2009-01-17 00:00:00
$ bus_days_to_settlement          <i64> 9, 8, 7, 6, 5
$ cal_days_to_expiry              <i64> 15, 12, 11, 10, 9
$ forward                         <f64> 931.300331, 926.982691, 934.270802, 906.250554, 909.367292
$ RT                              <f64> 0.034310622305007074, 0.03856054627580316, 0.03114630403661025, 0.046485000881269355, 0.03546602455177252
$ LT                              <f64> 0.11874718952294379, 0.11971830752061573, 0.10865140526947344, 0.15952612687650478, 0.13959030127847244
$ QV                              <f64> 0.14754984752189124, 0.155590918505959, 0.14685764626526432, 0.20326226243364767, 0.189193028082708
$ n_puts                          <i64> 62, 62, 57, 63, 59
$ n_calls                         <i64> 33, 31, 33, 35, 34


```



## Provenance



What this is, where it is, what made it and from what, as `index.json` records it.

| | |
|--------------------------------|--------------------------------------------------------------------------------------|
| What                           | Dataframe `lsanborn0/p07_bollerslev_todorov_2011:risk_neutral_measures_update`, of pipeline `lsanborn0/p07_bollerslev_todorov_2011`     |
| Where                          | `./_data/risk_neutral_measures_update.parquet`                                                                 |
| Content                        | `sha256:287f7bf2781edaa9267941437835511f808451eb4fef992ee2c43b4bc810f313` · 220,983 bytes · 4,191 rows · 10 columns                                                               |
| Built by                       | `doit` in `lsanborn0/p07_bollerslev_todorov_2011`                                 |
| Series                         | 9 columns documented                                             |



**Used by:** `lsanborn0/p07_bollerslev_todorov_2011:chart/figure1_update`



## Dataframe Manifest

| Dataframe Name                 | Update: daily risk-neutral measures (2009 onward)                                                          |
|--------------------------------|--------------------------------------------------------------------------------------|
| Dataframe ID                   | [risk_neutral_measures_update](../lsanborn0--p07_bollerslev_todorov_2011/risk_neutral_measures_update.md)                                       |
| Sources                        | OptionMetrics IvyDB US (SPX options, forwards, zero curve)                                          |
| Providers                      | Wharton Research Data Services (WRDS)                                        |
| Provider Links                 | https://wrds-www.wharton.upenn.edu/                                   |
| Tags                           | Update, Q Side, Figure 1                                             |
| Access Types                   | University subscription                                      |
| How is data pulled?            | src/pull_optionmetrics.py update, src/clean_optionmetrics.py update, src/risk_neutral_measures.py update                                                   |
| Data available up to (min)     | 2025-08-29 00:00:00                                                             |
| Data available up to (max)     | 2025-08-29 00:00:00                                                             |
| Dataframe Path                 | `./_data/risk_neutral_measures_update.parquet`                                                        |


**Linked Charts:**


- [lsanborn0/p07_bollerslev_todorov_2011:chart/figure1_update](../../charts/lsanborn0--p07_bollerslev_todorov_2011.figure1_update.md)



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

