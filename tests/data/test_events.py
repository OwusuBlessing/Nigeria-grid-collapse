import pandas as pd
import pytest

from grid_collapse.data.events import (
    build_events,
    find_count_mismatches,
    find_single_source_events,
)


@pytest.fixture
def events(nerc_events, nerc_counts, media):
    table = build_events(nerc_events, nerc_counts, media)
    return table.set_index(table["event_date"].dt.strftime("%m-%d"))


def test_records_with_one_id_become_one_event(events):
    assert list(events.index) == ["09-05", "10-14", "10-15", "10-19", "11-26"]
    assert events.loc["10-19", "source_ids"] == "N2;M4"
    assert events.loc["10-19", "in_media"]


def test_denied_collapse_is_disputed_and_not_counted(events):
    assert events.loc["09-05", "disputed"]
    assert not events.loc["09-05", "in_nerc"]


def test_failure_before_full_restoration_is_flagged(events):
    assert events["during_restoration"].tolist() == [False, False, True, False, False]
    assert not events.loc["10-15", "in_nerc"]


def test_media_date_fills_a_collapse_nerc_counts_but_does_not_date(events):
    assert events.loc["11-26", "in_nerc"]
    assert events.loc["11-26", "date_source"] == "media"


def test_ambiguous_match_is_not_guessed(nerc_events, nerc_counts, media):
    extra = media.iloc[[4]].assign(report_id="M6", event_id="2024-11-28a")
    extra["event_date"] = extra["event_date"].map(lambda date: date.replace(day=28))
    reports = type(media)(media.to_dict("records") + extra.to_dict("records"))
    events = build_events(nerc_events, nerc_counts, reports)
    assert not events.loc[events["event_date"].dt.month == 11, "in_nerc"].any()
    mismatches = find_count_mismatches(events, nerc_counts, "2024-09-01")
    assert mismatches["count"].tolist() == [1]
    assert mismatches["dated"].tolist() == [0]


def test_matching_counts_give_no_mismatches(nerc_events, nerc_counts, media):
    events = build_events(nerc_events, nerc_counts, media)
    assert find_count_mismatches(events, nerc_counts, "2024-09-01").empty


def test_second_failure_on_one_day_stays_separate(nerc_events, nerc_counts, media):
    """No time is known, but it shares the day with a NERC collapse."""
    extra = media.iloc[[3]].assign(report_id="M7", event_id="2024-10-19b")
    reports = pd.concat([media, extra.assign(event_time="")], ignore_index=True)
    events = build_events(nerc_events, nerc_counts, reports).set_index("event_id")
    assert events.loc["2024-10-19b", "during_restoration"]
    assert not events.loc["2024-10-19a", "during_restoration"]


def test_day_is_assumed_when_restoration_time_is_unknown(
    nerc_events, nerc_counts, media
):
    late = media.iloc[[3]].assign(report_id="M8", event_id="2024-10-20a")
    late["event_date"] = pd.Timestamp("2024-10-20")
    for time, expected in (("08:00", True), ("08:30", False)):
        reports = pd.concat([media, late.assign(event_time=time)], ignore_index=True)
        events = build_events(nerc_events, nerc_counts, reports).set_index("event_id")
        assert events.loc["2024-10-20a", "during_restoration"] == expected


def test_media_only_events_need_two_publishers(nerc_events, media):
    single = find_single_source_events(nerc_events, media)
    assert single == ["2024-10-15a", "2024-11-26a"]
