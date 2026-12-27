"""Read the raw CSV files into tables with proper types."""

from pathlib import Path

import pandas as pd

NERC_EVENTS_FILE = "nerc_events.csv"
NERC_COUNTS_FILE = "nerc_counts.csv"
MEDIA_REPORTS_FILE = "media_reports.csv"
EVENTS_FILE = "events.csv"


def load_nerc_events(raw_dir: Path) -> pd.DataFrame:
    """Load dated collapses from NERC reports."""
    return _read(Path(raw_dir) / NERC_EVENTS_FILE, ["event_date", "restored_date"])


def load_nerc_counts(raw_dir: Path) -> pd.DataFrame:
    """Load NERC collapse counts per period and collapse type."""
    counts = _read(Path(raw_dir) / NERC_COUNTS_FILE, ["period_start", "period_end"])
    return counts.assign(count=pd.to_numeric(counts["count"], errors="raise"))


def load_media_reports(raw_dir: Path) -> pd.DataFrame:
    """Load media reports, including those that deny a collapse."""
    return _read(Path(raw_dir) / MEDIA_REPORTS_FILE, ["event_date", "published_date"])


def load_events(processed_dir: Path) -> pd.DataFrame:
    """Load the merged event table built by 01_build_dataset.py."""
    events = _read(Path(processed_dir) / EVENTS_FILE, ["event_date"])
    for column in ("in_nerc", "in_media", "disputed", "during_restoration"):
        events[column] = events[column].map({"True": True, "False": False}).astype(bool)
    return events


def _read(path: Path, date_columns: list[str]) -> pd.DataFrame:
    """Read a CSV as text, then parse dates. Blank text stays as an empty string."""
    table = pd.read_csv(path, dtype=str, keep_default_na=False)
    for column in date_columns:
        blank = table[column] == ""
        table[column] = pd.to_datetime(
            table[column].mask(blank), format="%Y-%m-%d", errors="raise"
        )
    return table
