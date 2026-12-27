"""Convert calendar dates to days since the start of the study, and back."""

import pandas as pd


def year_edges(first: str, last: str) -> tuple[float, ...]:
    """Days from `first` to each new year, ending when `last` is over."""
    start, end = pd.Timestamp(first), pd.Timestamp(last) + pd.Timedelta(days=1)
    years = pd.date_range(start, end, freq="YS", inclusive="neither")
    return tuple(float((day - start).days) for day in [start, *years, end])


def days_since(first: str, dates: pd.Series, times: pd.Series) -> pd.Series:
    """Days from `first` to each event. An unknown time of day is taken as noon."""
    clock = pd.to_timedelta(times.where(times != "", "12:00") + ":00")
    return (dates + clock - pd.Timestamp(first)) / pd.Timedelta(days=1)
