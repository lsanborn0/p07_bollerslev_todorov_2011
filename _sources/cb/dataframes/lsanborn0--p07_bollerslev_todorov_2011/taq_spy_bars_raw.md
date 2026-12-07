# Dataframe: `lsanborn0/p07_bollerslev_todorov_2011:taq_spy_bars_raw` - Raw pull: SPY 5-minute bars (TAQ)


```{raw} html
<p class="cb-freshness">Data updated <time class="cb-relative-time" datetime="2026-12-03T20:52:00+00:00" title="2026-12-03 20:52 UTC">2026-12-03</time></p>
```


The first step of the P side. One file a month
(`taq/bars/year=YYYY/month=MM/bars.parquet`): for each 5-minute bar with trades,
the last trade price (`close`) and the number of trades. The query keeps regular
trades (`tr_corr = '00'`, sale conditions blank, @, E, F or 6) between 09:30 and
16:15 ET, and aggregates them on the server, since only bars are needed. The
replication's months run to December 2008; the update's continue to 2025.

Next step: `spy_bars_5min` (src/clean_taq.py).



## DataFrame Glimpse

```text
Rows: 444402
Columns: 6
$ date      <datetime[ns]> 2003-09-10 00:00:00, 2003-09-10 00:00:00, 2003-09-10 00:00:00, 2003-09-10 00:00:00, 2003-09-10 00:00:00
$ timestamp <datetime[ns]> 2003-09-10 09:35:00, 2003-09-10 09:40:00, 2003-09-10 09:45:00, 2003-09-10 09:50:00, 2003-09-10 09:55:00
$ close              <f64> 102.6, 102.67, 102.53, 102.51, 102.699
$ n_trades           <i64> 502, 354, 541, 520, 519
$ year               <i64> 2003, 2003, 2003, 2003, 2003
$ month              <i64> 9, 9, 9, 9, 9


```

## Parts

**268 files**, 8.2 MB in all, 444,402 rows. In `key=value` folders, by `year` (`2003`, `2004`, `2005`, `2006`, `2007`, `2008`, … (23 values)); `month` (`01`, `02`, `03`, `04`, `05`, `06`, … (12 values)).

| File | Size | Rows | `year` | `month` |
|------|------|------|------|------|
| `year=2003/month=09/bars.parquet` | 20.7 KB | 1,215 | `2003` | `09` |
| `year=2003/month=10/bars.parquet` | 28.2 KB | 1,863 | `2003` | `10` |
| `year=2003/month=11/bars.parquet` | 23.0 KB | 1,509 | `2003` | `11` |
| `year=2003/month=12/bars.parquet` | 25.7 KB | 1,712 | `2003` | `12` |
| `year=2004/month=01/bars.parquet` | 24.9 KB | 1,620 | `2004` | `01` |
| `year=2004/month=02/bars.parquet` | 23.7 KB | 1,539 | `2004` | `02` |
| `year=2004/month=03/bars.parquet` | 29.9 KB | 1,863 | `2004` | `03` |
| `year=2004/month=04/bars.parquet` | 27.1 KB | 1,701 | `2004` | `04` |
| `year=2004/month=05/bars.parquet` | 26.4 KB | 1,620 | `2004` | `05` |
| `year=2004/month=06/bars.parquet` | 26.1 KB | 1,701 | `2004` | `06` |
| `year=2004/month=07/bars.parquet` | 27.6 KB | 1,701 | `2004` | `07` |
| `year=2004/month=08/bars.parquet` | 28.2 KB | 1,782 | `2004` | `08` |
| `year=2004/month=09/bars.parquet` | 26.6 KB | 1,701 | `2004` | `09` |
| `year=2004/month=10/bars.parquet` | 27.6 KB | 1,701 | `2004` | `10` |
| `year=2004/month=11/bars.parquet` | 27.5 KB | 1,666 | `2004` | `11` |
| `year=2004/month=12/bars.parquet` | 28.7 KB | 1,782 | `2004` | `12` |
| `year=2005/month=01/bars.parquet` | 27.7 KB | 1,620 | `2005` | `01` |
| `year=2005/month=02/bars.parquet` | 26.1 KB | 1,539 | `2005` | `02` |
| `year=2005/month=03/bars.parquet` | 30.4 KB | 1,782 | `2005` | `03` |
| `year=2005/month=04/bars.parquet` | 29.0 KB | 1,701 | `2005` | `04` |
| `year=2005/month=05/bars.parquet` | 28.2 KB | 1,701 | `2005` | `05` |
| `year=2005/month=06/bars.parquet` | 28.4 KB | 1,780 | `2005` | `06` |
| `year=2005/month=07/bars.parquet` | 27.5 KB | 1,620 | `2005` | `07` |
| `year=2005/month=08/bars.parquet` | 30.2 KB | 1,863 | `2005` | `08` |
| `year=2005/month=09/bars.parquet` | 28.2 KB | 1,701 | `2005` | `09` |
| `year=2005/month=10/bars.parquet` | 28.7 KB | 1,701 | `2005` | `10` |
| `year=2005/month=11/bars.parquet` | 28.7 KB | 1,666 | `2005` | `11` |
| `year=2005/month=12/bars.parquet` | 27.9 KB | 1,701 | `2005` | `12` |
| `year=2006/month=01/bars.parquet` | 27.5 KB | 1,620 | `2006` | `01` |
| `year=2006/month=02/bars.parquet` | 26.5 KB | 1,539 | `2006` | `02` |
| `year=2006/month=03/bars.parquet` | 29.9 KB | 1,863 | `2006` | `03` |
| `year=2006/month=04/bars.parquet` | 25.9 KB | 1,539 | `2006` | `04` |
| `year=2006/month=05/bars.parquet` | 30.3 KB | 1,782 | `2006` | `05` |
| `year=2006/month=06/bars.parquet` | 30.3 KB | 1,782 | `2006` | `06` |
| `year=2006/month=07/bars.parquet` | 26.9 KB | 1,585 | `2006` | `07` |
| `year=2006/month=08/bars.parquet` | 29.8 KB | 1,863 | `2006` | `08` |
| `year=2006/month=09/bars.parquet` | 26.6 KB | 1,620 | `2006` | `09` |
| `year=2006/month=10/bars.parquet` | 29.5 KB | 1,782 | `2006` | `10` |
| `year=2006/month=11/bars.parquet` | 27.6 KB | 1,666 | `2006` | `11` |
| `year=2006/month=12/bars.parquet` | 26.6 KB | 1,620 | `2006` | `12` |
| `year=2007/month=01/bars.parquet` | 27.0 KB | 1,620 | `2007` | `01` |
| `year=2007/month=02/bars.parquet` | 26.4 KB | 1,539 | `2007` | `02` |
| `year=2007/month=03/bars.parquet` | 30.9 KB | 1,782 | `2007` | `03` |
| `year=2007/month=04/bars.parquet` | 28.3 KB | 1,620 | `2007` | `04` |
| `year=2007/month=05/bars.parquet` | 30.8 KB | 1,782 | `2007` | `05` |
| `year=2007/month=06/bars.parquet` | 30.2 KB | 1,701 | `2007` | `06` |
| `year=2007/month=07/bars.parquet` | 30.7 KB | 1,666 | `2007` | `07` |
| `year=2007/month=08/bars.parquet` | 33.6 KB | 1,863 | `2007` | `08` |
| `year=2007/month=09/bars.parquet` | 28.5 KB | 1,539 | `2007` | `09` |
| `year=2007/month=10/bars.parquet` | 33.1 KB | 1,863 | `2007` | `10` |

And 218 more: `assets.files("taq_spy_bars_raw")` gives every file.




## Provenance



What this is, where it is, what made it and from what, as `index.json` records it.

| | |
|--------------------------------|--------------------------------------------------------------------------------------|
| What                           | Dataframe `lsanborn0/p07_bollerslev_todorov_2011:taq_spy_bars_raw`, of pipeline `lsanborn0/p07_bollerslev_todorov_2011`     |
| Where                          | `./_data/taq/bars/**/*.parquet`                                                                 |
| Content                        | `sha256:2ce4f9057e8f43e6d855ea8152e3842ef3eb9fb38e10027421228c83b3d6ff51` · 8,617,266 bytes · 444,402 rows · 6 columns                                                               |
| Built by                       | `doit` in `lsanborn0/p07_bollerslev_todorov_2011`                                 |
| Series                         | 5 columns documented                                             |





## Dataframe Manifest

| Dataframe Name                 | Raw pull: SPY 5-minute bars (TAQ)                                                          |
|--------------------------------|--------------------------------------------------------------------------------------|
| Dataframe ID                   | [taq_spy_bars_raw](../lsanborn0--p07_bollerslev_todorov_2011/taq_spy_bars_raw.md)                                       |
| Sources                        | WRDS Daily TAQ (SPY trades)                                          |
| Providers                      | Wharton Research Data Services (WRDS)                                        |
| Provider Links                 | https://wrds-www.wharton.upenn.edu/                                   |
| Tags                           | Raw Pull, P Side, Intraday                                             |
| Access Types                   | University subscription                                      |
| How is data pulled?            | src/pull_taq.py (WRDS SQL)                                                   |
| Dataframe Path                 | `./_data/taq/bars/**/*.parquet`                                                        |


**Linked Charts:**

- None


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

