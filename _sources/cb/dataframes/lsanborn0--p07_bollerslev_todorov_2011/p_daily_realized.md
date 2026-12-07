# Dataframe: `lsanborn0/p07_bollerslev_todorov_2011:p_daily_realized` - P panel: daily realized measures


```{raw} html
<p class="cb-freshness">Data updated <time class="cb-relative-time" datetime="2026-12-07T02:33:16+00:00" title="2026-12-07 02:33 UTC">2026-12-07</time></p>
```


One row per trading day, September 10, 2003 to December 31, 2008.

- `rv`: realized variance, the sum of squared 5-minute returns.
- `cv`, `rjv`, `ljv`: continuous, right-jump and left-jump variation; rv = cv + rjv + ljv.
- `n_increments`: 80 on a full day, 44 after an early close (79 on 2005-06-01).
- `early_close`: the day closed early; its measures cover the hours it traded.
- `r_on`, `r_on_sq`: overnight log return from the previous day's last price to
  today's 09:35 price, with SPY's dividend added back on ex-dates (from CRSP);
  missing on the first day.
- `n_jump_pos`, `n_jump_neg`: increments above +alpha and below -alpha.
- `n_trades`, `n_filled_bars`: trades in the day, and bars with no trades (whose price is carried forward), over all of the day's bars including the 09:30-09:35 bar that sets the first price.



## DataFrame Glimpse

```text
Rows: 1338
Columns: 13
$ date          <datetime[ns]> 2003-09-10 00:00:00, 2003-09-11 00:00:00, 2003-09-12 00:00:00, 2003-09-15 00:00:00, 2003-09-16 00:00:00
$ rv                     <f64> 5.890174280864247e-05, 4.030231294189624e-05, 5.113576650105728e-05, 3.32598501872947e-05, 2.5217736047479184e-05
$ cv                     <f64> 5.890174280864247e-05, 4.030231294189624e-05, 4.603368720819637e-05, 3.32598501872947e-05, 2.5217736047479184e-05
$ rjv                    <f64> 0.0, 0.0, 5.1020792928609045e-06, 0.0, 0.0
$ ljv                    <f64> 0.0, 0.0, 0.0, 0.0, 0.0
$ n_increments           <i64> 80, 80, 80, 80, 80
$ early_close           <bool> False, False, False, False, False
$ r_on                   <f64> null, 0.0029377224417865833, -0.0034275115570201464, 0.00048782868424446235, 0.00342348845152074
$ r_on_sq                <f64> null, 8.63021314497653e-06, 1.1747835473506668e-05, 2.3797682517168335e-07, 1.1720273177695872e-05
$ n_jump_pos             <i64> 0, 0, 1, 0, 0
$ n_jump_neg             <i64> 0, 0, 0, 0, 0
$ n_trades               <i64> 25295, 21951, 25421, 15291, 18580
$ n_filled_bars          <i64> 0, 0, 0, 0, 0


```



## Provenance



What this is, where it is, what made it and from what, as `index.json` records it.

| | |
|--------------------------------|--------------------------------------------------------------------------------------|
| What                           | Dataframe `lsanborn0/p07_bollerslev_todorov_2011:p_daily_realized`, of pipeline `lsanborn0/p07_bollerslev_todorov_2011`     |
| Where                          | `./_data/p_panel/daily_realized.parquet`                                                                 |
| Content                        | `sha256:72b6fbcf122dbd46e7a3294671a1699551a9dabfef8c8009cb0f03a69e90d2e2` · 90,411 bytes · 1,338 rows · 13 columns                                                               |
| Built by                       | `doit` in `lsanborn0/p07_bollerslev_todorov_2011`                                 |
| Series                         | 12 columns documented                                             |



**Used by:** `lsanborn0/p07_bollerslev_todorov_2011:chart/p_panel_coverage`



## Dataframe Manifest

| Dataframe Name                 | P panel: daily realized measures                                                          |
|--------------------------------|--------------------------------------------------------------------------------------|
| Dataframe ID                   | [p_daily_realized](../lsanborn0--p07_bollerslev_todorov_2011/p_daily_realized.md)                                       |
| Sources                        | WRDS Daily TAQ (SPY trades), CRSP daily stock file (SPY dividends)                                          |
| Providers                      | Wharton Research Data Services (WRDS), Wharton Research Data Services (WRDS)                                        |
| Provider Links                 | https://wrds-www.wharton.upenn.edu/, https://wrds-www.wharton.upenn.edu/                                   |
| Tags                           | P Side, Realized Measures, Jumps, Overnight                                             |
| Access Types                   | University subscription,University subscription                                      |
| How is data pulled?            | src/realized_measures.py, from spy_bars_5min (src/clean_taq.py, from the raw pull taq_spy_bars_raw) and crsp_spy_daily (src/pull_crsp_spy.py)                                                   |
| Data available up to (min)     | 2008-12-31 00:00:00                                                             |
| Data available up to (max)     | 2008-12-31 00:00:00                                                             |
| Dataframe Path                 | `./_data/p_panel/daily_realized.parquet`                                                        |


**Linked Charts:**


- [lsanborn0/p07_bollerslev_todorov_2011:chart/p_panel_coverage](../../charts/lsanborn0--p07_bollerslev_todorov_2011.p_panel_coverage.md)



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

