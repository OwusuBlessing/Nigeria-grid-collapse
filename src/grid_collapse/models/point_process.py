"""Combine a baseline and optional excitation into one model with one likelihood.

The four models are a constant or time-varying baseline, with or without excitation.
Parameters are ordered as: one rate per baseline interval, then alpha and beta.
"""

from dataclasses import dataclass

import numpy as np

from grid_collapse.models.baseline import Baseline
from grid_collapse.models.excitation import decay_sums


@dataclass(frozen=True)
class PointProcess:
    baseline: Baseline
    excited: bool

    @property
    def n_parameters(self) -> int:
        return len(self.baseline.lengths) + (2 if self.excited else 0)

    def log_likelihood(
        self, parameters: np.ndarray, times: np.ndarray
    ) -> tuple[float, np.ndarray]:
        """Return the log-likelihood of increasing event `times`, and its gradient.

        It is the sum of log(rate) at each event, minus the total expected events.
        """
        parameters = np.asarray(parameters, dtype=float)
        times = np.asarray(times, dtype=float)
        lengths = self.baseline.lengths
        rates = parameters[: len(lengths)]
        interval = self.baseline.interval_of(times)
        at_events = rates[interval]
        expected = rates @ lengths

        if self.excited:
            alpha, beta = parameters[-2:]
            decay, weighted_decay = decay_sums(times, beta)
            remaining = self.baseline.edges[-1] - times
            tail = np.exp(-beta * remaining)
            at_events = at_events + alpha * beta * decay
            expected += alpha * (1 - tail).sum()

        value = float(np.log(at_events).sum() - expected)
        gradient = (
            np.bincount(interval, weights=1 / at_events, minlength=len(lengths))
            - lengths
        )
        if self.excited:
            by_alpha = (beta * decay / at_events).sum() - (1 - tail).sum()
            by_beta = alpha * ((decay - beta * weighted_decay) / at_events).sum()
            by_beta -= alpha * (remaining * tail).sum()
            gradient = np.append(gradient, [by_alpha, by_beta])
        return value, gradient

    def rate_at(
        self, parameters: np.ndarray, times: np.ndarray, at: np.ndarray
    ) -> np.ndarray:
        """Collapse rate per day at each moment in `at`, given earlier events."""
        at = np.asarray(at, dtype=float)
        rate = np.asarray(parameters)[self.baseline.interval_of(at)]
        if self.excited:
            alpha, beta = parameters[-2:]
            since = np.subtract.outer(at, times)
            decay = np.where(since > 0, np.exp(-beta * np.maximum(since, 0)), 0)
            rate = rate + alpha * beta * decay.sum(axis=1)
        return rate

    def expected_by(
        self, parameters: np.ndarray, times: np.ndarray, at: np.ndarray
    ) -> np.ndarray:
        """Expected number of events from the start up to each moment in `at`."""
        at = np.asarray(at, dtype=float)
        starts = np.asarray(self.baseline.edges[:-1])
        lengths = self.baseline.lengths
        spent = np.clip(np.subtract.outer(at, starts), 0, lengths)
        expected = spent @ np.asarray(parameters)[: len(lengths)]
        if self.excited:
            alpha, beta = parameters[-2:]
            since = np.maximum(np.subtract.outer(at, times), 0)
            expected = expected + alpha * (1 - np.exp(-beta * since)).sum(axis=1)
        return expected
