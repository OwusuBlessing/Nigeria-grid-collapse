import pytest

from grid_collapse.data.events import build_events, find_count_mismatches


@pytest.fixture
def events(nerc_events, nerc_counts, media):
    table = build_events(nerc_events, nerc_counts, media)
    return table.set_index(table["event_date"].dt.strftime("%m-%d"))


def test_reports_on_one_date_become_one_event(events):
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
    extra = media.iloc[[4]].assign(report_id="M6")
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
