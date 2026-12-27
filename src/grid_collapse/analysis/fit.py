"""Find the parameters that make the observed collapses most likely."""

from dataclasses import dataclass

import numpy as np
from scipy.optimize import minimize

from grid_collapse.models.point_process import PointProcess

# Alpha below 1 keeps collapses from multiplying for ever. Beta covers average delays
# from half a day (dates are often known only to the day) to 90 days (slower changes
# cannot be told apart from a changing baseline).
ALPHA_BOUNDS = (0.0, 0.99)
BETA_BOUNDS = (1 / 90, 2.0)
ALPHA_STARTS = (0.1, 0.5)
BETA_STARTS = (1 / 30, 1 / 5, 1.0)


@dataclass(frozen=True)
class Fit:
    model: PointProcess
    parameters: np.ndarray
    log_likelihood: float

    @property
    def aic(self) -> float:
        """Lower is better: poor fit and extra parameters both raise it."""
        return 2 * self.model.n_parameters - 2 * self.log_likelihood

    @property
    def rates(self) -> np.ndarray:
        return self.parameters[: len(self.model.baseline.lengths)]

    @property
    def alpha(self) -> float:
        return float(self.parameters[-2]) if self.model.excited else 0.0

    @property
    def beta(self) -> float | None:
        return float(self.parameters[-1]) if self.model.excited else None


def fit(model: PointProcess, times: np.ndarray) -> Fit:
    """Maximum-likelihood fit to increasing event `times`."""
    times = np.asarray(times, dtype=float)
    if len(times) == 0 or np.any(np.diff(times) < 0):
        raise ValueError("times must be increasing, with at least one event")
    lengths = model.baseline.lengths
    counts = np.bincount(model.baseline.interval_of(times), minlength=len(lengths))
    poisson_rates = counts / lengths
    if not model.excited:  # the best rate is simply events per day
        occupied = counts > 0
        logs = counts[occupied] * np.log(poisson_rates[occupied])
        return Fit(model, poisson_rates, float(logs.sum() - counts.sum()))

    # Work with rates relative to the average, so all parameters have similar sizes.
    unit = np.append(np.full(len(lengths), len(times) / lengths.sum()), [1.0, 1.0])

    def loss(scaled: np.ndarray) -> tuple[float, np.ndarray]:
        value, gradient = model.log_likelihood(scaled * unit, times)
        return -value, -gradient * unit

    bounds = [(1e-6, None)] * len(lengths) + [ALPHA_BOUNDS, BETA_BOUNDS]
    attempts = []
    for alpha in ALPHA_STARTS:
        for beta in BETA_STARTS:
            rates = np.maximum(poisson_rates / unit[0] * (1 - alpha), 1e-3)
            start = np.append(rates, [alpha, beta])
            attempts.append(
                minimize(loss, start, jac=True, bounds=bounds, method="L-BFGS-B")
            )
    best = min(attempts, key=lambda attempt: attempt.fun)

    # Alpha = 0 is a Poisson process, so an excited model can never fit worse.
    without = fit(PointProcess(model.baseline, excited=False), times)
    if -best.fun < without.log_likelihood:
        parameters = np.append(without.rates, [0.0, BETA_BOUNDS[1]])
        return Fit(model, parameters, without.log_likelihood)
    return Fit(model, best.x * unit, float(-best.fun))
