"""The fixed parameters of the live Investor Fears monitor, frozen from the replication.

The monitor does not re-estimate anything. Every parameter below is the
replication's estimate, saved once to ``data_manual/monitor_parameters.json`` (small,
and tracked by Git, so a GitHub runner can compute the index without the WRDS or
TAQ data the estimates came from):

- Q tails: the generalized Pareto shape ``xi`` and scale ``sigma`` of each tail,
  Table 7 (SPX options, January 1996 - June 2007, ``estimate_q_tails.py``).
- P tails: ``xi``, ``sigma`` and the intensity line ``a + b * CV`` of each tail, and
  the overnight share of variance ``pi``, from the Table 6 model
  (``estimate_p_tails.py``, SPY 5-minute bars, September 2003 - December 2008).
- The truncation constant ``alpha_bar`` and the 80 time-of-day factors that set
  the jump thresholds (``realized_measures.py``, the same window).
- The restricted VAR(22) of Appendix C that forecasts continuous variation
  (``var_forecasts.py``, the same window).

The P parameters were estimated on SPY and are applied here to E-mini futures
returns, which is what the paper used. The monitor's methodology note says so.

Run ``python src/monitor_parameters.py`` to rebuild the file from the replication
outputs (it needs the TAQ-based P panel and the Table 7 output); everything else
only reads it.
"""

import json
from pathlib import Path

import numpy as np
import pandas as pd

from settings import config

MANUAL_DIR = Path(config("MANUAL_DATA_DIR"))
PARAMETERS_PATH = MANUAL_DIR / "monitor_parameters.json"
VAR_MATRICES = ("A0", "A1", "A5", "A22")


def freeze_parameters():
    """Collect the replication's estimates into one JSON-ready dict."""
    from estimate_p_tails import (
        P_ESTIMATION_END,
        P_ESTIMATION_START,
        load_p_tail_parameters,
    )
    from jump_risk_premia import load_q_tail_parameters
    from realized_measures import (
        bipower_alpha_bar,
        in_window,
        increments_matrix,
        load_p_panel,
        time_of_day_factor,
    )
    from var_forecasts import estimate_var

    panel = load_p_panel()
    inc = panel.increments.assign(
        day_index=lambda d: d["date"].rank(method="dense").astype(int) - 1
    )
    dates, r = increments_matrix(inc)
    full_days = r[
        ~np.isnan(r).any(axis=1)
        & in_window(dates, P_ESTIMATION_START, P_ESTIMATION_END)
    ]
    alpha_bar = bipower_alpha_bar(full_days)
    tod = time_of_day_factor(full_days, alpha_bar)
    if not np.allclose(tod, panel.tod["tod"].to_numpy()):
        raise ValueError("time-of-day factor does not match the replication's panel")

    fit = estimate_var(panel.daily)
    p = load_p_tail_parameters()
    q = load_q_tail_parameters()
    return {
        "source": {
            "p_window": [str(P_ESTIMATION_START.date()), str(P_ESTIMATION_END.date())],
            "var_days": int(fit["n_obs"]),
        },
        "alpha_bar": alpha_bar,
        "tod": tod.tolist(),
        "var": {name: np.asarray(fit["coef"][name]).tolist() for name in VAR_MATRICES},
        "p_tail": {
            **{
                side: {
                    name: float(p[(side, name)]) for name in ("sigma", "xi", "a", "b")
                }
                for side in ("left", "right")
            },
            "pi": float(p[("both", "pi")]),
        },
        "q_tail": {
            side: {name: float(q[(side, name)]) for name in ("xi", "sigma")}
            for side in ("left", "right")
        },
    }


def load_monitor_parameters(path=PARAMETERS_PATH):
    """The frozen parameters, in the forms the monitor's functions take.

    Returns (dict): ``alpha_bar`` (float), ``tod`` (80 floats), ``var`` (A0, A1,
    A5, A22 as arrays, the form of ``var_forecasts.fit_har_var``'s ``coef``),
    ``p_params`` and ``q_params`` ((side, name) -> value, the form
    ``jump_risk_premia`` takes).
    """
    raw = json.loads(Path(path).read_text())
    p_params = {
        (side, name): value
        for side in ("left", "right")
        for name, value in raw["p_tail"][side].items()
    }
    p_params[("both", "pi")] = raw["p_tail"]["pi"]
    q_params = {
        (side, name): value
        for side in ("left", "right")
        for name, value in raw["q_tail"][side].items()
    }
    return {
        "alpha_bar": raw["alpha_bar"],
        "tod": np.asarray(raw["tod"]),
        "var": {name: np.asarray(raw["var"][name]) for name in VAR_MATRICES},
        "p_params": p_params,
        "q_params": q_params,
        "source": raw["source"],
    }


if __name__ == "__main__":
    PARAMETERS_PATH.parent.mkdir(parents=True, exist_ok=True)
    frozen = freeze_parameters()
    PARAMETERS_PATH.write_text(json.dumps(frozen, indent=2) + "\n")
    print(f"Saved the monitor's fixed parameters to {PARAMETERS_PATH}")
    print(pd.Series(load_monitor_parameters()["p_params"]).to_string())
