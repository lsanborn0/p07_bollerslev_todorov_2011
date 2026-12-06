# Dataframe: `lsanborn0/p07_bollerslev_todorov_2011:jump_risk_premia_update` - Update: ERP(k) and VRP(k), parameters fixed


```{raw} html
<p class="cb-freshness">Data updated <time class="cb-relative-time" datetime="2026-12-06T22:23:46+00:00" title="2026-12-06 22:23 UTC">2026-12-06</time></p>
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
$ RT                             <f64> 0.03431062230500836, 0.03856054627580364, 0.03114630403661107, 0.04648500088127133, 0.03546602455177075
$ LT                             <f64> 0.11874718952294422, 0.11971830752061138, 0.10865140526947344, 0.15952612687650478, 0.1395903012784756
$ expected_cv_avg                <f64> 0.5774070738560394, 0.6313110427724395, 0.7895198068140125, 0.49511246540680337, 0.5217633410510716
$ erp_q_left                     <f64> -0.3390421587154517, -0.34181485543037377, -0.31021708503603773, -0.455472526507878, -0.3985525659287302
$ erp_p_left                     <f64> -2.7153013536907476e-07, -3.5138883062493076e-07, -5.857750127258496e-07, -1.4961072591816782e-07, -1.890939810320561e-07
$ erp_left                       <f64> 0.3390418871853163, 0.341814504041543, 0.310216499261025, 0.455472376897152, 0.39855237683474914
$ erp_q_right                    <f64> 0.1545061905879815, 0.173644274332976, 0.14025676202583456, 0.2093293540932308, 0.159709150713773
$ erp_p_right                    <f64> 4.4561865502129055e-05, 5.748863482753602e-05, 9.542885034663716e-05, 2.4826706078194667e-05, 3.12178815092258e-05
$ erp_right                      <f64> -0.15446162872247937, -0.1735867856981485, -0.14016133317548793, -0.2093045273871526, -0.15967793283226384
$ erp                            <f64> 0.184580258462837, 0.16822771834339462, 0.17005516608553709, 0.24616784950999937, 0.2388744440024853
$ erp_options_only               <f64> 0.18453596812747017, 0.16817058109739771, 0.16996032301020317, 0.2461431724146471, 0.2388434152149571
$ erp_ma22                       <f64> 0.0802050971453511, 0.0939848365366315, 0.10158901569084028, 0.11736492952674742, 0.12468817387270766
$ erp_options_only_ma22          <f64> 0.0797900010433149, 0.0935934622539657, 0.10122908040519409, 0.1170431328922328, 0.12441018592331453
$ vrp_q_left                     <f64> 0.07857996990328994, 0.0792225992011773, 0.0718991682272675, 0.10556509420647846, 0.0923727266078526
$ vrp_p_left                     <f64> 3.5231193660877325e-08, 4.559290601460853e-08, 7.60046500437084e-08, 1.94120790732966e-08, 2.45350544859095e-08
$ vrp_left                       <f64> -0.0785799346720963, -0.0792225536082713, -0.07189909222261744, -0.10556507479439939, -0.09237270207279814
$ vrp_q_right                    <f64> 0.018347501250462535, 0.020620135208406075, 0.016655391650404187, 0.02485771328234934, 0.0189653490988289
$ vrp_p_right                    <f64> 5.21427891683587e-06, 6.7268677637514e-06, 1.116633329447534e-05, 2.9050258246443136e-06, 3.6528708919077743e-06
$ vrp_right                      <f64> -0.0183422869715457, -0.020613408340642323, -0.016644225317109712, -0.0248548082565247, -0.018961696227936985
$ vrp                            <f64> -0.096922221643642, -0.0998359619489136, -0.08854331753972715, -0.13041988305092408, -0.11133439830073513
$ vrp_options_only               <f64> -0.0969274711537525, -0.0998427344095834, -0.08855455987767166, -0.13042280748882779, -0.11133807570668153
$ vrp_ma22                       <f64> -0.25972004532723475, -0.24339487409005026, -0.2292367214763831, -0.21317829070934832, -0.20153038966963333
$ vrp_options_only_ma22          <f64> -0.2597692523977258, -0.243441269032465, -0.22927938944976445, -0.21321643749613914, -0.201563343109679


```



## Provenance



What this is, where it is, what made it and from what, as `index.json` records it.

| | |
|--------------------------------|--------------------------------------------------------------------------------------|
| What                           | Dataframe `lsanborn0/p07_bollerslev_todorov_2011:jump_risk_premia_update`, of pipeline `lsanborn0/p07_bollerslev_todorov_2011`     |
| Where                          | `./_data/jump_risk_premia_update.parquet`                                                                 |
| Content                        | `sha256:26983700f244a95df060473186d5ed6cc59dec5507f8b940f806060195ba1e20` · 944,833 bytes · 4,191 rows · 24 columns                                                               |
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
| OS Compatibility                | Windows, Linux, macOS |
| Linked Dataframes               |  [lsanborn0/p07_bollerslev_todorov_2011:jump_risk_premia](../../dataframes/lsanborn0--p07_bollerslev_todorov_2011/jump_risk_premia.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:jump_risk_premia_update](../../dataframes/lsanborn0--p07_bollerslev_todorov_2011/jump_risk_premia_update.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:jump_risk_premia_update_reestimated](../../dataframes/lsanborn0--p07_bollerslev_todorov_2011/jump_risk_premia_update_reestimated.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:p_daily_realized](../../dataframes/lsanborn0--p07_bollerslev_todorov_2011/p_daily_realized.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:p_daily_realized_update](../../dataframes/lsanborn0--p07_bollerslev_todorov_2011/p_daily_realized_update.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:p_increments](../../dataframes/lsanborn0--p07_bollerslev_todorov_2011/p_increments.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:p_tail_sensitivity](../../dataframes/lsanborn0--p07_bollerslev_todorov_2011/p_tail_sensitivity.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:p_tod_factor](../../dataframes/lsanborn0--p07_bollerslev_todorov_2011/p_tod_factor.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:p_tod_factor_update](../../dataframes/lsanborn0--p07_bollerslev_todorov_2011/p_tod_factor_update.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:risk_neutral_measures](../../dataframes/lsanborn0--p07_bollerslev_todorov_2011/risk_neutral_measures.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:risk_neutral_measures_update](../../dataframes/lsanborn0--p07_bollerslev_todorov_2011/risk_neutral_measures_update.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:table1_jump_intensities](../../dataframes/lsanborn0--p07_bollerslev_todorov_2011/table1_jump_intensities.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:table1_jump_intensities_update](../../dataframes/lsanborn0--p07_bollerslev_todorov_2011/table1_jump_intensities_update.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:table5_monte_carlo](../../dataframes/lsanborn0--p07_bollerslev_todorov_2011/table5_monte_carlo.md)<br>  [lsanborn0/p07_bollerslev_todorov_2011:table7_q_tail_parameters](../../dataframes/lsanborn0--p07_bollerslev_todorov_2011/table7_q_tail_parameters.md)<br>  |


**Build Commands:**
```
doit
```

