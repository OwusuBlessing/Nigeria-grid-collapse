"""Check loaded tables. Each check raises ValueError listing every problem found."""

import pandas as pd

NERC_TYPES = {"total", "partial"}
MEDIA_TYPES = NERC_TYPES | {"unknown"}
CLAIMS = {"collapse", "not_collapse"}
EVENT_ID_PATTERN = r"\d{4}-\d{2}-\d{2}[a-z]"
TIME_PATTERN = r"(?:[01]\d|2[0-3]):[0-5]\d"


def validate_nerc_events(events: pd.DataFrame) -> None:
    problems = _check_records(events, "record_id", NERC_TYPES)
    problems += _check_times(events, "restored_time")
    repeated = events["event_id"].duplicated()
    problems += _describe(events, repeated, "record_id", "repeated event ID")
    start = to_timestamp(events["event_date"], events["event_time"])
    end = to_timestamp(events["restored_date"], events["restored_time"])
    problems += _describe(events, end < start, "record_id", "restored before collapse")
    _raise_if_any("nerc_events", problems)


def validate_media_reports(reports: pd.DataFrame) -> None:
    problems = _check_records(reports, "report_id", MEDIA_TYPES)
    problems += _describe(
        reports, ~reports["claim"].isin(CLAIMS), "report_id", "unknown claim"
    )
    early = reports["published_date"] < reports["event_date"]
    problems += _describe(reports, early, "report_id", "published before the event")
    _raise_if_any("media_reports", problems)


def validate_nerc_counts(counts: pd.DataFrame) -> None:
    problems = []
    if not counts["collapse_type"].isin(NERC_TYPES).all():
        problems.append("unknown collapse type")
    if ((counts["count"] < 0) | (counts["count"] % 1 != 0)).any():
        problems.append("counts must be whole numbers of zero or more")
    for collapse_type, rows in counts.groupby("collapse_type"):
        rows = rows.sort_values("period_start")
        if (rows["period_end"] < rows["period_start"]).any():
            problems.append(f"{collapse_type}: a period ends before it starts")
        expected = rows["period_end"].shift() + pd.Timedelta(days=1)
        if (rows["period_start"] != expected).iloc[1:].any():
            problems.append(f"{collapse_type}: periods overlap or leave a gap")
    _raise_if_any("nerc_counts", problems)


def to_timestamp(dates: pd.Series, times: pd.Series) -> pd.Series:
    """Combine date and HH:MM columns. Missing if either part is missing."""
    known = dates.notna() & (times != "")
    hours = pd.to_timedelta((times + ":00").where(known), errors="coerce")
    return dates.where(known) + hours


def _check_records(table: pd.DataFrame, key: str, types: set[str]) -> list[str]:
    checks = {
        "duplicate ID": table[key].duplicated(),
        "missing date": table["event_date"].isna(),
        "unknown collapse type": ~table["collapse_type"].isin(types),
        "invalid event ID": ~table["event_id"].str.fullmatch(EVENT_ID_PATTERN),
        "missing link": ~table["url"].str.startswith("https://"),
    }
    problems = []
    for message, bad in checks.items():
        problems += _describe(table, bad, key, message)
    return problems + _check_times(table, "event_time", key)


def _check_times(table: pd.DataFrame, column: str, key: str = "record_id") -> list[str]:
    bad = (table[column] != "") & ~table[column].str.fullmatch(TIME_PATTERN)
    return _describe(table, bad, key, f"invalid {column}")


def _describe(table: pd.DataFrame, bad: pd.Series, key: str, message: str) -> list[str]:
    return [f"{record}: {message}" for record in table.loc[bad, key]]


def _raise_if_any(name: str, problems: list[str]) -> None:
    if problems:
        raise ValueError(f"{name}: " + "; ".join(problems))
