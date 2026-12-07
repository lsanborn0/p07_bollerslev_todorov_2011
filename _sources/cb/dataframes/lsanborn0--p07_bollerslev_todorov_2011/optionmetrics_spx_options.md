# Dataframe: `lsanborn0/p07_bollerslev_todorov_2011:optionmetrics_spx_options` - Raw pull: SPX option quotes (OptionMetrics)


```{raw} html
<p class="cb-freshness">Data updated <time class="cb-relative-time" datetime="2026-12-07T02:31:23+00:00" title="2026-12-07 02:31 UTC">2026-12-07</time></p>
```


The first step of the Q side. One file a year (`spx_options_YYYY.parquet`): every
SPX option (secid 108105) quoted on each trading day with at most 60 days to
expiry, with its best bid and offer, implied volatility, volume and open
interest, as OptionMetrics reports them. Strikes are divided by 1000.

Next step: `spx_options_clean` (src/clean_optionmetrics.py).



## DataFrame Glimpse

```text
Rows: 730191
Columns: 20
$ secid                     <f64> 108105.0, 108105.0, 108105.0, 108105.0, 108105.0
$ date             <datetime[ns]> 1996-01-30 00:00:00, 1996-01-04 00:00:00, 1996-01-04 00:00:00, 1996-01-04 00:00:00, 1996-01-04 00:00:00
$ exdate           <datetime[ns]> 1996-02-17 00:00:00, 1996-02-17 00:00:00, 1996-02-17 00:00:00, 1996-02-17 00:00:00, 1996-02-17 00:00:00
$ last_date        <datetime[ns]> null, 1996-01-04 00:00:00, null, 1996-01-04 00:00:00, 1996-01-04 00:00:00
$ cp_flag                   <str> 'C', 'P', 'C', 'P', 'C'
$ strike_price              <f64> 540.0, 620.0, 570.0, 625.0, 615.0
$ best_bid                  <f64> 89.875, 9.75, 48.25, 12.25, 10.625
$ best_offer                <f64> 90.875, 10.25, 49.25, 13.0, 11.375
$ volume                    <f64> 0.0, 469.0, 0.0, 1342.0, 13.0
$ open_interest             <f64> 0.0, 5621.0, 90.0, 1874.0, 1364.0
$ impl_volatility           <f64> null, 0.119911, null, 0.118755, 0.099821
$ delta                     <f64> null, -0.490664, null, -0.569681, 0.599154
$ vega                      <f64> null, 83.33936, null, 82.0212, 80.67796
$ optionid                  <f64> 10169668.0, 10015587.0, 10016457.0, 10055271.0, 10060564.0
$ am_settlement             <f64> 1.0, 1.0, 1.0, 1.0, 1.0
$ ss_flag                   <str> '0', '0', '0', '0', '0'
$ forward_price             <str> null, null, null, null, null
$ expiry_indicator          <str> null, null, null, null, null
$ root                      <str> '09B2D', '098D3', '098D6', '0996E', '09983'
$ suffix                    <str> '44', '63', 'C9', '67', '14'


```

## Parts

**13 files**, 25.2 MB in all, 730,191 rows.

| File | Size | Rows |
|------|------|------|
| `spx_options_1996.parquet` | 1.0 MB | 29,008 |
| `spx_options_1997.parquet` | 1.5 MB | 41,480 |
| `spx_options_1998.parquet` | 1.6 MB | 44,053 |
| `spx_options_1999.parquet` | 1.6 MB | 42,258 |
| `spx_options_2000.parquet` | 1.5 MB | 41,359 |
| `spx_options_2001.parquet` | 1.5 MB | 42,379 |
| `spx_options_2002.parquet` | 1.5 MB | 42,358 |
| `spx_options_2003.parquet` | 1.5 MB | 43,676 |
| `spx_options_2004.parquet` | 1.6 MB | 47,969 |
| `spx_options_2005.parquet` | 1.9 MB | 55,244 |
| `spx_options_2006.parquet` | 2.4 MB | 70,529 |
| `spx_options_2007.parquet` | 3.2 MB | 96,807 |
| `spx_options_2008.parquet` | 4.4 MB | 133,071 |




## Provenance



What this is, where it is, what made it and from what, as `index.json` records it.

| | |
|--------------------------------|--------------------------------------------------------------------------------------|
| What                           | Dataframe `lsanborn0/p07_bollerslev_todorov_2011:optionmetrics_spx_options`, of pipeline `lsanborn0/p07_bollerslev_todorov_2011`     |
| Where                          | `./_data/optionmetrics/spx_options_*.parquet`                                                                 |
| Content                        | `sha256:0a4f032d74e2f032d0e1488702a4c8a7995b38259b9284cf973f44da25903aea` · 26,431,770 bytes · 730,191 rows · 20 columns                                                               |
| Built by                       | `doit` in `lsanborn0/p07_bollerslev_todorov_2011`                                 |
| Series                         | 19 columns documented                                             |





## Dataframe Manifest

| Dataframe Name                 | Raw pull: SPX option quotes (OptionMetrics)                                                          |
|--------------------------------|--------------------------------------------------------------------------------------|
| Dataframe ID                   | [optionmetrics_spx_options](../lsanborn0--p07_bollerslev_todorov_2011/optionmetrics_spx_options.md)                                       |
| Sources                        | OptionMetrics IvyDB US (SPX options)                                          |
| Providers                      | Wharton Research Data Services (WRDS)                                        |
| Provider Links                 | https://wrds-www.wharton.upenn.edu/                                   |
| Tags                           | Raw Pull, Q Side, Options                                             |
| Access Types                   | University subscription                                      |
| How is data pulled?            | src/pull_optionmetrics.py (WRDS SQL)                                                   |
| Dataframe Path                 | `./_data/optionmetrics/spx_options_*.parquet`                                                        |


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

