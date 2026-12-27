"""Fit the four models to the same collapses and compare them."""

import numpy as np

from grid_collapse.analysis.fit import Fit, fit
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
