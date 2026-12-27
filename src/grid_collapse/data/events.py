"""Merge NERC records and media reports into one row per distinct event.

Records are linked by `event_id`, assigned by hand in the raw files: the event's date,
then "a" for the first failure that day, "b" for the second. Every event is kept and
flagged, so an analysis can choose which ones to include.
"""

import pandas as pd

from grid_collapse.data.validate import to_timestamp

# Used when NERC gives no full-restoration time. The longest it reports is 23.5 hours.
ASSUMED_RESTORATION = pd.Timedelta(hours=24)


def build_events(
    nerc_events: pd.DataFrame, nerc_counts: pd.DataFrame, media: pd.DataFrame
) -> pd.DataFrame:
    """Return one row per event, sorted by time.

    Flags:
        in_nerc: NERC counts it, whether or not NERC gives its date.
        in_media: at least one media report calls it a collapse.
        disputed: at least one report says it was not a collapse.
        during_restoration: NERC does not list it, and it began before the previous
            NERC collapse was fully restored.
    """
    rows = [_from_nerc(record) for record in nerc_events.to_dict("records")]
    known = set(nerc_events["event_id"])
    for event_id, reports in media.groupby("event_id"):
        if event_id not in known:
            rows.append(_from_media(event_id, reports))
    events = pd.DataFrame(rows).sort_values("event_id").reset_index(drop=True)

    claims = events["event_id"].map(media.groupby("event_id")["claim"].agg(set))
    events["in_media"] = [_has(claim, "collapse") for claim in claims]
    events["disputed"] = [_has(claim, "not_collapse") for claim in claims]
    events["in_nerc"] = events["date_source"] == "nerc"
    events["during_restoration"] = ~events["in_nerc"] & _soon_after(events, nerc_events)
    _mark_undated_nerc_events(events, nerc_counts)

    report_ids = media.groupby("event_id")["report_id"].agg(list)
    events["source_ids"] = [
        ";".join(([own] if own else []) + _as_list(report_ids.get(event_id)))
        for own, event_id in zip(events["record_id"], events["event_id"], strict=True)
    ]
    return events[
        [
            "event_id",
            "event_date",
            "event_time",
            "collapse_type",
            "date_source",
            "in_nerc",
            "in_media",
            "disputed",
            "during_restoration",
            "source_ids",
        ]
    ]


def find_single_source_events(
    nerc_events: pd.DataFrame, media: pd.DataFrame
) -> list[str]:
    """Events missing from NERC's dates that fewer than two publishers report."""
    publishers = media.groupby("event_id")["publisher"].nunique()
    missing = ~publishers.index.isin(nerc_events["event_id"])
    return publishers.index[missing & (publishers < 2)].tolist()


def find_count_mismatches(
    events: pd.DataFrame, nerc_counts: pd.DataFrame, start: str
) -> pd.DataFrame:
    """List periods from `start` where NERC-counted events differ from NERC's count."""
    periods = _period_totals(nerc_counts)
    periods = periods[periods["period_start"] >= pd.Timestamp(start)].copy()
    dates = events.loc[events["in_nerc"], "event_date"]
    periods["dated"] = [
        int(dates.between(first, last).sum())
        for first, last in zip(
            periods["period_start"], periods["period_end"], strict=True
        )
    ]
    return periods[periods["dated"] != periods["count"]].reset_index(drop=True)


def _from_nerc(record: dict) -> dict:
    fields = ("record_id", "event_id", "event_date", "event_time", "collapse_type")
    return {field: record[field] for field in fields} | {"date_source": "nerc"}


def _from_media(event_id: str, reports: pd.DataFrame) -> dict:
    """Use the earliest reported time, and the type if the reports agree on one."""
    timed = reports[reports["event_time"] != ""]
    first = (timed if len(timed) else reports).sort_values(["event_date", "event_time"])
    types = reports.loc[reports["collapse_type"] != "unknown", "collapse_type"]
    return {
        "record_id": "",
        "event_id": event_id,
        "event_date": first["event_date"].iloc[0],
        "event_time": first["event_time"].iloc[0],
        "collapse_type": types.iloc[0] if types.nunique() == 1 else "unknown",
        "date_source": "media",
    }


def _soon_after(events: pd.DataFrame, nerc_events: pd.DataFrame) -> pd.Series:
    """Whether each event falls between a NERC collapse and its full restoration.

    An event with no known time counts if it shares its date with a NERC collapse.
    """
    began = to_timestamp(nerc_events["event_date"], nerc_events["event_time"])
    ended = to_timestamp(nerc_events["restored_date"], nerc_events["restored_time"])
    ended = ended.fillna(began + ASSUMED_RESTORATION)
    times = to_timestamp(events["event_date"], events["event_time"])
    within = [bool(((began < time) & (time < ended)).any()) for time in times]
    same_day = times.isna() & events["event_date"].isin(nerc_events["event_date"])
    return pd.Series(within, index=events.index) | same_day


def _mark_undated_nerc_events(events: pd.DataFrame, nerc_counts: pd.DataFrame) -> None:
    """Match media-dated events to collapses NERC counts but does not date.

    Only fills a period when the number of undisputed candidates is exactly the
    number missing, so an ambiguous match is never guessed.
    """
    candidate = (
        ~events["in_nerc"]
        & events["in_media"]
        & ~events["disputed"]
        & ~events["during_restoration"]
    )
    for period in _period_totals(nerc_counts).to_dict("records"):
        inside = events["event_date"].between(
            period["period_start"], period["period_end"]
        )
        missing = period["count"] - (inside & events["in_nerc"]).sum()
        if missing > 0 and (inside & candidate).sum() == missing:
            events.loc[inside & candidate, "in_nerc"] = True


def _period_totals(nerc_counts: pd.DataFrame) -> pd.DataFrame:
    keys = ["period_start", "period_end"]
    return nerc_counts.groupby(keys, as_index=False)["count"].sum()


def _has(claims: object, claim: str) -> bool:
    return isinstance(claims, set) and claim in claims


def _as_list(value: object) -> list[str]:
    return value if isinstance(value, list) else []
