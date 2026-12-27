"""Fit the four models to the same collapses and compare them."""

import numpy as np

from grid_collapse.analysis.fit import Fit, fit
from grid_collapse.analysis.simulate import simulate
from grid_collapse.models.baseline import Baseline
from grid_collapse.models.point_process import PointProcess


def four_models(edges: tuple[float, ...]) -> dict[str, PointProcess]:
    """The four models. `edges` are the times at which the varying baseline changes."""
    constant, varying = Baseline((edges[0], edges[-1])), Baseline(edges)
    return {
        "constant_poisson": PointProcess(constant, excited=False),
        "varying_poisson": PointProcess(varying, excited=False),
        "constant_hawkes": PointProcess(constant, excited=True),
        "varying_hawkes": PointProcess(varying, excited=True),
    }


def fit_all(models: dict[str, PointProcess], times: np.ndarray) -> dict[str, Fit]:
    return {name: fit(model, times) for name, model in models.items()}


def best_by_aic(fits: dict[str, Fit]) -> str:
    return min(fits, key=lambda name: fits[name].aic)


def excitation_gain(fits: dict[str, Fit], baseline: str) -> float:
    """Likelihood-ratio statistic for adding excitation to a baseline.

    `baseline` is "constant" or "varying". Zero means excitation adds nothing. Compare
    it with simulated data that has no excitation, not with a chi-squared table: alpha
    = 0 is on the edge of its range, and beta then has no meaning.
    """
    excited, poisson = fits[f"{baseline}_hawkes"], fits[f"{baseline}_poisson"]
    return 2 * (excited.log_likelihood - poisson.log_likelihood)


def triggering_p_value(
    edges: tuple[float, ...], times: np.ndarray, n_simulations: int, seed: int = 0
) -> float:
    """Chance of a gain this large, over a constant baseline, without triggering."""
    models = {
        name: model
        for name, model in four_models(edges).items()
        if name.startswith("constant")
    }
    fits = fit_all(models, times)
    observed = excitation_gain(fits, "constant")
    poisson = fits["constant_poisson"]
    rng = np.random.default_rng(seed)
    as_large = 0
    for _ in range(n_simulations):
        fake = simulate(poisson.model.baseline, poisson.rates, 0.0, 1.0, rng)
        gain = excitation_gain(fit_all(models, fake), "constant") if len(fake) else 0.0
        as_large += gain >= observed - 1e-9
    return (as_large + 1) / (n_simulations + 1)
