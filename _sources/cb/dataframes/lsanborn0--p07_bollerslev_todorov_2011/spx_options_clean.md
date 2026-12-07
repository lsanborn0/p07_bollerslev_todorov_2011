# Dataframe: `lsanborn0/p07_bollerslev_todorov_2011:spx_options_clean` - Cleaned Q panel: out-of-the-money SPX options


```{raw} html
<p class="cb-freshness">Data updated <time class="cb-relative-time" datetime="2026-12-07T02:33:14+00:00" title="2026-12-07 02:33 UTC">2026-12-07</time></p>
```


One row per option and trading day. The cleaning step (src/clean_optionmetrics.py)
keeps standard AM-settled monthly options, quotes with bid > 0 and ask > bid and an
implied volatility, out-of-the-money strikes only, and the nearest expiry with at
least 8 calendar days left (the paper's Section 4.2); it attaches the forward,
the zero rate to expiry, the mid quote and moneyness K/F. How many rows each
filter removes is in `_output/optionmetrics_filter_counts.csv`.

Built from: `optionmetrics_spx_options`, `optionmetrics_spx_forwards`,
`optionmetrics_zero_curve`. Next step: `risk_neutral_measures`.



## DataFrame Glimpse

```text
Rows: 144007
Columns: 18
$ date                   <datetime[ns]> 1996-01-04 00:00:00, 1996-01-04 00:00:00, 1996-01-04 00:00:00, 1996-01-04 00:00:00, 1996-01-04 00:00:00
$ exdate                 <datetime[ns]> 1996-01-20 00:00:00, 1996-01-20 00:00:00, 1996-01-20 00:00:00, 1996-01-20 00:00:00, 1996-01-20 00:00:00
$ settlement             <datetime[ns]> 1996-01-19 00:00:00, 1996-01-19 00:00:00, 1996-01-19 00:00:00, 1996-01-19 00:00:00, 1996-01-19 00:00:00
$ cp_flag                         <str> 'C', 'C', 'C', 'C', 'C'
$ strike_price                    <f64> 620.0, 625.0, 630.0, 635.0, 640.0
$ best_bid                        <f64> 4.5, 2.25, 1.1875, 0.625, 0.1875
$ best_offer                      <f64> 4.875, 2.5, 1.375, 0.75, 0.375
$ mid                             <f64> 4.6875, 2.375, 1.28125, 0.6875, 0.28125
$ impl_volatility                 <f64> 0.112168, 0.102468, 0.104694, 0.108615, 0.106867
$ volume                          <f64> 2606.0, 2671.0, 4022.0, 1627.0, 0.0
$ open_interest                   <f64> 6635.0, 252.0, 5969.0, 6224.0, 6593.0
$ forward                         <f64> 618.473789, 618.473789, 618.473789, 618.473789, 618.473789
$ moneyness                       <f64> 1.002467705223964, 1.0105521222015763, 1.018636539179189, 1.0267209561568016, 1.0348053731344142
$ rate                            <f64> 0.057208606, 0.057208606, 0.057208606, 0.057208606, 0.057208606
$ cal_days_to_expiry              <i64> 16, 16, 16, 16, 16
$ tau_cal                         <f64> 0.043835616438356165, 0.043835616438356165, 0.043835616438356165, 0.043835616438356165, 0.043835616438356165
$ bus_days_to_settlement          <i64> 10, 10, 10, 10, 10
$ optionid                        <f64> 10710849.0, 11597485.0, 10449418.0, 10915043.0, 10282194.0


```



## Provenance



What this is, where it is, what made it and from what, as `index.json` records it.

| | |
|--------------------------------|--------------------------------------------------------------------------------------|
| What                           | Dataframe `lsanborn0/p07_bollerslev_todorov_2011:spx_options_clean`, of pipeline `lsanborn0/p07_bollerslev_todorov_2011`     |
| Where                          | `./_data/spx_options_clean.parquet`                                                                 |
| Content                        | `sha256:69300b91a592552524df44d9734a225db55ba432bd93915dcd8d715560a0e283` · 4,373,422 bytes · 144,007 rows · 18 columns                                                               |
| Built by                       | `doit` in `lsanborn0/p07_bollerslev_todorov_2011`                                 |
| Series                         | 17 columns documented                                             |



**Used by:** `lsanborn0/p07_bollerslev_todorov_2011:chart/option_coverage`, `lsanborn0/p07_bollerslev_todorov_2011:chart/q_tail_checks_by_year`, `lsanborn0/p07_bollerslev_todorov_2011:chart/tail_extrapolation_check`



## Dataframe Manifest

| Dataframe Name                 | Cleaned Q panel: out-of-the-money SPX options                                                          |
|--------------------------------|--------------------------------------------------------------------------------------|
| Dataframe ID                   | [spx_options_clean](../lsanborn0--p07_bollerslev_todorov_2011/spx_options_clean.md)                                       |
| Sources                        | OptionMetrics IvyDB US (SPX options, forwards, zero-coupon curve)                                          |
| Providers                      | Wharton Research Data Services (WRDS)                                        |
| Provider Links                 | https://wrds-www.wharton.upenn.edu/                                   |
| Tags                           | Cleaned Panel, Q Side, Options                                             |
| Access Types                   | University subscription                                      |
| How is data pulled?            | src/clean_optionmetrics.py, from optionmetrics_spx_options, optionmetrics_spx_forwards and optionmetrics_zero_curve                                                   |
| Data available up to (min)     | 2008-12-31 00:00:00                                                             |
| Data available up to (max)     | 2008-12-31 00:00:00                                                             |
| Dataframe Path                 | `./_data/spx_options_clean.parquet`                                                        |


**Linked Charts:**


- [lsanborn0/p07_bollerslev_todorov_2011:chart/option_coverage](../../charts/lsanborn0--p07_bollerslev_todorov_2011.option_coverage.md)

- [lsanborn0/p07_bollerslev_todorov_2011:chart/q_tail_checks_by_year](../../charts/lsanborn0--p07_bollerslev_todorov_2011.q_tail_checks_by_year.md)

- [lsanborn0/p07_bollerslev_todorov_2011:chart/tail_extrapolation_check](../../charts/lsanborn0--p07_bollerslev_todorov_2011.tail_extrapolation_check.md)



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

