"""Tests for the Databento E-mini option pull and cleaning (live monitor, Q side).

The unit tests build small inputs with known answers, so they need no Databento
key or pulled data and run in GitHub Actions on every push. Doctests in
``pull_databento.py``, ``clean_databento.py`` and ``source_status.py`` cover the
small pure functions.
"""

from pathlib import Path

import numpy as np
import pandas as pd
import pytest

import source_status
from clean_databento import (
    clean_es_options,
    interpolate_rate,
    load_clean_es_options,
    no_arbitrage_quotes,
    parity_forward,
)
from clean_optionmetrics import clean_spx_options
from pull_databento import (
    assert_query_is_free,
    close_time_utc,
    closing_quotes,
    definition_query,
    load_cached_sessions,
    nearest_expiry,
    option_contracts,
    pull_es_options,
    pull_session,
    quote_query,
    quote_window,
)
from pull_optionmetrics import load_live_window
from risk_neutral_measures import black_forward_price, daily_measures
from settings import config


def ts(text):
    return pd.Timestamp(text, tz="UTC")


## Pull: contract definitions and closing quotes


def definition_row(
    instrument_id, instrument_class, user_defined="N", ts_recv="2026-12-03"
):
    return {
        "instrument_id": instrument_id,
        "symbol": f"SYM{instrument_id}",
        "asset": "ES",
        "instrument_class": instrument_class,
        "expiration": ts("2026-12-18 14:30"),
        "strike_price": 7000.0,
        "underlying": "ESZ6",
        "user_defined_instrument": user_defined,
        "ts_recv": ts(ts_recv),
    }


def test_contracts_are_selected_by_instrument_class_not_by_the_user_defined_flag():
    """Ordinary calls and puts can carry the user-defined flag; spreads cannot be options."""
    definitions = pd.DataFrame(
        [
            definition_row(1, "C"),
            definition_row(
                2, "P", user_defined="Y"
            ),  # a real put, flagged user-defined
            definition_row(3, "T", user_defined="Y"),  # a spread
            definition_row(4, "M", user_defined="Y"),  # a multi-leg strategy
        ]
    )
    out = option_contracts(definitions)
    assert sorted(out["instrument_id"]) == [1, 2]
    assert set(out["series"]) == {"ES"}
    assert out["expiration"].iloc[0] == pd.Timestamp("2026-12-18")


def test_contracts_keep_the_latest_definition_of_an_instrument():
    first = definition_row(1, "C", ts_recv="2026-12-01")
    later = definition_row(1, "C", ts_recv="2026-12-03") | {"strike_price": 7100.0}
    out = option_contracts(pd.DataFrame([first, later]))
    assert out["strike"].tolist() == [7100.0]


def bbo_row(ts_recv, instrument_id, bid, ask):
    return {
        "ts_recv": ts(ts_recv),
        "instrument_id": instrument_id,
        "bid_px_00": bid,
        "ask_px_00": ask,
        "bid_sz_00": 10,
        "ask_sz_00": 20,
        "bid_ct_00": 1,
        "ask_ct_00": 2,
    }


def test_closing_quote_is_the_last_record_at_or_before_the_close():
    bbo = pd.DataFrame(
        [
            bbo_row("2025-08-15 19:58:00", 1, 1.00, 1.10),
            bbo_row("2025-08-15 20:00:00", 1, 1.05, 1.15),  # the close itself
            bbo_row("2025-08-15 20:01:00", 1, 9.00, 9.10),  # after the close
            bbo_row("2025-08-15 20:00:00", 2, np.nan, 0.15),  # nobody bidding
        ]
    )
    out = closing_quotes(bbo, "2025-08-15").set_index("instrument_id")
    assert out.loc[1, ["best_bid", "best_offer"]].tolist() == [1.05, 1.15]
    assert np.isnan(out.loc[2, "best_bid"]) and out.loc[2, "best_offer"] == 0.15
    assert out["date"].eq(pd.Timestamp("2025-08-15")).all()


def test_close_follows_daylight_saving_time():
    assert close_time_utc("2025-08-15") == ts("2025-08-15 20:00")
    assert close_time_utc("2025-12-15") == ts("2025-12-15 21:00")
    start, end = quote_window("2025-08-15")
    assert (start, end) == ("2025-08-15T19:30:00", "2025-08-15T20:00:01")


def test_definitions_are_pulled_once_for_the_whole_window():
    query = definition_query(["2025-08-01", "2025-08-04", "2025-08-29"])
    assert query["schema"] == "definition"
    assert query["symbols"] == ["ES.OPT", "EW.OPT"]
    assert (query["start"], query["end"]) == ("2025-08-01", "2025-08-30")


def test_closing_quote_query_is_for_one_session_and_its_instruments():
    query = quote_query("2025-08-15", [30, 10, 20])
    assert query["schema"] == "bbo-1m"
    assert query["stype_in"] == "instrument_id"
    assert query["symbols"] == [10, 20, 30]
    assert (query["start"], query["end"]) == (
        "2025-08-15T19:30:00",
        "2025-08-15T20:00:01",
    )


def test_nearest_expiry_needs_at_least_eight_calendar_days():
    contracts = pd.DataFrame(
        {"expiration": pd.to_datetime(["2025-08-08", "2025-08-15", "2025-09-19"])}
    )
    assert nearest_expiry(contracts, "2025-08-07") == pd.Timestamp("2025-08-15")
    assert nearest_expiry(contracts, "2025-08-08") == pd.Timestamp(
        "2025-09-19"
    )  # 7 days to Aug 15
    assert nearest_expiry(contracts, "2025-09-12") is None


def test_session_without_quotes_is_empty_and_cached_sessions_are_assembled(tmp_path):
    contracts = pd.DataFrame(
        {
            "instrument_id": [1, 2],
            "symbol": ["A", "B"],
            "series": ["ES", "ES"],
            "expiration": pd.to_datetime(["2025-08-29"] * 2),
            "strike": [6000.0, 6100.0],
            "cp_flag": ["P", "C"],
            "underlying": ["ESU5"] * 2,
        }
    )
    asked = []

    def pull(name, query):
        asked.append(query["symbols"])
        return pd.DataFrame([bbo_row("2025-08-05 20:00:00", 2, 1.0, 1.5)])

    rows = pull_session("2025-08-05", contracts, pull)
    assert asked == [[1, 2]]  # both instruments of the nearest expiry, nothing else
    assert (
        rows["instrument_id"].tolist() == [2] and rows["days_to_expiry"].iloc[0] == 24
    )
    empty = pull_session("2025-08-05", contracts, lambda name, query: pd.DataFrame())
    assert empty.empty
    rows.to_parquet(tmp_path / "2025-08-05.parquet")
    empty.to_parquet(tmp_path / "2025-08-06.parquet")  # a holiday adds nothing
    assert load_cached_sessions(tmp_path)["instrument_id"].tolist() == [2]


def test_open_day_without_quotes_is_not_cached_but_a_holiday_is(tmp_path, monkeypatch):
    """An open session that returns nothing (an outage) is asked for again next run."""
    import types

    import pull_databento

    columns = ["date", "instrument_id"]
    monkeypatch.setattr(pull_databento, "option_contracts", lambda definitions: None)
    monkeypatch.setattr(
        pull_databento,
        "pull_session",
        lambda session, contracts, pull: pd.DataFrame(columns=columns),
    )
    monkeypatch.setattr(pull_databento, "with_retry", lambda fn, *a, **k: fn(*a, **k))
    data = types.SimpleNamespace(to_df=lambda: pd.DataFrame({"a": [1]}))
    client = types.SimpleNamespace(
        metadata=types.SimpleNamespace(
            get_dataset_range=lambda dataset: {"end": "2030-01-01T00:00:00Z"},
            get_cost=lambda **query: 0.0,
        ),
        timeseries=types.SimpleNamespace(get_range=lambda **query: data),
    )
    with pytest.raises(ValueError, match="No cached closing quotes"):
        pull_es_options("2025-08-29", "2025-09-03", client=client, cache_dir=tmp_path)
    cached = sorted(path.stem for path in tmp_path.glob("*.parquet"))
    assert cached == ["2025-09-01"]  # Labor Day; Aug 29 and Sep 2 will be retried


def test_one_stale_low_quote_does_not_remove_the_strikes_behind_it():
    """A put quoted 0.18/0.20 among puts at 90+ is the bad quote, not its neighbors."""
    puts = pd.DataFrame(
        {
            "date": "2025-10-02",
            "cp_flag": "P",
            "strike": [6760.0, 6755.0, 6750.0, 6740.0, 6730.0],
            "best_bid": [93.0, 0.182, 91.75, 86.0, 82.5],
            "best_offer": [100.75, 0.197, 93.5, 93.25, 89.75],
        }
    )
    assert no_arbitrage_quotes(puts).tolist() == [True, False, True, True, True]


def test_cost_guard_stops_a_query_that_is_not_free():
    assert_query_is_free(0.0, what="free")
    with pytest.raises(SystemExit):
        assert_query_is_free(0.01, what="not free")


## Retry and outage marker


def test_retry_waits_and_succeeds_after_transient_errors():
    calls, waits = [], []

    def flaky():
        calls.append(1)
        if len(calls) < 3:
            raise ConnectionError("down")
        return "ok"

    result = source_status.retry(
        flaky, source="test", transient=ConnectionError, sleep=waits.append
    )
    assert result == "ok"
    assert waits == [15, 30]


def test_retry_raises_a_bug_at_once(tmp_path, monkeypatch):
    monkeypatch.setattr(source_status, "MARKER", tmp_path / "SOURCE_UNAVAILABLE")
    waits = []

    def bug():
        raise ValueError("not transient")

    with pytest.raises(ValueError):
        source_status.retry(
            bug, source="test", transient=ConnectionError, sleep=waits.append
        )
    assert waits == []
    assert not source_status.MARKER.exists()


def test_retry_records_an_outage_after_the_last_try(tmp_path, monkeypatch):
    monkeypatch.setattr(
        source_status, "MARKER", tmp_path / "out" / "SOURCE_UNAVAILABLE"
    )

    def down():
        raise ConnectionError("still down")

    with pytest.raises(ConnectionError):
        source_status.retry(
            down,
            source="Databento",
            transient=ConnectionError,
            max_tries=3,
            sleep=lambda s: None,
        )
    assert "Databento was unavailable after" in source_status.MARKER.read_text()


## Cleaning: rate, forward, nearest expiry, out-of-the-money, business days


def test_rate_uses_the_last_quote_at_or_before_the_date():
    rates = pd.DataFrame(
        {
            "date": pd.to_datetime(["2025-08-01", "2025-08-04"]),
            "DGS1MO": [4.0, 4.4],
            "DGS3MO": [4.0, 4.4],
        }
    )
    dates = pd.Series(
        pd.to_datetime(["2025-08-02", "2025-08-05"])
    )  # a Saturday and a Tuesday
    got = interpolate_rate(dates, pd.Series([30, 30]), rates)
    assert got.round(4).tolist() == [0.04, 0.044]


def test_rate_falls_back_to_the_quoted_yield_when_one_is_missing():
    rates = pd.DataFrame(
        {"date": pd.to_datetime(["2025-08-01"]), "DGS1MO": [np.nan], "DGS3MO": [5.0]}
    )
    got = interpolate_rate(
        pd.Series(pd.to_datetime(["2025-08-04"])), pd.Series([30]), rates
    )
    assert got.iloc[0] == pytest.approx(0.05)


def test_parity_forward_recovers_the_forward_from_black_prices():
    """Prices at one forward give that forward back, at any strike set."""
    forward, rate, tau, sigma = 6400.0, 0.04, 40 / 365, 0.18
    strikes = np.arange(5000.0, 7800.0, 25.0)
    discount = np.exp(-rate * tau)
    calls = discount * black_forward_price(forward, strikes, sigma, tau, "C")
    puts = discount * black_forward_price(forward, strikes, sigma, tau, "P")
    frame = pd.DataFrame(
        {
            "strike": np.r_[strikes, strikes],
            "cp_flag": ["C"] * len(strikes) + ["P"] * len(strikes),
            "mid": np.r_[calls, puts],
        }
    )
    assert parity_forward(frame, rate, tau) == pytest.approx(forward, abs=1e-6)


def test_parity_forward_is_nan_without_a_strike_that_has_both_sides():
    frame = pd.DataFrame(
        {"strike": [100.0, 105.0], "cp_flag": ["C", "P"], "mid": [1.0, 1.0]}
    )
    assert np.isnan(parity_forward(frame, 0.04, 0.1))


FORWARD, SIGMA, RATE = 6400.0, 0.20, 0.04


def synthetic_session(date, expirations):
    """Quotes priced at one forward and flat volatility, for several expirations.

    ``expirations`` maps (series, expiration) to its underlying future's symbol.
    """
    rows = []
    strikes = np.arange(
        4800.0, 8000.0 + 1, 40.0
    )  # includes 5760 = 0.9 F and 7040 = 1.1 F
    for (series, expiration), underlying in expirations.items():
        days = (pd.Timestamp(expiration) - pd.Timestamp(date)).days
        tau = days / 365
        for flag in ("C", "P"):
            prices = np.exp(-RATE * tau) * black_forward_price(
                FORWARD, strikes, SIGMA, tau, flag
            )
            for strike, price in zip(strikes, prices):
                rows.append(
                    {
                        "date": pd.Timestamp(date),
                        "symbol": f"{series}{strike:.0f}{flag}",
                        "instrument_id": len(rows),
                        "series": series,
                        "expiration": pd.Timestamp(expiration),
                        "days_to_expiry": days,
                        "strike": strike,
                        "cp_flag": flag,
                        "underlying": underlying,
                        "best_bid": 0.99 * price,  # the midpoint is the Black price
                        "best_offer": 1.01 * price,
                    }
                )
    return pd.DataFrame(rows)


@pytest.fixture
def cleaned():
    options = synthetic_session(
        "2025-08-04",
        {
            ("EW", "2025-08-08"): "ESU5",  # 4 days: too close
            ("EW", "2025-08-29"): "ESU5",  # 25 days: the nearest with at least 8
            ("ES", "2025-09-19"): "ESU5",  # 46 days
        },
    )
    rates = pd.DataFrame(
        {"date": [pd.Timestamp("2025-08-01")], "DGS1MO": [4.0], "DGS3MO": [4.0]}
    )
    return clean_es_options(options, rates)


def test_clean_keeps_the_nearest_expiry_with_at_least_eight_days(cleaned):
    panel, counts = cleaned
    assert panel["exdate"].unique().tolist() == [pd.Timestamp("2025-08-29")]
    assert counts["step"].tolist()[2].startswith("At least 8")
    assert counts["rows"].is_monotonic_decreasing


def test_clean_drops_strikes_without_a_valid_quote():
    options = synthetic_session("2025-08-04", {("EW", "2025-08-29"): "ESU5"})
    far_calls = (options["cp_flag"] == "C") & (options["strike"] > 1.12 * FORWARD)
    no_bid = far_calls & (options["strike"] > 1.2 * FORWARD)
    crossed = far_calls & ~no_bid
    options.loc[no_bid, "best_bid"] = np.nan  # nobody bidding
    options.loc[crossed, "best_offer"] = options.loc[
        crossed, "best_bid"
    ]  # ask not > bid
    rates = pd.DataFrame(
        {"date": [pd.Timestamp("2025-08-01")], "DGS1MO": [4.0], "DGS3MO": [4.0]}
    )
    panel, counts = clean_es_options(options, rates)
    calls = panel[panel["cp_flag"] == "C"]
    assert calls["moneyness"].max() <= 1.12 + 1e-9
    assert counts["step"].tolist()[1].startswith("Valid quote")
    assert counts["rows_removed"].iloc[1] == int((no_bid | crossed).sum())


def test_clean_keeps_only_out_of_the_money_options(cleaned):
    panel, _ = cleaned
    puts, calls = panel[panel["cp_flag"] == "P"], panel[panel["cp_flag"] == "C"]
    assert len(puts) > 0 and len(calls) > 0
    assert (puts["strike_price"] < puts["forward"]).all()
    assert (calls["strike_price"] > calls["forward"]).all()


def test_clean_recovers_the_forward_and_the_rate(cleaned):
    panel, _ = cleaned
    assert panel["forward"].iloc[0] == pytest.approx(FORWARD, abs=1e-6)
    assert panel["rate"].iloc[0] == pytest.approx(RATE)


def test_clean_counts_the_expiry_day_for_end_of_month_options_only():
    base = synthetic_session("2025-08-04", {("EW", "2025-08-29"): "ESU5"})
    quarterly = base.assign(series="ES")
    rates = pd.DataFrame(
        {"date": [pd.Timestamp("2025-08-01")], "DGS1MO": [4.0], "DGS3MO": [4.0]}
    )
    eom, _ = clean_es_options(base, rates)
    qtr, _ = clean_es_options(quarterly, rates)
    # Aug 5-28 are 18 sessions after the quote day (Aug 4); the 29th is the 19th
    assert qtr["bus_days_to_settlement"].iloc[0] == 18
    assert eom["bus_days_to_settlement"].iloc[0] == 19


def test_cleaned_panel_feeds_the_tail_measures_unchanged(cleaned):
    """RT and LT from the cleaned E-mini panel equal Black's price at K/F = 1.1 and 0.9."""
    panel, _ = cleaned
    measures = daily_measures(panel)
    tau_cal, tau_bus = 25 / 365, 19 / 252
    for column, flag, moneyness in [("RT", "C", 1.1), ("LT", "P", 0.9)]:
        price = black_forward_price(FORWARD, moneyness * FORWARD, SIGMA, tau_cal, flag)
        assert measures[column].iloc[0] == pytest.approx(
            price / (tau_bus * FORWARD), rel=1e-6
        )


## Data tests on the pulled window (skipped where the data have not been pulled)

DATA_DIR = Path(config("DATA_DIR")) / "databento"
needs_pull = pytest.mark.skipif(
    not (
        (DATA_DIR / "es_options_quotes.parquet").exists()
        and (DATA_DIR / "es_options_clean.parquet").exists()
    ),
    reason="run `python src/pull_databento.py` and `python src/clean_databento.py` first",
)


@needs_pull
def test_every_weekday_of_the_window_has_a_clean_session():
    clean = load_clean_es_options(DATA_DIR)
    expected = pd.bdate_range(config("LIVE_START_DATE"), config("LIVE_END_DATE"))
    assert set(expected) <= set(clean["date"])  # the pull runs on to the present


@needs_pull
def test_clean_panel_has_one_expiry_of_at_least_eight_days_per_session():
    clean = load_clean_es_options(DATA_DIR)
    assert (clean.groupby("date")["exdate"].nunique() == 1).all()
    assert (clean["cal_days_to_expiry"] >= 8).all()
    assert not clean.duplicated(["date", "instrument_id"]).any()


@needs_pull
def test_tail_measures_are_finite_and_non_negative():
    """Every session's RT, LT and QV are finite, and the tails non-negative. (Calls often
    have no bid out to 1.1; the measure then uses the deepest strike, footnote 29.)
    Whether puts reach K/F = 0.9 is checked on the monitor's usable days, in
    ``test_monitor.py``."""
    measures = daily_measures(load_clean_es_options(DATA_DIR))
    assert measures[["RT", "LT", "QV"]].notna().all().all()
    assert (measures[["RT", "LT"]] >= 0).all().all()


## Validation against OptionMetrics (the same month of SPX options, same expiry)

OM_LIVE_DIR = Path(config("DATA_DIR")) / "optionmetrics_live"
needs_om = pytest.mark.skipif(
    not (OM_LIVE_DIR / "spx_options.parquet").exists(),
    reason="run `python src/pull_optionmetrics.py live` first (needs WRDS)",
)
# What each bound allows for. The two sources are not the same instrument: SPX
# options against options on the E-mini future, quoted at 4:15 p.m. Eastern against
# 3:00 p.m. Central. Left-tail and variance measures should agree to a few percent.
# The right tail is built from calls quoted a tick or two wide (0.05-0.10 points), so
# a single tick moves it by a visible fraction; with only a handful of shared days its
# average ratio is checked against a wider band, not its day-by-day gap or correlation.
MIN_COMMON_DAYS = 5  # days both panels share an expiry (6 in August 2025)
MAX_LT_GAP, MAX_VOL_GAP = 0.05, 0.03  # largest daily relative gap
RT_RATIO_BOUNDS = (0.85, 1.15)  # average of E-mini RT over SPX RT
MAX_FORWARD_GAP = 0.001  # E-mini future against the SPX forward, relative


def measures_on_common_expiry():
    """RT, LT, QV and the forward from each source, on the one expiry both use each day.

    The live rule (nearest expiry with at least 8 days) picks different expiries in
    the two sources on some days of the window, and the tail measures depend on the
    maturity; forcing SPX onto the expiry the E-mini panel uses isolates the
    difference in the data. The SPX cleaning keeps only the standard AM-settled
    monthlies, so this leaves the days on which the E-mini panel is also on one
    (August 22-29, 2025: the September 19 expiry); on earlier days its nearest
    expiry is the August 29 end-of-month, which SPX has only as a PM-settled weekly.
    """
    options, forwards, zero_curve = load_live_window(config("DATA_DIR"))
    es_panel = load_clean_es_options(DATA_DIR)
    expiry = es_panel.groupby("date")["exdate"].first().rename("es_exdate")
    options = options.join(expiry, on="date")
    spx_panel, _ = clean_spx_options(
        options[options["exdate"] == options["es_exdate"]], forwards, zero_curve
    )
    spx = daily_measures(spx_panel).set_index("date")
    e_mini = daily_measures(es_panel).set_index("date")
    return spx.join(e_mini, lsuffix="_spx", rsuffix="_es", how="inner")


@needs_pull
@needs_om
def test_emini_measures_match_optionmetrics_on_the_same_expiry():
    both = measures_on_common_expiry()
    assert len(both) >= MIN_COMMON_DAYS
    assert (
        both["bus_days_to_settlement_spx"] == both["bus_days_to_settlement_es"]
    ).all()
    gap = lambda name: ((both[f"{name}_es"] / both[f"{name}_spx"]) - 1).abs()
    assert gap("LT").max() < MAX_LT_GAP
    assert gap("QV").max() < 2 * MAX_VOL_GAP  # variance gap is about twice the vol gap
    ratio = (both["RT_es"] / both["RT_spx"]).mean()
    assert RT_RATIO_BOUNDS[0] < ratio < RT_RATIO_BOUNDS[1]


@needs_pull
@needs_om
def test_emini_forward_matches_the_spx_forward_on_the_same_expiry():
    both = measures_on_common_expiry()
    assert (
        (both["forward_es"] / both["forward_spx"]) - 1
    ).abs().max() < MAX_FORWARD_GAP
