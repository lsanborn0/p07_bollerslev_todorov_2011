"""Compute daily RT^Q_t(k) and LT^Q_t(k) at the six moneyness levels used for Table 7.

Table 7's exactly identified GMM matches the sample means of the risk-neutral
tail measures at three moneyness levels per tail (working paper, Appendix A.2,
page 39): K/F = 0.9250, 0.9125 and 0.9000 for the left tail (puts) and
K/F = 1.0750, 1.0875 and 1.1000 for the right tail (calls).

Each measure is built exactly as the Figure 1 series in risk_neutral_measures.py
(Section 4.2), and reuses its functions: solve Black implied vols from the mid
quotes of the day's nearest-maturity OTM options, interpolate them linearly in
moneyness to the target, price the target option with Black's formula on the
OptionMetrics forward, and scale by business time and the forward,

    LT^Q_t(k) = e^{r(T-t)} P_t(K) / ((T - t) F_t),    RT^Q_t(k) likewise with calls,

with (T - t) in trading days / 252. When no quoted option is deeper out of the
money than the target, the deepest option's vol is used (footnote 29); the
output flags those cases (``bracketed`` is False), and validate_q_tails.py
reports how often that happens.

Output ``_data/q_tail_measures.parquet`` is tidy: one row per trading day, side
("left" or "right") and moneyness, with the measure (an annualized decimal), the
``bracketed`` flag, and ``n_beyond``, the number of quoted options at or beyond
the target.
"""

from pathlib import Path

import numpy as np
import pandas as pd

from clean_optionmetrics import load_clean_options
from risk_neutral_measures import (
    TRADING_DAYS_PER_YEAR,
    black_forward_price,
    implied_vol_from_forward_price,
    interpolate_iv,
)
from samples import REPLICATION, UPDATE, Sample, join_samples, sample_from_argv
from settings import config
from tail_integrals import LEFT_MONEYNESS, RIGHT_MONEYNESS

DATA_DIR = Path(config("DATA_DIR"))
Q_TAIL_MEASURES_PATH = DATA_DIR / "q_tail_measures.parquet"

# side -> (option type, target moneyness levels K/F)
SIDES = {"left": ("P", LEFT_MONEYNESS), "right": ("C", RIGHT_MONEYNESS)}


def side_quotes(day, cp_flag):
    """One day's OTM quotes of one option type, with Black vols solved from mid quotes.

    Returns (forward, calendar maturity, quotes), where quotes has the strike,
    moneyness, implied vol, and the mid, bid and ask as forward (undiscounted)
    prices, sorted by moneyness and restricted to quotes whose vol could be
    solved. Returns None if there is no usable quote. The steps follow
    ``risk_neutral_measures.tail_measure`` exactly, so the results match Figure 1.
    """
    side = day[day["cp_flag"] == cp_flag]
    if side.empty:
        return None
    forward = side["forward"].iloc[0]
    tau_cal = side["tau_cal"].iloc[0]
    growth = np.exp(side["rate"] * side["tau_cal"])
    forward_prices = side["mid"] * growth
    ivs = implied_vol_from_forward_price(
        forward, side["strike_price"], forward_prices, tau_cal, cp_flag
    )
    ok = np.isfinite(ivs)
    if not ok.any():
        return None
    quotes = pd.DataFrame(
        {
            "strike_price": side["strike_price"].to_numpy()[ok],
            "moneyness": side["moneyness"].to_numpy()[ok],
            "iv": ivs[ok],
            "mid_fwd": forward_prices.to_numpy()[ok],
            "bid_fwd": (side["best_bid"] * growth).to_numpy()[ok],
            "ask_fwd": (side["best_offer"] * growth).to_numpy()[ok],
        }
    ).sort_values("moneyness", ignore_index=True)
    return forward, tau_cal, quotes


def tail_measures_at(forward, tau_cal, quotes, cp_flag, targets, tau_bus):
    """Tail measures at several target moneyness levels from one day's solved quotes.

    Returns one dict per target with the measure, whether quotes bracket the
    target (False means footnote 29's deepest-vol proxy was used), and how many
    quoted options lie at or beyond the target.
    """
    rows = []
    m = quotes["moneyness"].to_numpy()
    for target in targets:
        sigma = interpolate_iv(m, quotes["iv"].to_numpy(), target)
        price = black_forward_price(forward, target * forward, sigma, tau_cal, cp_flag)
        beyond = m <= target if cp_flag == "P" else m >= target
        rows.append(
            {
                "moneyness": target,
                "measure": price / (tau_bus * forward),
                "bracketed": bool(m.min() <= target <= m.max()),
                "n_beyond": int(beyond.sum()),
            }
        )
    return rows


def daily_q_tail_measures(clean):
    """Compute the six tail measures for every day in the cleaned option panel."""
    rows = []
    for date, day in clean.groupby("date", sort=True):
        bus_days = int(day["bus_days_to_settlement"].iloc[0])
        tau_bus = bus_days / TRADING_DAYS_PER_YEAR
        for side, (cp_flag, targets) in SIDES.items():
            solved = side_quotes(day, cp_flag)
            if solved is None:
                continue
            forward, tau_cal, quotes = solved
            for row in tail_measures_at(
                forward, tau_cal, quotes, cp_flag, targets, tau_bus
            ):
                rows.append(
                    {
                        "date": date,
                        "exdate": day["exdate"].iloc[0],
                        "bus_days_to_settlement": bus_days,
                        "side": side,
                        **row,
                    }
                )
    return pd.DataFrame(rows)


def load_q_tail_measures(
    data_dir: Path = DATA_DIR, sample: Sample = REPLICATION
) -> pd.DataFrame:
    """
    Load a sample's daily tail measures at the six Table 7 moneyness levels.

    Inputs:
        data_dir (Path): the data folder
        sample (Sample): REPLICATION or UPDATE

    Returns (pd.DataFrame): one row per day and moneyness level (tidy format).
    """
    return pd.read_parquet(sample.path(data_dir, "q_tail_measures", "parquet"))


def load_full_q_tail_measures(data_dir: Path = DATA_DIR) -> pd.DataFrame:
    """
    The daily tail measures over both samples: January 1996 through UPDATE_END_DATE.

    Inputs:
        data_dir (Path): the data folder

    Returns (pd.DataFrame): the replication's rows, then the update's (tidy format).
    """
    replication = load_q_tail_measures(data_dir, REPLICATION)
    update = load_q_tail_measures(data_dir, UPDATE)
    # Tidy: several rows per date, so check overlap on dates, then keep row order.
    join_samples(
        replication[["date"]].drop_duplicates(), update[["date"]].drop_duplicates()
    )
    return pd.concat([replication, update], ignore_index=True)


if __name__ == "__main__":
    sample = sample_from_argv()
    measures = daily_q_tail_measures(load_clean_options(sample=sample))
    measures.to_parquet(sample.path(DATA_DIR, "q_tail_measures", "parquet"))
    print(f"{measures['date'].nunique():,} days, {len(measures):,} rows")
