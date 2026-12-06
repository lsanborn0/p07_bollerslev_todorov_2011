# ---
# jupyter:
#   jupytext:
#     text_representation:
#       extension: .py
#       format_name: percent
#       format_version: '1.3'
#   kernelspec:
#     display_name: Python 3
#     language: python
#     name: python3
# ---

# %% [markdown]
# # Replicating Bollerslev and Todorov (2011), "Tails, Fears, and Risk Premia"
#
# How much of the equity premium is compensation for *rare* events? Bollerslev
# and Todorov (*Journal of Finance*, 2011) answer by estimating the tails of the
# S&P 500 return distribution twice: under the **statistical measure P**, from
# 5-minute index returns (what large jumps actually cost), and under the
# **risk-neutral measure Q**, from deep out-of-the-money index options (what
# investors pay to insure against them). The gap between the two is the jump
# risk premium. Their headline exhibit, Figure 2, shows that the part of the
# equity premium due to jumps beyond ±10%, ERP(k), is large and moves a lot
# over time, peaking in the crises of 1998 and 2008.
#
# This notebook walks through our replication: the two data panels, the
# option-implied tail measures (Figure 1), the tail estimates (Tables 5 and 7),
# Figure 2, where we match the paper everywhere except one episode, fall 2008,
# and show why, and the jump intensities under P and Q (Table 1). Section 6
# brings every exhibit up to `UPDATE_END_DATE` and asks whether the results
# held up. Every table, figure and computed statement below comes from the
# pipeline's outputs (`doit`); the paper's values are quoted for comparison.
# Exhibit numbers follow the January 2011 working paper.

# %%
from pathlib import Path

import pandas as pd
from IPython.display import Image, Markdown, display

from jump_risk_premia import load_jump_risk_premia, load_q_tail_parameters, q_ratio
from plot_figure6 import PAPER_CURVE_PATH, figure6_data, figure6_summary
from realized_measures import load_p_panel
from risk_neutral_measures import load_risk_neutral_measures
from samples import UPDATE
from settings import config
from table5_monte_carlo import PAPER_TABLE_V
from table_pages import table5_bias

OUTPUT_DIR = Path(config("OUTPUT_DIR"))
pd.options.display.float_format = "{:,.4g}".format


def show(name, width=820):
    """Display a figure that the pipeline wrote to _output/."""
    display(Image(filename=str(OUTPUT_DIR / name), width=width))


options = load_risk_neutral_measures()
panel = load_p_panel()
premia = load_jump_risk_premia()

# %% [markdown]
# ## 1. The data
#
# The project rebuilds two panels from the original vendors, through WRDS.
#
# **Options (the Q side).** S&P 500 index options from OptionMetrics
# (`secid = 108105`), January 1996 to December 2008, as in the paper. Each day
# we keep the standard monthly contracts at the nearest expiry with at least 8
# calendar days left, and the out-of-the-money quotes. Each filter's effect:

# %%
filters = pd.read_csv(OUTPUT_DIR / "optionmetrics_filter_counts.csv")
filters.set_index("step")[["rows", "rows_removed", "days"]]

# %% [markdown]
# Every trading day survives every filter. From these quotes we compute three
# daily measures (Figure 1): the price of a call 10% above the forward,
# RT<sup>Q</sup>, of a put 10% below, LT<sup>Q</sup>, and the implied variance
# QV<sup>Q</sup> (the VIX formula). Coverage through time:

# %%
days_to_expiry = options["bus_days_to_settlement"].median()
display(
    Markdown(
        f"**{len(options):,} trading days**, {options['date'].min():%b %Y} to "
        f"{options['date'].max():%b %Y}; median {days_to_expiry:.0f} trading days "
        f"to settlement (paper: 14); median {options['n_puts'].median():.0f} OTM "
        f"puts and {options['n_calls'].median():.0f} OTM calls per day."
    )
)
show("option_coverage.png")

# %% [markdown]
# **Intraday returns (the P side).** The paper uses 5-minute S&P 500 futures
# prices. Those are not on WRDS, so SPY (the S&P 500 ETF) trades from TAQ stand
# in for them. TAQ starts on September 10, 2003, so the P side covers Sep 2003 -
# Dec 2008. From the 5-minute returns, the P panel splits each day's realized
# variance into a continuous part (CV) and jumps (moves beyond a time-of-day
# adjusted threshold), and adds the overnight return. By year:

# %%
summary = pd.read_csv(OUTPUT_DIR / "p_panel_summary.csv").set_index("period")
summary[["days", "early_closes", "rv_vol_pct", "jump_share", "overnight_share"]].rename(
    columns={
        "rv_vol_pct": "realized vol (%)",
        "jump_share": "jump share of RV",
        "overnight_share": "overnight share",
    }
)

# %% [markdown]
# Realized volatility triples in 2008. That matters later: the paper's 0.6%
# cutoff for "large" 5-minute moves was chosen to sit above every jump threshold
# in its 1990-2007 sample, but in the 2008 crisis ordinary moves exceed it.
#
# ## 2. Figure 1: what options say about tail risk
#
# RT<sup>Q</sup> and LT<sup>Q</sup> are option prices scaled into an annual
# rate: a value of 15 means insuring against a move beyond 10% cost about
# 15%/12 = 1.25% of the index per month of protection. Our figure, on the
# paper's axes:

# %%
show("figure1_implied_measures.png")
f1 = pd.read_csv(OUTPUT_DIR / "figure1_summary.csv", index_col="statistic")["value"]
display(
    Markdown(
        f"Puts average {float(f1['lt_mean_calm']):.1f} in 2004-2006, "
        f"{float(f1['lt_mean_fall_1998']):.1f} in Aug-Nov 1998 and "
        f"{float(f1['lt_mean_late_2008']):.1f} in Oct-Dec 2008. Calls are usually "
        f"far cheaper (ratio of means {float(f1['ratio_calm']):.2f} in 2004-2006, "
        f"{float(f1['ratio_fall_1998']):.2f} in fall 1998), but in Oct-Dec 2008 the "
        f"ratio is **{float(f1['ratio_late_2008']):.2f}**. Keep that number in mind."
    )
)

# %% [markdown]
# As a check on the data, not just the code, our √QV<sup>Q</sup> tracks the
# CBOE VIX (from FRED), which is computed independently by the exchange:

# %%
vix = pd.read_csv(OUTPUT_DIR / "validation_vix_summary.csv")
display(vix)
show("validation_vix.png", width=700)

# %% [markdown]
# ## 3. Table 7: the shape of the option-implied tails
#
# Option prices give the *level* of tail risk each day. To turn them into the
# expectations Figure 2 needs, the paper assumes (eq. 19; working paper eq. 2.6)
# that the risk-neutral jump distribution has a **fixed shape** and a level that
# moves freely day to day, and fits that shape with extreme value theory: beyond
# moves of 7.5%, each tail is generalized Pareto with index ξ and scale σ.
# Table 7 estimates ξ, σ and the average jump rate per tail by exactly
# identified GMM, from the average option prices at three strikes per tail
# (January 1996 - June 2007). Ours against the paper's:

# %%
t7 = pd.read_csv(OUTPUT_DIR / "table7_q_tail_parameters.csv")
t7["gap (paper s.e.)"] = (t7["estimate"] - t7["paper_estimate"]) / t7["paper_std_error"]
t7.set_index(["side", "parameter"]).rename(
    columns={
        "estimate": "ours",
        "std_error": "ours s.e.",
        "paper_estimate": "paper",
        "paper_std_error": "paper s.e.",
    }
)

# %% [markdown]
# Every estimate is within about one of the paper's standard errors. The left
# (crash) tail is heavier than the right, as the paper finds. How well the
# fitted tails reproduce the average option prices across strikes:

# %%
show("table7_tail_fit.png", width=760)

# %% [markdown]
# ### Table 5: how far are option prices from the jump tails?
#
# Figure 1's measures read the price of jump risk off options with a few weeks
# to expiry, so part of what they pick up is ordinary volatility rather than
# jumps. The paper measures that bias by simulation (Section VI.C): option
# prices from four models whose true jump tails are known (Merton, and three
# stochastic-volatility models with normal or tempered-stable jumps), run
# through the same calculation as the real options. Ours against the paper's:

# %%
t5 = pd.read_csv(OUTPUT_DIR / "table5.csv", index_col="model")
both = pd.concat({"ours": t5, "paper": PAPER_TABLE_V}, axis=1).swaplevel(axis=1)
display(both[[(c, who) for c in t5.columns for who in ("ours", "paper")]])
bias, paper_bias = table5_bias(t5), table5_bias(PAPER_TABLE_V)
display(
    Markdown(
        f"The median estimate is above the true value by "
        f"{100 * bias['lt'].min():.0f}-{100 * bias['lt'].max():.0f}% for LT<sup>Q</sup> "
        f"and {100 * bias['rt'].min():.0f}-{100 * bias['rt'].max():.0f}% for "
        f"RT<sup>Q</sup> across the four models (paper: up to "
        f"{100 * paper_bias['lt'].max():.0f}% and {100 * paper_bias['rt'].max():.0f}%). "
        "The measures overstate the jump tails, more so for the thin right tail, "
        "which is worth keeping in mind when reading Figure 1's call side."
    )
)

# %% [markdown]
# ## 4. Figure 2: the risk premia due to large jumps
#
# ERP(k) is the P expectation minus the Q expectation of the percentage move
# from jumps beyond ±10%; VRP(k) the same for the squared move. Each adds a
# left-tail (crash) part and a right-tail (melt-up) part. Under the fixed-shape
# assumption, each day's Q part is that day's Figure 1 value times a constant
# set by Table 7's shape. The P part uses the P tail estimates and a VAR(22)
# forecast of volatility; it turns out to be tiny next to the Q part.
#
# TAQ only starts in 2003, so we show Figure 2 twice: with P and Q on our
# window, and over the paper's 1996-2008 window from options alone (P part set
# to zero), which is a close stand-in because the P part is so small.

# %%
show("figure2_paper_window.png")
f2 = pd.read_csv(OUTPUT_DIR / "figure2_summary.csv", index_col="statistic")["value"]
display(
    Markdown(
        f"Median daily ERP(k), Jan 1996 - Jun 2007: "
        f"**{float(f2['erp_median_paper_sample']):.1f}%** (paper 5.2%). Fall 1998 "
        f"peak: **{float(f2['erp_peak_1998']):.1f}%** (paper about 43%). VRP(k) in "
        f"fall 2008: **{float(f2['vrp_trough_2008']):.2f}** (paper about -0.41). The "
        f"P part is {100 * float(f2['p_share_erp']):.2f}% of the Q part."
    )
)

# %% [markdown]
# The timing of every spike matches (1997, 1998, 2001, 2002), and VRP(k)
# matches in 2008. One thing does not: the paper shows ERP(k) peaking at about
# 43% in fall 2008, "about the same" as in 1998. Ours peaks far lower and then
# turns negative:

# %%
show("figure2_jump_risk_premia.png")
display(
    Markdown(
        f"Fall 2008: ERP(k) peaks at **{float(f2['erp_peak_2008']):.1f}%** and falls "
        f"to **{float(f2['erp_trough_2008']):.1f}%** (22-day averages)."
    )
)

# %% [markdown]
# ### Why fall 2008 differs
#
# ERP(k) adds a positive crash part (from puts) and a negative melt-up part
# (from calls). With Table 7's tail shapes, the conversion constants are fixed,
# so ERP(k) from options is a weighted difference of the two Figure 1 series,
# and it turns negative once calls cost more than a fixed fraction of puts:


# %%
def conversion_constants(params):
    """ERP(k) per unit of LT^Q and of RT^Q, from Table 7's (xi, sigma) per tail."""
    left = -q_ratio("erp", "left", params[("left", "xi")], params[("left", "sigma")])
    right = q_ratio("erp", "right", params[("right", "xi")], params[("right", "sigma")])
    return left, right


c_left, c_right = conversion_constants(load_q_tail_parameters())
paper_params = t7.set_index(["side", "parameter"])["paper_estimate"].to_dict()
paper_left, paper_right = conversion_constants(paper_params)
fall = premia[premia["date"].between("2008-10-01", "2008-12-31")]
crash = 100 * (-fall["erp_q_left"]).mean()
melt_up = 100 * (-fall["erp_q_right"]).mean()
display(
    Markdown(
        f"ERP(k) from options ≈ **{c_left:.3f} × LT<sup>Q</sup> − {c_right:.3f} × "
        f"RT<sup>Q</sup>**, which is negative whenever RT<sup>Q</sup>/LT<sup>Q</sup> > "
        f"**{c_left / c_right:.3f}** (with the paper's own Table 7: "
        f"{paper_left / paper_right:.3f}).\n\n"
        f"Oct-Dec 2008 averages: crash part **{crash:+.0f}**, melt-up part "
        f"**{melt_up:+.0f}**, so ERP(k) from options averages "
        f"**{crash + melt_up:+.0f}** (annualized %). The RT<sup>Q</sup>/LT<sup>Q</sup> "
        f"ratio of means is {float(f1['ratio_late_2008']):.2f}: calls 10% out of the "
        "money were nearly as expensive as puts."
    )
)

# %% [markdown]
# So the two tails cancel. The P part is too small to change that, and the
# conversion constants come straight from the fitted tail shapes, which match
# the paper's (section 3). Applying the paper's own Table 7 to the paper's own
# Figure 1 gives the same cancellation, so the method as the paper describes it
# does not produce its fall 2008 peak. The replication test of this peak is a
# documented expected failure (`src/test_figure2_replication.py`); the README's
# "Known differences from the paper" has the details.
#
# VRP(k) is unaffected because its payoff, the squared move, is positive for
# both tails: they add instead of offsetting.

# %% [markdown]
# ## 5. Figure 6 and the P side
#
# The P side's jump thresholds scale with the time of day: volatility is high
# at the open, falls to a midday trough and rises into the close. Figure 6
# compares our SPY pattern with the paper's futures curve (digitized):

# %%
show("figure6_time_of_day.png", width=720)
f6 = pd.read_csv(OUTPUT_DIR / "figure6_summary.csv", index_col="statistic")["value"]
display(
    Markdown(
        f"Correlation of the two curves: **{float(f6['correlation']):.2f}**; first "
        f"increment {float(f6['open_tod']):.2f} (paper {float(f6['open_tod_paper']):.2f}), "
        f"midday low {float(f6['midday_min']):.2f} (paper "
        f"{float(f6['midday_min_paper']):.2f})."
    )
)

# %% [markdown]
# ### Table 1: how often large jumps happen, under P and Q
#
# Each side's fitted tail implies how many jumps beyond ±7.5%, 10% and 20% to
# expect per year: under Q from Table 7, under P from the P tail fit on
# 5-minute returns.

# %%
t1 = pd.read_csv(OUTPUT_DIR / "table1_jump_intensities.csv")
t1["ours / paper"] = t1["intensity"] / t1["paper"]
display(
    t1.set_index(["measure", "side", "jump_size"])[
        ["intensity", "std_error", "paper", "paper_std_error", "ours / paper"]
    ]
)
ratio = t1.groupby(["measure", "side"])["ours / paper"]
low, high = ratio.min(), ratio.max()
display(
    Markdown(
        f"Under Q our intensities are {100 * low['Q'].min():.0f}-"
        f"{100 * high['Q'].max():.0f}% of the paper's. Under P they are far "
        f"below it: {100 * low[('P', 'right')]:.0f}-{100 * high[('P', 'right')]:.0f}% "
        f"of the paper's for rises and at most {100 * high[('P', 'left')]:.1f}% for "
        "falls. Our P tails are fitted on September 2003 - December 2008, a window "
        "dominated by the 2008 crisis, where most 5-minute moves beyond the 0.6% "
        "cutoff are ordinary volatility rather than jumps, so the fitted tails are "
        "much thinner than the paper's 1990-2007 ones (README, deviation 26). "
        "Figure 2 is unaffected because its P part is tiny next to its Q part."
    )
)

# %% [markdown]
# ## 6. The update: did the results hold up after 2008?
#
# `doit update` reruns the same code on the data after the paper: options and
# SPY trades from January 2009 to `UPDATE_END_DATE` in `src/settings.py` (the
# last OptionMetrics date on WRDS). Every step writes its own `*_update` files, so
# nothing above changes. The tests of what "held up" means were committed
# before any update exhibit was computed (`src/test_update_held_up.py`).
#
# **Figure 1.** The update is shaded; the dotted lines mark three stress
# episodes after the paper.

# %%
show("figure1_update.png")
upd = pd.read_csv(OUTPUT_DIR / "update_summary.csv", index_col="statistic")["value"]
display(
    Markdown(
        f"From {UPDATE.data_start:%b %Y} to {UPDATE.data_end:%b %Y}, over "
        f"**{int(upd['n_option_days']):,} option days**, puts 10% out of the money "
        f"cost more than calls on **{100 * upd['share_lt_above_rt']:.0f}%** of days. "
        f"LT<sup>Q</sup>'s highest day in each episode, over the update's 90th "
        f"percentile: {upd['lt_peak_ratio_volatility_spike']:.1f}x (Feb 2018), "
        f"{upd['lt_peak_ratio_covid_crash']:.1f}x (Mar 2020), "
        f"{upd['lt_peak_ratio_carry_trade_unwind']:.1f}x (Aug 2024). The implied "
        f"volatility still tracks the VIX (correlation {upd['vix_correlation']:.3f})."
    )
)

# %% [markdown]
# **Table 7, re-estimated through the update.** The left tail is still the
# heavier one, but both tails are fatter than in the paper:

# %%
t7u = pd.read_csv(OUTPUT_DIR / "table7_update.csv")
t7u.set_index(["side", "parameter"])[["paper", "replication", "update"]]

# %% [markdown]
# **Figure 2.** The solid line keeps the replication's parameters, so the update
# is out of sample (the paper's convention); the dashed line re-estimates them
# through the update.

# %%
show("figure2_update.png")
display(
    Markdown(
        f"Mean ERP(k): **{100 * upd['mean_erp']:.1f}%** over the update, against "
        f"{100 * upd['mean_erp_replication']:.1f}% in our replication sample "
        f"(re-estimated parameters: {100 * upd['mean_erp_reestimated']:.1f}%); "
        f"positive on {100 * upd['share_erp_positive']:.1f}% of days. VRP(k) is "
        f"negative on {100 * upd['share_vrp_negative']:.0f}% of days. The P part is "
        f"still tiny: {100 * upd['erp_p_to_q']:.2f}% of the Q part for ERP(k)."
    )
)

# %% [markdown]
# **Table 1.** Risk-neutral crash intensities against physical ones, at each
# jump size:

# %%
t1u = pd.read_csv(OUTPUT_DIR / "table1_update.csv")
display(t1u.set_index(["measure", "side", "move"])[["paper", "replication", "update"]])
display(
    Markdown(
        f"In the update, falls of every size are at least "
        f"**{upd['min_q_to_p_falls']:,.0f} times** as likely under Q as under P: "
        "investors still price crashes far above their frequency."
    )
)

# %% [markdown]
# **Figure 6.** The time-of-day pattern, re-estimated on the update's SPY
# trades, keeps its U shape:

# %%
show("figure6_update.png", width=720)
tod_update = load_p_panel(update=True).tod
f6u = figure6_summary(figure6_data(tod_update, pd.read_csv(PAPER_CURVE_PATH)))
late = tod_update.tail(2)
display(
    Markdown(
        f"Update: first increment {float(f6u['open_tod']):.2f}, midday low "
        f"{float(f6u['midday_min']):.2f}, correlation with the paper's curve "
        f"{float(f6u['correlation']):.2f}. The last two bars "
        f"({' and '.join(late['time_et'])}) average {late['tod'].mean():.3f}: since "
        "2009 TAQ flags almost every trade after 16:05 as out-of-hours, and we drop "
        "those (README deviation 29)."
    )
)

# %% [markdown]
# **Table 5** is a Monte Carlo of the paper's models: it uses no market data,
# so new data cannot change it.
#
# **Verdict.** Mostly yes: the crash tail stays fatter than the melt-up tail,
# crashes are priced far above their physical frequency, and the jump risk
# premium stays positive and spikes in every episode after the paper. What
# did not hold is the tail *shape* in Table 7: re-estimated through the update,
# both ξ are higher than in the paper.

# %% [markdown]
# ## 7. Running and modifying this yourself
#
# Everything above is rebuilt from WRDS by one command (see the README for the
# setup: Python 3.12, `pip install -r requirements.txt`, and `WRDS_USERNAME` in
# `.env`):
#
# ```bash
# doit            # everything: pulls, exhibits, tests, this notebook, the site
# doit figure1    # only Figure 1 and what it needs
# doit figure2    # Figure 2 (builds the option measures, Table 7 and the P panel first)
# pytest          # unit tests (synthetic data) and replication/data tests
# ```
#
# The sample dates live in `src/settings.py` (`START_DATE`, `END_DATE`,
# `ESTIMATION_END_DATE`), so changing them reruns every exhibit on a new window.
# Every choice the paper leaves open, and every deviation from it, is listed in
# the README's "Deviations from the paper" table.
#
# ## Summary
#
# - The option-implied tail measures (Figure 1) and the tail shapes (Table 7)
#   match the paper: every Table 7 estimate is within about one of its standard
#   errors. Our Monte Carlo (Table 5) confirms that the option measures overstate
#   the true jump tails, as the paper's does.
# - Figure 2 matches over 1996-2007, and VRP(k) matches through 2008. ERP(k) in
#   fall 2008 does not: calls became nearly as expensive as puts, and with the
#   paper's own tail shapes the melt-up part cancels the crash part.
# - The P part of the premia is tiny next to the Q part, as in the paper, so the
#   premia are set by option prices.
# - Table 1's Q intensities match the paper's; its P intensities are far below
#   it, because our crisis-heavy P window gives much thinner P tails.
# - Through `UPDATE_END_DATE` the results mostly hold up: the jump risk premium stays
#   positive and spikes in every stress episode, but the risk-neutral tails are
#   fatter than the paper's Table 7.
