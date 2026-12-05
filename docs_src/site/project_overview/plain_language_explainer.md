# Plain-Language Explainer: Tails, Fears, and Risk Premia

## The question

Stocks pay more than safe assets on average: the equity premium. Part of that
premium pays for ordinary ups and downs. Bollerslev and Todorov ask how much of
it pays for **rare, large jumps**, moves of more than 10%, and how that part
changes over time.

## Two ways to measure the same risk

The paper measures the chance of a large jump twice.

- **P, the real-world measure: how often big jumps actually happen.** Estimated
  from 5-minute S&P 500 returns: count the large moves, fit how fast bigger moves
  get rarer, and let the jump rate rise when markets are volatile.
- **Q, the risk-neutral measure: what investors pay to be insured against
  them.** Read off option prices: a put that pays only if the index falls more
  than 10% is crash insurance; a call that pays only if it rises more than 10%
  is a bet on a melt-up.

Q is almost always far larger than P, because investors pay extra to avoid
crashes. **That gap is the risk premium.**

## What Figure 1 measures

Figure 1 plots the price of that insurance, scaled to a yearly rate so options
with different times to expiry compare. A value of 15 on the put panel means
protection against a fall of more than 10% cost about 15% / 12 = 1.25% of the
index for one month. In calm years puts cost about ten times as much as calls;
in fall 2008 calls became nearly as expensive as puts.

## From option prices to the premium

An option 10% out of the money pays only for the part of a jump *beyond* its
strike, while the premium counts the whole move. To convert one into the
other, the paper assumes that the **shape** of the jump distribution (how
likely a 12% jump is relative to a 20% one) stays fixed, and only its overall
**level** moves from day to day. The shape is estimated once (Table 7); each
day's level comes from that day's option prices (Figure 1). The conversion is
then a fixed multiplier per tail.

## Why the two tails can cancel

The equity premium due to jumps, ERP(k), adds two parts that pull in opposite
directions:

- a **crash part**, positive: investors pay to avoid big falls;
- a **melt-up part**, negative: investors pay up for the chance of big rises.

Normally the crash part dominates, and ERP(k) is large in crises like 1998.
In fall 2008 the market swung violently both ways, investors paid heavily for
both kinds of protection, and the two parts nearly cancel. That is why our
fall 2008 ERP(k) is small, and on some days negative, while the paper shows a
large peak.

The variance premium due to jumps, VRP(k), counts the squared move, which is
positive for both tails, so the two parts add instead of offsetting. That is
why VRP(k) spikes in fall 2008 in both the paper and our replication.
