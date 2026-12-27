"""Do the conclusions survive other periods, event definitions and sources?"""

import json
import os
from concurrent.futures import ProcessPoolExecutor
from dataclasses import asdict
from pathlib import Path

import numpy as np
import pandas as pd

from grid_collapse.analysis import compare
from grid_collapse.analysis.clock import days_since, year_edges
from grid_collapse.analysis.explore import (
    detection_rate_after_thinning,
    dispersion_test,
)
from grid_collapse.data.load import load_events, load_nerc_counts

ROOT = Path(__file__).resolve().parents[1]
FIRST, LAST = "2021-01-01", "2026-06-30"
N_SIMULATIONS = 2_000
# The split is where NERC starts to give dates, not a point chosen from the results.
ERAS = {"2013-2020": (2013, 2020), "2021-2025": (2021, 2025)}


def compare_eras(counts: pd.DataFrame) -> dict:
    counts = counts[counts["period_end"] <= "2025-12-31"]
    kinds = {"all": counts, "total": counts[counts["collapse_type"] == "total"]}
    results = {}
    for kind, rows in kinds.items():
        monthly = rows.groupby("period_start")["count"].sum()
        months = {
            era: monthly[monthly.index.year.isin(range(first, last + 1))]
            for era, (first, last) in ERAS.items()
        }
        results[kind] = {
            era: {
                "collapses": int(era_counts.sum()),
                "constant_rate": asdict(
                    dispersion_test(era_counts, era_counts.index.days_in_month)
                ),
                "rate_varies_by_year": asdict(
                    dispersion_test(
                        era_counts,
                        era_counts.index.days_in_month,
                        era_counts.index.year,
                    )
                ),
            }
            for era, era_counts in months.items()
        }
        old, recent = months.values()
        same_rate = round(recent.sum() * len(old) / len(recent))
        results[kind]["old_bunching_found_at_recent_rate"] = {
            "events_kept": same_rate,
            "share_found": detection_rate_after_thinning(
                old, old.index.days_in_month, old.index.year, same_rate
            ),
        }
    return results


def event_sets(events: pd.DataFrame) -> dict[str, pd.DataFrame]:
    nerc, restart = events["in_nerc"], events["during_restoration"]
    disputed = events["disputed"] & ~restart
    return {
        "nerc": events[nerc],
        "nerc_total_only": events[nerc & (events["collapse_type"] == "total")],
        "nerc_plus_failed_restarts": events[nerc | restart],
        "nerc_plus_disputed": events[nerc | disputed],
        "all_reported": events,
    }


def compare_models(times: np.ndarray) -> dict:
    edges = year_edges(FIRST, LAST)
    fits = compare.fit_all(compare.four_models(edges), times)
    lowest = min(result.aic for result in fits.values())
    hawkes = fits["constant_hawkes"]
    return {
        "events": len(times),
        "best": compare.best_by_aic(fits),
        "aic_above_best": {name: fits[name].aic - lowest for name in fits},
        "alpha": hawkes.alpha,
        "mean_delay_days": 1 / hawkes.beta,
        "triggering_p_value": compare.triggering_p_value(edges, times, N_SIMULATIONS),
    }


def main() -> None:
    sets = event_sets(load_events(ROOT / "data" / "processed"))
    times = [
        np.sort(days_since(FIRST, rows["event_date"], rows["event_time"]).to_numpy())
        for rows in sets.values()
    ]
    with ProcessPoolExecutor(max_workers=min(4, os.cpu_count() or 1)) as pool:
        models = dict(zip(sets, pool.map(compare_models, times), strict=True))
    results = {
        "eras": compare_eras(load_nerc_counts(ROOT / "data" / "raw")),
        "event_definitions": models,
    }
    output = ROOT / "reports" / "results" / "robustness.json"
    output.write_text(json.dumps(results, indent=2) + "\n")
    print(output.read_text())


if __name__ == "__main__":
    main()
