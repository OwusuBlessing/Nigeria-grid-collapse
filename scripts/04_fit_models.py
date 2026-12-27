"""Fit the four models to the real dated collapses, compare them and check them."""

import json
import os
from concurrent.futures import ProcessPoolExecutor
from functools import partial
from pathlib import Path

import numpy as np
import pandas as pd

from grid_collapse import plots
from grid_collapse.analysis import compare
from grid_collapse.analysis.clock import days_since, year_edges
from grid_collapse.analysis.diagnostics import residual_distance, shuffle_test
from grid_collapse.analysis.fit import Fit
from grid_collapse.analysis.simulate import simulate

ROOT = Path(__file__).resolve().parents[1]
FIRST, LAST = "2021-01-01", "2026-06-30"
N_SIMULATIONS = 1_000
MEMORY_DAYS = 5  # fixed in 03_check_method.py, before fitting the real data
WINDOWS = (30, 60, 90)


def refit_simulated(edges: tuple[float, ...], source: Fit, name: str, seed: int):
    """Simulate from a fitted model, then refit all four models."""
    beta = source.beta or 1.0
    rng = np.random.default_rng([seed, sum(name.encode())])
    times = simulate(source.model.baseline, source.rates, source.alpha, beta, rng)
    fits = compare.fit_all(compare.four_models(edges), times)
    return {
        "gain_constant": compare.excitation_gain(fits, "constant"),
        "gain_varying": compare.excitation_gain(fits, "varying"),
        "alpha": fits[name].alpha,
        "delay": 1 / fits[name].beta if fits[name].beta else np.nan,
        "distance": residual_distance(fits[name], times),
    }


def share_at_least(simulated: pd.Series, observed: float) -> float:
    return float(((simulated >= observed - 1e-9).sum() + 1) / (len(simulated) + 1))


def main() -> None:
    events = pd.read_csv(
        ROOT / "data" / "processed" / "events.csv",
        parse_dates=["event_date"],
        dtype={"event_time": str},
        keep_default_na=False,
    )
    events = events[events["in_nerc"].astype(str) == "True"]
    times = days_since(FIRST, events["event_date"], events["event_time"])
    times = np.sort(times.to_numpy())
    edges = year_edges(FIRST, LAST)
    fits = compare.fit_all(compare.four_models(edges), times)

    simulated = {}
    with ProcessPoolExecutor(max_workers=min(4, os.cpu_count() or 1)) as pool:
        for name, result in fits.items():
            task = partial(refit_simulated, edges, result, name)
            rows = pool.map(task, range(N_SIMULATIONS), chunksize=25)
            simulated[name] = pd.DataFrame(rows)

    lowest = min(result.aic for result in fits.values())
    models = {}
    for name, result in fits.items():
        distance = residual_distance(result, times)
        models[name] = {
            "parameters": result.model.n_parameters,
            "log_likelihood": result.log_likelihood,
            "aic": result.aic,
            "aic_above_best": result.aic - lowest,
            "rates_per_year": (result.rates * 365.25).tolist(),
            "timing_check_p": share_at_least(simulated[name]["distance"], distance),
        }
        if result.model.excited:
            runs = simulated[name]
            models[name] |= {
                "alpha": result.alpha,
                "alpha_90_percent_range": runs["alpha"].quantile([0.05, 0.95]).tolist(),
                "mean_delay_days": 1 / result.beta,
                "delay_90_percent_range": runs.loc[runs["alpha"] > 0.01, "delay"]
                .quantile([0.05, 0.95])
                .tolist(),
            }
    triggering = {}
    for kind in ("constant", "varying"):
        gain = compare.excitation_gain(fits, kind)
        null = simulated[f"{kind}_poisson"][f"gain_{kind}"]
        triggering[f"{kind}_baseline"] = {
            "gain": gain,
            "p_value": share_at_least(null, gain),
        }
    shuffled = {
        f"{window}_days": shuffle_test(times, edges[-1], window, MEMORY_DAYS)
        for window in WINDOWS
    }
    results = {
        "events": len(times),
        "period": [FIRST, LAST],
        "models": models,
        "adding_triggering": triggering,
        "closer_than_bad_spells_explain_p": shuffled,
    }
    output = ROOT / "reports" / "results" / "models.json"
    output.write_text(json.dumps(results, indent=2) + "\n")
    print(output.read_text())

    best = fits["constant_hawkes"]
    grid = np.arange(0, edges[-1], 0.25)
    weekly = 7 * best.model.rate_at(best.parameters, times, grid)
    start = pd.Timestamp(FIRST)
    risk = pd.Series(weekly, index=start + pd.to_timedelta(grid, unit="D"))
    figure = plots.fitted_risk(risk, start + pd.to_timedelta(times, unit="D"))
    figure.savefig(ROOT / "reports" / "figures" / "fitted_risk.png")


if __name__ == "__main__":
    main()
