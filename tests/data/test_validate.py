import pandas as pd
import pytest

from grid_collapse.data import validate


def test_good_tables_pass(nerc_events, nerc_counts, media):
    validate.validate_nerc_events(nerc_events)
    validate.validate_nerc_counts(nerc_counts)
    validate.validate_media_reports(media)


@pytest.mark.parametrize(
    ("column", "value", "message"),
    [
        ("record_id", "N1", "duplicate ID"),
        ("event_date", pd.NaT, "missing date"),
        ("event_time", "25:00", "invalid event_time"),
        ("collapse_type", "huge", "unknown collapse type"),
        ("url", "", "missing link"),
    ],
)
def test_bad_nerc_event_is_reported(nerc_events, column, value, message):
    nerc_events.loc[1, column] = value
    with pytest.raises(ValueError, match=message):
        validate.validate_nerc_events(nerc_events)


def test_restoration_must_follow_collapse(nerc_events):
    nerc_events.loc[0, "restored_date"] = pd.Timestamp("2024-10-13")
    with pytest.raises(ValueError, match="N1: restored before collapse"):
        validate.validate_nerc_events(nerc_events)


def test_unknown_claim_is_reported(media):
    media.loc[0, "claim"] = "maybe"
    with pytest.raises(ValueError, match="M1: unknown claim"):
        validate.validate_media_reports(media)


def test_missing_month_is_reported(nerc_counts):
    without_october = nerc_counts.drop(index=[2, 3])
    with pytest.raises(ValueError, match="leave a gap"):
        validate.validate_nerc_counts(without_october)
