"""Tests for the live monitor's report exhibits (monitor_report.py)."""

import pandas as pd
import pytest

from monitor_report import (
    check_macros,
    comparison_table,
    filter_macros,
    index_macros,
    replication_index,
)


def premia(n=30):
    """A small replication panel: the first five days have no P part."""
    days = pd.bdate_range("2004-01-02", periods=n)
    out = pd.DataFrame({"date": days})
    out["vrp_q_left"] = 0.010
    out["vrp_q_right"] = 0.001
    out["vrp_p_left"] = 0.0001
    out["vrp_p_right"] = 0.0002
    out.loc[:4, ["vrp_p_left", "vrp_p_right"]] = float("nan")
    return out


def test_replication_index_is_p_less_q_on_the_left_minus_the_same_on_the_right():
    index = replication_index(premia())
    assert len(index) == 25  # the days without a P part are dropped
    expected = (0.0001 - 0.010) - (0.0002 - 0.001)
    assert index["fi"].iloc[0] == pytest.approx(expected)
    assert index["fi_ma22"].isna().sum() == 21  # first value on the 22nd day
    assert index["fi_ma22"].iloc[-1] == pytest.approx(expected)


def test_comparison_table_has_one_column_per_index_and_percent_signs_stay_plain():
    index = replication_index(premia())
    table = comparison_table(index, index)
    assert list(table.columns) == ["", "Replication", "Monitor"]
    row = table[table[""].str.startswith("P part as a share of the Q part, left")]
    assert row["Monitor"].iloc[0].endswith("%")  # escaping happens only in the .tex


def test_index_macros_report_the_level_and_the_worst_day():
    monitor = replication_index(premia())
    monitor.loc[7, "fi"] = -0.2
    macros = index_macros(replication_index(premia()), monitor)
    assert macros["MonitorLowestIndex"] == "$-$0.200"
    assert macros["MonitorDays"] == "25"
    assert macros["MonitorPositiveDays"] == "0"


def test_check_macros_read_the_numbers_back_from_the_validation_table():
    checks = pd.DataFrame(
        {
            "Check": [
                "NYSE trading days with a usable index value",
                "Parity forward within tolerance of the traded future (usable days)",
                "Daily continuous variation, E-mini against SPY: correlation (137 days)",
                "Daily continuous variation: ratio of means",
                "Overnight return, E-mini against SPY: correlation",
                "Front-contract rolls, calendar days before expiry",
                "Largest overnight return",
            ],
            "Result": [
                "339 of 340",
                "97.1% of 339 days; median gap 0.010%, largest 7.13%",
                "0.995",
                "0.992",
                "0.980",
                "5 of 5 rolls, between 4 and 6",
                "3.60%",
            ],
            "Met": ["", "yes", "yes", "yes", "no", "yes", "yes"],
        }
    )
    m = check_macros(checks)
    assert (m["MonitorUsableDays"], m["MonitorSessions"]) == ("339", "340")
    assert (m["MonitorParityShare"], m["MonitorParityLargestGap"]) == ("97.1", "7.13")
    assert m["MonitorCVDays"] == "137"
    assert (m["MonitorChecksMet"], m["MonitorChecks"]) == ("5", "6")
    assert (m["MonitorRollMin"], m["MonitorRollMax"]) == ("4", "6")
    assert m["MonitorRollRange"] == "4 to 6"


def test_check_macros_fail_loudly_when_a_check_row_is_missing():
    checks = pd.DataFrame(
        {"Check": ["Largest overnight return"], "Result": ["3%"], "Met": ["yes"]}
    )
    with pytest.raises(ValueError):
        check_macros(checks)


def test_filter_macros_use_the_first_and_last_step():
    counts = pd.DataFrame({"rows": [1000, 600, 500], "rows_removed": [0, 400, 100]})
    assert filter_macros(counts) == {
        "MonitorQuotesPulled": "1{,}000",
        "MonitorQuotesKept": "500",
        "MonitorQuotesKeptShare": "50",
        "MonitorQuotesArbitrage": "100",
    }


def test_months_are_listed_once_and_joined_with_and():
    from monitor_report import month_list

    days = pd.to_datetime(["2008-09-15", "2007-05-02", "2007-05-03"])
    assert month_list(days) == "May 2007 and September 2008"
    assert month_list(days[:1]) == "September 2008"


def test_the_lowest_day_reports_its_distance_to_expiry_and_the_next_days_volatility():
    from monitor_report import near_expiry_macros

    monitor = pd.DataFrame(
        {
            "fi": [-0.01, -0.15, -0.02],
            "bus_days_to_settlement": [6, 5, 17],
            "QV": [0.04, 0.25, 0.0784],
        }
    )
    assert near_expiry_macros(monitor) == {
        "MonitorLowestBusDays": "5",
        "MonitorLowestVol": "50",
        "MonitorNextVol": "28",
    }
