# Dataframe: `lsanborn0/p07_bollerslev_todorov_2011:risk_neutral_measures` - Q side: daily option-implied measures


```{raw} html
<p class="cb-freshness">Data updated <time class="cb-relative-time" datetime="2026-12-06T21:58:24+00:00" title="2026-12-06 21:58 UTC">2026-12-06</time></p>
```


SPX options are OptionMetrics secid 108105. One row per trading day, January
1996 to December 2008, from the nearest option expiry at least 8 calendar days
away (Section 4.2). All measures are annualized decimals (0.04 = 4%); Figure 1
plots 100 x RT, 100 x LT and 100 x sqrt(QV).

- `date`, `exdate`: the trading day and the expiry of the options used.
- `bus_days_to_settlement`: trading days to settlement; (T - t) = this / 252
  annualizes the tail measures, as the paper's business-time convention.
- `cal_days_to_expiry`: calendar days to expiry, for option pricing.
- `forward`: the S&P 500 forward price to that expiry.
- `RT`: RT^Q(1.1), the undiscounted price of a call struck 10% above the forward,
  divided by (T - t) and the forward: the price of jump risk beyond +10%.
- `LT`: LT^Q(0.9), the same for a put struck 10% below the forward.
- `QV`: QV^Q, the implied total variance (the VIX formula, Carr and Wu 2009).
- `n_puts`, `n_calls`: out-of-the-money quotes used that day.

The prices at 0.9 and 1.1 interpolate implied volatilities backed out of the
mid quotes (a deviation: the paper uses OptionMetrics' volatilities; see the
README's deviations section).



## DataFrame Glimpse

```text
Rows: 3272
Columns: 10
$ date                   <datetime[ns]> 1996-01-04 00:00:00, 1996-01-05 00:00:00, 1996-01-08 00:00:00, 1996-01-09 00:00:00, 1996-01-10 00:00:00
$ exdate                 <datetime[ns]> 1996-01-20 00:00:00, 1996-01-20 00:00:00, 1996-01-20 00:00:00, 1996-01-20 00:00:00, 1996-01-20 00:00:00
$ bus_days_to_settlement          <i64> 10, 9, 8, 7, 6
$ cal_days_to_expiry              <i64> 16, 15, 12, 11, 10
$ forward                         <f64> 618.473789, 617.420695, 618.983149, 609.942425, 598.898303
$ RT                              <f64> 3.64162993972043e-06, 6.93134928559954e-06, 1.33467050615043e-07, 3.0800857911260875e-05, 8.83310241812831e-06
$ LT                              <f64> 0.00840764600606429, 0.00869863692701435, 0.005384421655398933, 0.016211252847442976, 0.014374520295678615
$ QV                              <f64> 0.02060769205332058, 0.0188281137596529, 0.01569968098942241, 0.03365780972265127, 0.0342932874580652
$ n_puts                          <i64> 16, 19, 14, 15, 14
$ n_calls                         <i64> 7, 7, 6, 8, 7


```



## Provenance



What this is, where it is, what made it and from what, as `index.json` records it.

| | |
|--------------------------------|--------------------------------------------------------------------------------------|
| What                           | Dataframe `lsanborn0/p07_bollerslev_todorov_2011:risk_neutral_measures`, of pipeline `lsanborn0/p07_bollerslev_todorov_2011`     |
| Where                          | `./_data/risk_neutral_measures.parquet`                                                                 |
| Content                        | `sha256:65167efa9f106c2ab9eb1aef49fa334c4b70a95125e851d2b3f80a571c7d5b91` · 169,636 bytes · 3,272 rows · 10 columns                                                               |
| Built by                       | `doit` in `lsanborn0/p07_bollerslev_todorov_2011`                                 |
| Series                         | 9 columns documented                                             |



**Used by:** `lsanborn0/p07_bollerslev_todorov_2011:chart/figure1_implied_measures`



## Dataframe Manifest

| Dataframe Name                 | Q side: daily option-implied measures                                                          |
|--------------------------------|--------------------------------------------------------------------------------------|
| Dataframe ID                   | [risk_neutral_measures](../lsanborn0--p07_bollerslev_todorov_2011/risk_neutral_measures.md)                                       |
| Sources                        | OptionMetrics IvyDB US (SPX options), OptionMetrics IvyDB US (zero-coupon curve)                                          |
| Providers                      | Wharton Research Data Services (WRDS), Wharton Research Data Services (WRDS)                                        |
| Provider Links                 | https://wrds-www.wharton.upenn.edu/, https://wrds-www.wharton.upenn.edu/                                   |
| Tags                           | Q Side, Options, Tail Measures, Figure 1                                             |
| Access Types                   | University subscription,University subscription                                      |
| How is data pulled?            | src/pull_optionmetrics.py (WRDS SQL), src/clean_optionmetrics.py, src/risk_neutral_measures.py                                                   |
| Data available up to (min)     | 2008-12-31 00:00:00                                                             |
| Data available up to (max)     | 2008-12-31 00:00:00                                                             |
| Dataframe Path                 | `./_data/risk_neutral_measures.parquet`                                                        |


**Linked Charts:**


- [lsanborn0/p07_bollerslev_todorov_2011:chart/figure1_implied_measures](../../charts/lsanborn0--p07_bollerslev_todorov_2011.figure1_implied_measures.md)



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

