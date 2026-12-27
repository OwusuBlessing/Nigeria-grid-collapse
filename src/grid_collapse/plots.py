"""Draw figures from results that are already calculated."""

import numpy as np
import pandas as pd
from matplotlib.figure import Figure
from matplotlib.ticker import PercentFormatter

INK, MUTED, GRID, SURFACE = "#191919", "#666666", "#e6e6e6", "#ffffff"
COLOURS = {"total": "#257de0", "partial": "#f47230"}


def yearly_counts(counts: pd.DataFrame) -> Figure:
    """Stacked columns. `counts` has years as index, `total` and `partial` columns."""
    figure, axes = _canvas("NERC-recorded grid collapses per year", grid="y")
    base = np.zeros(len(counts))
    for kind, colour in COLOURS.items():
        axes.bar(
            counts.index,
            counts[kind],
            bottom=base,
            width=0.5,
            color=colour,
            edgecolor=SURFACE,
            linewidth=1.5,
            label=kind.capitalize(),
        )
        base += counts[kind].to_numpy()
    for year, height in zip(counts.index, base, strict=True):
        axes.annotate(
            f"{height:.0f}",
            (year, height),
            xytext=(0, 4),
            textcoords="offset points",
            ha="center",
            color=INK,
            fontsize=9,
        )
    axes.set_xticks(counts.index)
    axes.set_ylabel("Collapses", color=MUTED)
    _legend(axes)
    return figure


def timeline(events: pd.DataFrame, end: pd.Timestamp) -> Figure:
    """One row per year, one dot per collapse. Data stop at `end`.

    A dot within a week of the previous one is raised so that both stay visible.
    """
    figure, axes = _canvas(
        "Dated grid collapses (raised dot: within a week of the last)", grid="y"
    )
    years = range(events["event_date"].dt.year.min(), end.year + 1)
    events = events.sort_values("event_date")
    close = events["event_date"].diff() <= pd.Timedelta(days=7)
    events = events.assign(height=events["event_date"].dt.year - 0.3 * close)
    for kind, colour in COLOURS.items():
        rows = events[events["collapse_type"] == kind]
        axes.scatter(
            rows["event_date"].dt.dayofyear,
            rows["height"],
            s=75,
            color=colour,
            edgecolor=SURFACE,
            linewidth=1.5,
            label=kind.capitalize(),
            zorder=3,
        )
    axes.annotate(
        "no NERC data yet",
        (end.dayofyear + 6, end.year),
        va="center",
        color=MUTED,
        fontsize=9,
        bbox={"facecolor": SURFACE, "edgecolor": "none", "pad": 2},
    )
    month_starts = pd.date_range("2023-01-01", periods=12, freq="MS")
    axes.set_xticks(month_starts.dayofyear, month_starts.strftime("%b"))
    axes.set_xlim(-5, 371)
    axes.set_yticks(list(years))
    axes.set_ylim(end.year + 0.6, years[0] - 0.6)
    _legend(axes)
    return figure


def gap_distribution(gaps: np.ndarray, mean_gap: float) -> Figure:
    """Observed gaps against those expected from constant-rate random collapses."""
    figure, axes = _canvas("Days between consecutive collapses", grid="both")
    ordered = np.sort(gaps)
    share = np.arange(1, len(ordered) + 1) / len(ordered)
    limit = ordered[-1] * 1.05
    axes.step(
        np.concatenate([[0], ordered, [limit]]),
        np.concatenate([[0], share, [1]]),
        where="post",
        color=COLOURS["total"],
        linewidth=2,
        label="Observed",
    )
    days = np.linspace(0, limit, 300)
    axes.plot(
        days,
        1 - np.exp(-days / mean_gap),
        color=MUTED,
        linewidth=1.5,
        linestyle=(0, (6, 4)),
        label="Expected if random at a constant rate",
    )
    axes.set_xlim(0, limit)
    axes.set_ylim(0, 1.02)
    axes.yaxis.set_major_formatter(PercentFormatter(1))
    axes.set_xlabel("Days since the previous collapse", color=MUTED)
    axes.set_ylabel("Share of gaps this short or shorter", color=MUTED)
    _legend(axes)
    return figure


def fitted_risk(risk: pd.Series, events: pd.Series) -> Figure:
    """Modelled risk over time, with a mark on the axis for each collapse."""
    figure, axes = _canvas(
        "Collapse risk if triggering is assumed (not the best model)", grid="y"
    )
    axes.plot(
        risk.index,
        risk,
        color=COLOURS["total"],
        linewidth=1.5,
        label="Fitted rate (Hawkes, constant baseline)",
    )
    axes.plot(
        events,
        np.full(len(events), -0.05 * risk.max()),
        "|",
        color=INK,
        markersize=10,
        label="Collapse",
    )
    axes.set_ylim(-0.1 * risk.max(), 1.05 * risk.max())
    axes.set_yticks([tick for tick in axes.get_yticks() if 0 <= tick <= risk.max()])
    axes.set_xlim(risk.index[0], risk.index[-1])
    axes.set_ylabel("Expected collapses per week", color=MUTED)
    _legend(axes)
    return figure


def _canvas(title: str, grid: str):
    figure = Figure(figsize=(8, 4.5), dpi=200, facecolor=SURFACE, layout="constrained")
    axes = figure.add_subplot()
    axes.set_title(title, loc="left", color=INK, fontsize=12, pad=30)
    axes.grid(axis=grid, color=GRID, linewidth=0.8)
    axes.set_axisbelow(True)
    axes.tick_params(colors=MUTED, length=0)
    axes.spines[["top", "right", "left"]].set_visible(False)
    axes.spines["bottom"].set_color(GRID)
    return figure, axes


def _legend(axes) -> None:
    axes.legend(
        loc="lower left",
        bbox_to_anchor=(-0.01, 1.0),
        ncols=2,
        frameon=False,
        labelcolor=MUTED,
    )
