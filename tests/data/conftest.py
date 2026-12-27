"""Small made-up tables shared by the data tests."""

import pandas as pd
import pytest


@pytest.fixture
def nerc_events():
    rows = [
        ("N1", "2024-10-14", "18:48", "partial", "2024-10-15", "16:14"),
        ("N2", "2024-10-19", "08:15", "total", None, ""),
    ]
    columns = ["record_id", "event_date", "event_time", "collapse_type"]
    table = pd.DataFrame(rows, columns=columns + ["restored_date", "restored_time"])
    table["event_id"] = table["event_date"] + "a"
    table["event_date"] = pd.to_datetime(table["event_date"])
    table["restored_date"] = pd.to_datetime(table["restored_date"])
    return table.assign(url="https://example.org")


@pytest.fixture
def media():
    rows = [
        ("M1", "2024-09-05", "14:47", "unknown", "collapse"),
        ("M2", "2024-09-05", "", "unknown", "not_collapse"),
        ("M3", "2024-10-15", "09:17", "unknown", "collapse"),
        ("M4", "2024-10-19", "08:15", "unknown", "collapse"),
        ("M5", "2024-11-26", "10:51", "partial", "collapse"),
    ]
    columns = ["report_id", "event_date", "event_time", "collapse_type", "claim"]
    table = pd.DataFrame(rows, columns=columns)
    table["event_id"] = table["event_date"] + "a"
    table["publisher"] = table["report_id"]
    table["event_date"] = pd.to_datetime(table["event_date"])
    return table.assign(url="https://example.org", published_date=table["event_date"])


@pytest.fixture
def nerc_counts():
    rows = [
        ("2024-09-01", "2024-09-30", "total", 0),
        ("2024-09-01", "2024-09-30", "partial", 0),
        ("2024-10-01", "2024-10-31", "total", 1),
        ("2024-10-01", "2024-10-31", "partial", 1),
        ("2024-11-01", "2024-11-30", "total", 0),
        ("2024-11-01", "2024-11-30", "partial", 1),
    ]
    columns = ["period_start", "period_end", "collapse_type", "count"]
    table = pd.DataFrame(rows, columns=columns)
    for column in ("period_start", "period_end"):
        table[column] = pd.to_datetime(table[column])
    return table
