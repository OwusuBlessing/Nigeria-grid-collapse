import pandas as pd
import pytest

from grid_collapse.data import load

HEADER = "period_start,period_end,collapse_type,count,document,url,notes\n"


def test_counts_have_dates_and_numbers(tmp_path):
    row = "2024-01-01,2024-01-31,total,3,Report,https://example.org,\n"
    (tmp_path / load.NERC_COUNTS_FILE).write_text(HEADER + row)
    counts = load.load_nerc_counts(tmp_path)
    assert counts.loc[0, "period_start"] == pd.Timestamp("2024-01-01")
    assert counts.loc[0, "count"] == 3
    assert counts.loc[0, "notes"] == ""


def test_bad_date_is_rejected(tmp_path):
    row = "2024-02-30,2024-02-29,total,3,Report,https://example.org,\n"
    (tmp_path / load.NERC_COUNTS_FILE).write_text(HEADER + row)
    with pytest.raises(ValueError):
        load.load_nerc_counts(tmp_path)


def test_event_flags_are_true_or_false(tmp_path):
    header = "event_date,event_time,in_nerc,in_media,disputed,during_restoration\n"
    row = "2024-10-15,,False,True,False,True\n"
    (tmp_path / load.EVENTS_FILE).write_text(header + row)
    event = load.load_events(tmp_path).iloc[0]
    assert not event["in_nerc"]
    assert event["in_media"]
    assert event["event_time"] == ""
