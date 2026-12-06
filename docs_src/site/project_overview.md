# Project Overview

## Replicating Bollerslev and Todorov (2011), "Tails, Fears, and Risk Premia"

How much of the equity premium pays for *rare* events? Bollerslev and Todorov
(*Journal of Finance*, 2011) estimate the tails of the S&P 500 return
distribution twice: under the **statistical measure P**, from 5-minute index
returns (how large jumps actually behave), and under the **risk-neutral measure
Q**, from deep out-of-the-money index options (what investors pay to insure
against them). The gap is the jump risk premium, and their headline exhibit,
Figure 2, shows that the part of the equity premium due to jumps beyond ±10% is
large and swings with investors' fears, peaking in the crises of 1998 and 2008.

This project rebuilds both data panels from WRDS (OptionMetrics, TAQ and CRSP)
and replicates the paper's Figure 1, Tables 5 and 7, Figure 2, Table 1 and
Figure 6, each checked against the paper by tests with tolerances fixed before
the first run. The replication matches the paper's option-implied measures and
tail estimates, Figure 2 over 1996-2007, and Table 1's risk-neutral column. It
does not match two things, and we show why: the paper's fall 2008 ERP(k) peak
(with the paper's own tail estimates, expensive calls offset expensive puts
that fall), and Table 1's statistical column (our 2003-2008 P tails are much
thinner than the paper's 1990-2007 ones).

**Start here:**

- <a href="cb/notebooks/lsanborn0--p07_bollerslev_todorov_2011/01_walkthrough.html">**The walkthrough notebook**</a>:
  the guided tour of the data, each exhibit, and the fall 2008 result.
- <a href="cb/charts/lsanborn0--p07_bollerslev_todorov_2011.figure2_jump_risk_premia.html">**Figure 2**</a>
  and <a href="cb/charts/lsanborn0--p07_bollerslev_todorov_2011.figure1_implied_measures.html">**Figure 1**</a>:
  the replication figures, each with an interactive version.
- <a href="cb/charts/lsanborn0--p07_bollerslev_todorov_2011.table7_q_tail_parameters.html">**Table 7**</a>,
  <a href="cb/charts/lsanborn0--p07_bollerslev_todorov_2011.table5_monte_carlo.html">**Table 5**</a>
  and <a href="cb/charts/lsanborn0--p07_bollerslev_todorov_2011.table1_jump_intensities.html">**Table 1**</a>:
  our estimates next to the paper's.
- <a href="project_overview/plain_language_explainer.html">**The plain-language explainer**</a>:
  P and Q, what the option measures mean, and why the two tails can cancel.
- <a href="https://github.com/lsanborn0/p07_bollerslev_todorov_2011">**The repository**</a>:
  the code, and the README's full list of deviations from the paper.

| Section | Description |
|---------|-------------|
| Goals | What we replicate and how we judge success |
| Data Sources | The datasets, where they come from, and how they are cleaned |
| Methodology | How each exhibit is built, and how it is tested |
| Plain-Language Explainer | The paper's ideas without the equations |

```{toctree}
:maxdepth: 1
:caption: Project Details

project_overview/goals
project_overview/data_sources
project_overview/methodology
project_overview/plain_language_explainer
```
