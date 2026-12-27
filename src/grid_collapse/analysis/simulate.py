"""Generate made-up collapses from known parameters, to test the method.

Simulated events are never evidence about the real grid.
"""

import numpy as np

from grid_collapse.models.baseline import Baseline


def simulate(
    baseline: Baseline,
    rates: np.ndarray,
    alpha: float,
    beta: float,
    rng: np.random.Generator,
) -> np.ndarray:
    """Draw baseline events, then the events each one triggers, and so on."""
    if not 0 <= alpha < 1:
        raise ValueError("alpha must be at least 0 and below 1")
    counts = rng.poisson(np.asarray(rates) * baseline.lengths)
    starts = np.repeat(baseline.edges[:-1], counts)
    generation = starts + rng.random(counts.sum()) * np.repeat(baseline.lengths, counts)
    events = [generation]
    while len(generation) and alpha > 0:
        parents = np.repeat(generation, rng.poisson(alpha, len(generation)))
        generation = parents + rng.exponential(1 / beta, len(parents))
        generation = generation[generation < baseline.edges[-1]]
        events.append(generation)
    return np.sort(np.concatenate(events))
