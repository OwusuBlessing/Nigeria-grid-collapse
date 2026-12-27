"""Baseline risk (mu): the collapse rate that does not depend on past collapses."""

from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class Baseline:
    """A rate that is constant within each interval between consecutive `edges`.

    Two edges give one constant rate. More edges let the rate change over time.
    """

    edges: tuple[float, ...]

    def __post_init__(self) -> None:
        if len(self.edges) < 2 or np.any(np.diff(self.edges) <= 0):
            raise ValueError("edges must be at least two increasing times")

    @property
    def lengths(self) -> np.ndarray:
        return np.diff(self.edges)

    def interval_of(self, times: np.ndarray) -> np.ndarray:
        """Index of the interval holding each time."""
        times = np.asarray(times, dtype=float)
        if np.any((times < self.edges[0]) | (times > self.edges[-1])):
            raise ValueError("times must lie inside the observation window")
        index = np.searchsorted(self.edges, times, side="right") - 1
        return np.minimum(index, len(self.lengths) - 1)
