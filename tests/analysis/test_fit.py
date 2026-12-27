import numpy as np
import pytest

from grid_collapse.analysis.fit import fit
from grid_collapse.analysis.simulate import simulate
from grid_collapse.models.baseline import Baseline
from grid_collapse.models.point_process import PointProcess

CONSTANT = Baseline((0.0, 10_000.0))
VARYING = Baseline((0.0, 5_000.0, 10_000.0))


def test_poisson_fit_is_events_per_day():
    result = fit(PointProcess(VARYING, excited=False), np.array([10.0, 20.0, 6000.0]))
    assert result.rates == pytest.approx([2 / 5000, 1 / 5000])
    value, _ = result.model.log_likelihood(result.parameters, [10.0, 20.0, 6000.0])
    assert result.log_likelihood == pytest.approx(value)
    assert result.aic == pytest.approx(4 - 2 * value)


def test_known_parameters_are_recovered_from_a_large_sample():
    rng = np.random.default_rng(3)
    times = simulate(VARYING, [0.03, 0.09], alpha=0.4, beta=0.2, rng=rng)
    result = fit(PointProcess(VARYING, excited=True), times)
    assert result.rates == pytest.approx([0.03, 0.09], rel=0.2)
    assert result.alpha == pytest.approx(0.4, abs=0.08)
    assert result.beta == pytest.approx(0.2, rel=0.35)


def test_simulated_number_of_events_matches_theory():
    rng = np.random.default_rng(4)
    sizes = [len(simulate(CONSTANT, [0.01], 0.5, 0.2, rng)) for _ in range(400)]
    assert np.mean(sizes) == pytest.approx(0.01 * 10_000 / (1 - 0.5), rel=0.05)


def test_excited_model_never_fits_worse_than_poisson():
    rng = np.random.default_rng(5)
    for _ in range(20):
        times = simulate(CONSTANT, [0.003], 0.0, 1.0, rng)
        poisson = fit(PointProcess(CONSTANT, excited=False), times)
        excited = fit(PointProcess(CONSTANT, excited=True), times)
        assert excited.log_likelihood >= poisson.log_likelihood


def test_no_events_is_an_error():
    with pytest.raises(ValueError):
        fit(PointProcess(CONSTANT, excited=True), np.array([]))
