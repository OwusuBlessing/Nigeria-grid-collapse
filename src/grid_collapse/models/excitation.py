"""Excitation (alpha, beta): the temporary extra risk after each collapse.

A collapse adds alpha * beta * exp(-beta * days_since) to the rate, so
    alpha is the average number of further collapses it directly triggers, and
    1 / beta is the average delay, in days, before a triggered collapse.
"""

import numpy as np


def decay_sums(times: np.ndarray, beta: float) -> tuple[np.ndarray, np.ndarray]:
    """For each event, sum exp(-beta * gap) and gap * exp(-beta * gap) over the past.

    `times` must be increasing.
    """
    gaps = np.subtract.outer(times, times)
    decay = np.tril(np.exp(-beta * np.maximum(gaps, 0)), k=-1)
    return decay.sum(axis=1), (np.maximum(gaps, 0) * decay).sum(axis=1)
