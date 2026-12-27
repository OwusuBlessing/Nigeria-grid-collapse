"""First look at the data: gaps between collapses and simple randomness tests."""

from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class DispersionResult:
    """How bunched counts are, compared with constant-rate random data.

    index: about 1 if random, above 1 if bunched, below 1 if evenly spread.
    random_low, random_high: range holding 95% of the simulated random indexes.
    p_value: share of random data sets at least as bunched as the real one.
    """

    index: float
    random_low: float
    random_high: float
    p_value: float


def dispersion_test(
    counts: np.ndarray,
    exposure: np.ndarray,
    groups: np.ndarray | None = None,
    n_simulations: int = 20_000,
    seed: int = 0,
) -> DispersionResult:
    """Test whether counts are more bunched than a constant-rate Poisson process.

    Under that process, once a group's total is known, its events fall in each period
    in proportion to the period's exposure (its number of days). We simulate that.

    With `groups` (such as the year of each month), the rate may differ between groups
    and is constant only within each one. The test then asks about bunching that
    remains after allowing for good and bad years.
    """
    counts = np.asarray(counts, dtype=int)
    exposure = np.asarray(exposure, dtype=float)
    groups = np.zeros(len(counts)) if groups is None else np.asarray(groups)
    rng = np.random.default_rng(seed)

    observed, degrees = 0.0, 0
    simulated = np.zeros(n_simulations)
    for group in np.unique(groups):
        inside = groups == group
        total = counts[inside].sum()
        if total == 0:
            continue  # no events, so nothing to say about bunching
        share = exposure[inside] / exposure[inside].sum()
        expected = total * share
        draws = rng.multinomial(total, share, size=n_simulations)
        observed += ((counts[inside] - expected) ** 2 / expected).sum()
        simulated += ((draws - expected) ** 2 / expected).sum(axis=1)
        degrees += inside.sum() - 1
    if degrees == 0:
        raise ValueError("need at least one event and two periods in a group")

    low, high = np.quantile(simulated / degrees, [0.025, 0.975])
    at_least = (simulated >= observed - 1e-9).sum()
    return DispersionResult(
        index=float(observed / degrees),
        random_low=float(low),
        random_high=float(high),
        p_value=float((at_least + 1) / (n_simulations + 1)),
    )


def detection_rate_after_thinning(
    counts: np.ndarray,
    exposure: np.ndarray,
    groups: np.ndarray,
    n_events: int,
    n_repeats: int = 500,
    seed: int = 0,
) -> float:
    """How often bunching would still be found with only `n_events` of the events.

    Keeps a random subset of the events each time. Shows whether a quieter period
    looks random only because it has fewer events. Thinning keeps changes in risk but
    breaks up most triggered pairs, so this speaks to changing risk, not triggering.
    """
    rng = np.random.default_rng(seed)
    counts = np.asarray(counts, dtype=int)
    found = 0
    for repeat in range(n_repeats):
        kept = rng.multivariate_hypergeometric(counts, n_events)
        result = dispersion_test(kept, exposure, groups, 1_000, seed=repeat)
        found += result.p_value <= 0.05
    return found / n_repeats


def gaps_in_days(dates: np.ndarray) -> np.ndarray:
    """Days between consecutive events."""
    days = np.sort(np.asarray(dates, dtype="datetime64[D]"))
    return np.diff(days).astype(int)
