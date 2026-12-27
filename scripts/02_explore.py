"""Describe the data, run simple randomness tests and draw the first figures."""

import json
from dataclasses import asdict
from pathlib import Path

import pandas as pd

from grid_collapse import plots
from grid_collapse.analysis.explore import dispersion_test, gaps_in_days
from grid_collapse.data.load import load_nerc_counts

ROOT = Path(__file__).resolve().parents[1]
MONTHLY_UNTIL = "2025-12-31"  # later NERC counts are quarterly
DATED_FROM, DATED_UNTIL = pd.Timestamp("2021-01-01"), pd.Timestamp("2026-06-30")


def main() -> None:
    counts = load_nerc_counts(ROOT / "data" / "raw")
    counts = counts[counts["period_end"] <= MONTHLY_UNTIL]
    monthly = counts.pivot(
        index="period_start", columns="collapse_type", values="count"
    )
    monthly["all"] = monthly["total"] + monthly["partial"]
    days, years = monthly.index.days_in_month, monthly.index.year

    events = pd.read_csv(
        ROOT / "data" / "processed" / "events.csv", parse_dates=["event_date"]
    )
    events = events[events["in_nerc"]]
    gaps = gaps_in_days(events["event_date"].to_numpy())
    mean_gap = ((DATED_UNTIL - DATED_FROM).days + 1) / len(events)

    results = {
        "monthly": {
            "months": len(monthly),
            "collapses": int(monthly["all"].sum()),
            "mean": float(monthly["all"].mean()),
            "variance": float(monthly["all"].var()),
        },
        "dispersion": {
            kind: {
                "constant_rate": asdict(dispersion_test(monthly[kind], days)),
                "rate_varies_by_year": asdict(
                    dispersion_test(monthly[kind], days, groups=years)
                ),
            }
            for kind in ("all", "total")
        },
        "dated_events": {
            "events": len(events),
            "days_per_event": mean_gap,
            "gaps_in_days": gaps.tolist(),
        },
    }
    output = ROOT / "reports" / "results" / "explore.json"
    output.write_text(json.dumps(results, indent=2) + "\n")
    print(output.read_text())

    figures = {
        "yearly_counts": plots.yearly_counts(monthly.groupby(years).sum()),
        "timeline": plots.timeline(events, DATED_UNTIL),
        "gaps": plots.gap_distribution(gaps, mean_gap),
    }
    for name, figure in figures.items():
        figure.savefig(ROOT / "reports" / "figures" / f"{name}.png")


if __name__ == "__main__":
    main()
