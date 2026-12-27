"""Merge NERC records and media reports into one row per distinct event.

Every event is kept and flagged, so an analysis can choose which ones to include.
Media reports are matched to NERC records by date.
"""

import pandas as pd

from grid_collapse.data.validate import to_timestamp


def build_events(
    nerc_events: pd.DataFrame, nerc_counts: pd.DataFrame, media: pd.DataFrame
) -> pd.DataFrame:
    """Return one row per event, sorted by date.

    Flags:
        in_nerc: NERC counts it, whether or not NERC gives its date.
        in_media: at least one media report calls it a collapse.
        disputed: at least one report says it was not a collapse.
        during_restoration: it began before the previous collapse was fully restored.
    """
    rows = [_from_nerc(record) for record in nerc_events.to_dict("records")]
    known_dates = set(nerc_events["event_date"])
    for date, reports in media.groupby("event_date"):
        if date not in known_dates:
            rows.append(_from_media(date, reports))
    events = pd.DataFrame(rows).sort_values(["event_date", "event_time"])
    events = events.reset_index(drop=True)

    claims = media.groupby("event_date")["claim"].agg(set)
    reported = events["event_date"].map(claims)
    events["in_media"] = [_has(claim, "collapse") for claim in reported]
    events["disputed"] = [_has(claim, "not_collapse") for claim in reported]
    events["during_restoration"] = _during_restoration(events, nerc_events)
    events["in_nerc"] = events["date_source"] == "nerc"
    _mark_undated_nerc_events(events, nerc_counts)

    report_ids = media.groupby("event_date")["report_id"].agg(list)
    events["source_ids"] = [
        ";".join(([own] if own else []) + _as_list(report_ids.get(date)))
        for own, date in zip(events["record_id"], events["event_date"], strict=True)
    ]
    return events[
        [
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
    fields = ("record_id", "event_date", "event_time", "collapse_type")
    return {field: record[field] for field in fields} | {"date_source": "nerc"}


def _from_media(date: pd.Timestamp, reports: pd.DataFrame) -> dict:
    times = reports.loc[reports["event_time"] != "", "event_time"]
    types = reports.loc[reports["collapse_type"] != "unknown", "collapse_type"]
    return {
        "record_id": "",
        "event_date": date,
        "event_time": times.min() if len(times) else "",
        "collapse_type": types.iloc[0] if types.nunique() == 1 else "unknown",
        "date_source": "media",
    }


def _during_restoration(events: pd.DataFrame, nerc_events: pd.DataFrame) -> list[bool]:
    began = to_timestamp(nerc_events["event_date"], nerc_events["event_time"])
    ended = to_timestamp(nerc_events["restored_date"], nerc_events["restored_time"])
    times = to_timestamp(events["event_date"], events["event_time"])
    return [bool(((began < time) & (time < ended)).any()) for time in times]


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
