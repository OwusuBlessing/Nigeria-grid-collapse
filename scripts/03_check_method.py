"""Test the method on SIMULATED collapses whose true parameters we choose.

This says how far results from the real data can be trusted. It is not evidence about
the real grid.
"""

import json
import os
from concurrent.futures import ProcessPoolExecutor
from functools import partial
from pathlib import Path

import numpy as np
import pandas as pd

from grid_collapse.analysis import compare
from grid_collapse.analysis.simulate import simulate
from grid_collapse.models.baseline import Baseline

ROOT = Path(__file__).resolve().parents[1]
N_DATA_SETS = 500
MEMORY_DAYS = 5  # average delay before a triggered collapse
DATED_EVENTS, ALL_EVENTS = 26, 151


def year_edges(first: str, last: str) -> tuple[float, ...]:
    """Days from `first` to each new year and to the end of `last`."""
    start, end = pd.Timestamp(first), pd.Timestamp(last) + pd.Timedelta(days=1)
    years = pd.date_range(start, end, freq="YS", inclusive="neither")
    return tuple(float((day - start).days) for day in [start, *years, end])


def scenarios() -> dict[str, tuple]:
    """Name: (yearly edges, true baseline, true rates, true alpha)."""
    dated = year_edges("2021-01-01", "2026-06-30")
    full = year_edges("2013-01-01", "2025-12-31")

    def steady(edges, events, alpha):
        rate = events * (1 - alpha) / edges[-1]
        return edges, Baseline((edges[0], edges[-1])), [rate], alpha

    yearly = Baseline(dated)
    yearly_rates = np.array([4, 6, 3, 9, 2, 2]) / yearly.lengths
    # Six 60-day bad spells, one per year, each five times as risky as other days.
    starts = np.array([75, 440, 1000, 1370, 1650, 1830], dtype=float)
    inner = np.sort(np.concatenate([starts, starts + 60]))
    spells = Baseline((0.0, *inner, dated[-1]))
    relative = np.where(np.arange(len(spells.lengths)) % 2 == 1, 5.0, 1.0)
    spell_rates = relative * DATED_EVENTS / (relative @ spells.lengths)
    return {
        "no_triggering": steady(dated, DATED_EVENTS, 0.0),
        "weak_triggering": steady(dated, DATED_EVENTS, 0.2),
        "medium_triggering": steady(dated, DATED_EVENTS, 0.4),
        "strong_triggering": steady(dated, DATED_EVENTS, 0.6),
        "bad_years_only": (dated, yearly, yearly_rates, 0.0),
        "bad_spells_only": (dated, spells, spell_rates, 0.0),
        "full_period_no_triggering": steady(full, ALL_EVENTS, 0.0),
        "full_period_weak_triggering": steady(full, ALL_EVENTS, 0.2),
    }


def run_one(scenario: tuple, seed: tuple[int, int]) -> dict:
    edges, baseline, rates, alpha = scenario
    rng = np.random.default_rng(seed)
    times = simulate(baseline, rates, alpha, 1 / MEMORY_DAYS, rng)
    fits = compare.fit_all(compare.four_models(edges), times)
    return {
        "events": len(times),
        "best": compare.best_by_aic(fits),
        "alpha_constant": fits["constant_hawkes"].alpha,
        "alpha_varying": fits["varying_hawkes"].alpha,
        "gain_constant": compare.excitation_gain(fits, "constant"),
        "gain_varying": compare.excitation_gain(fits, "varying"),
    }


def main() -> None:
    runs = {}
    with ProcessPoolExecutor(max_workers=min(4, os.cpu_count() or 1)) as pool:
        for number, (name, scenario) in enumerate(scenarios().items()):
            seeds = [(number, i) for i in range(N_DATA_SETS)]
            rows = pool.map(partial(run_one, scenario), seeds, chunksize=25)
            runs[name] = pd.DataFrame(rows)

    summary = {}
    for name, table in runs.items():
        null = runs[
            "full_period_no_triggering"
            if name.startswith("full_period")
            else "no_triggering"
        ]
        result = {
            "true_alpha": scenarios()[name][3],
            "mean_events": float(table["events"].mean()),
            "aic_picks_a_hawkes_model": float(
                table["best"].str.endswith("hawkes").mean()
            ),
        }
        for kind in ("constant", "varying"):
            threshold = null[f"gain_{kind}"].quantile(0.95)
            alphas = table[f"alpha_{kind}"]
            result[f"{kind}_baseline"] = {
                "detected_at_5_percent": float(
                    (table[f"gain_{kind}"] > threshold).mean()
                ),
                "alpha_median": float(alphas.median()),
                "alpha_90_percent_range": alphas.quantile([0.05, 0.95]).tolist(),
            }
        summary[name] = result

    output = ROOT / "reports" / "results" / "simulated_method_check.json"
    note = "SIMULATED data with known parameters. Not evidence about the real grid."
    settings = {"data_sets_per_scenario": N_DATA_SETS, "memory_days": MEMORY_DAYS}
    contents = {"note": note, "settings": settings, "scenarios": summary}
    output.write_text(json.dumps(contents, indent=2) + "\n")
    for name, result in summary.items():
        constant, varying = result["constant_baseline"], result["varying_baseline"]
        low, high = constant["alpha_90_percent_range"]
        print(
            f"{name:28} n={result['mean_events']:5.1f} alpha={result['true_alpha']} "
            f"AIC Hawkes {result['aic_picks_a_hawkes_model']:.0%} | "
            f"detected: constant {constant['detected_at_5_percent']:.0%}, "
            f"varying {varying['detected_at_5_percent']:.0%} | "
            f"alpha-hat {constant['alpha_median']:.2f} ({low:.2f}-{high:.2f}), "
            f"varying {varying['alpha_median']:.2f}"
        )


if __name__ == "__main__":
    main()
