"""Check whether a fitted model is believable."""

import numpy as np
from scipy.stats import kstest

from grid_collapse.analysis.fit import Fit


def residual_distance(result: Fit, times: np.ndarray) -> float:
    """How far the fitted model is from explaining the timing (0 is perfect).

    If the model is right, the expected number of events between neighbours follows a
    standard exponential distribution. This is the Kolmogorov-Smirnov distance from it.
    Judge its size against data simulated from the same model.
    """
    expected = result.model.expected_by(result.parameters, times, times)
    return float(kstest(np.diff(expected, prepend=0), "expon").statistic)


def closeness(times: np.ndarray, memory_days: float) -> float:
    """High when many events closely follow others: sum of exp(-gap / memory)."""
    gaps = np.abs(np.subtract.outer(times, times))[np.triu_indices(len(times), 1)]
    return float(np.exp(-gaps / memory_days).sum())


def shuffle_test(
    times: np.ndarray,
    end: float,
    window_days: float,
    memory_days: float,
    n_shuffles: int = 5_000,
    n_offsets: int = 6,
    seed: int = 0,
) -> float:
    """Are events closer together than changes in risk over `window_days` can explain?

    Time is cut into windows, and each event is moved to a random moment in its own
    window. This keeps bad spells as long as a window but destroys any link between
    neighbouring events. The p-value is averaged over several window positions,
    because where the cuts fall is arbitrary.
    """
    times = np.asarray(times, dtype=float)
    rng = np.random.default_rng(seed)
    observed = closeness(times, memory_days)
    p_values = []
    for offset in np.arange(n_offsets) * window_days / n_offsets:
        window = np.floor((times + offset) / window_days)
        low = np.maximum(window * window_days - offset, 0)
        high = np.minimum((window + 1) * window_days - offset, end)
        moved = low + rng.random((n_shuffles, len(times))) * (high - low)
        scores = np.array([closeness(row, memory_days) for row in moved])
        p_values.append(((scores >= observed).sum() + 1) / (n_shuffles + 1))
    return float(np.mean(p_values))
