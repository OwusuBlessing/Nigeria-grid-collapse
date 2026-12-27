import numpy as np
import pytest
from scipy.integrate import quad

from grid_collapse.models.baseline import Baseline
from grid_collapse.models.point_process import PointProcess

TIMES = np.array([3.0, 10.0, 11.5, 40.0, 42.0, 90.0])
VARYING = Baseline((0.0, 30.0, 100.0))


def test_constant_poisson_matches_the_formula():
    model = PointProcess(Baseline((0.0, 100.0)), excited=False)
    value, _ = model.log_likelihood([0.05], TIMES)
    assert value == pytest.approx(6 * np.log(0.05) - 0.05 * 100)


def test_likelihood_matches_the_definition():
    """Rebuild the rate directly and integrate it numerically."""
    first, second, alpha, beta = 0.04, 0.02, 0.4, 0.3

    def rate(time):
        past = TIMES[TIMES < time]
        base = first if time < 30 else second
        return base + (alpha * beta * np.exp(-beta * (time - past))).sum()

    pieces = np.concatenate([[0], TIMES, [30, 100]])
    pieces.sort()
    expected = sum(
        quad(rate, a, b)[0] for a, b in zip(pieces[:-1], pieces[1:], strict=True)
    )
    by_hand = sum(np.log(rate(time)) for time in TIMES) - expected
    model = PointProcess(VARYING, excited=True)
    value, _ = model.log_likelihood([first, second, alpha, beta], TIMES)
    assert value == pytest.approx(by_hand)


@pytest.mark.parametrize("excited", [False, True])
def test_gradient_matches_small_changes(excited):
    model = PointProcess(VARYING, excited)
    parameters = np.array([0.04, 0.02, 0.4, 0.3])[: model.n_parameters]
    _, gradient = model.log_likelihood(parameters, TIMES)
    for i in range(len(parameters)):
        step = np.zeros(len(parameters))
        step[i] = 1e-6
        up, _ = model.log_likelihood(parameters + step, TIMES)
        down, _ = model.log_likelihood(parameters - step, TIMES)
        assert gradient[i] == pytest.approx((up - down) / 2e-6, rel=1e-4)


def test_events_outside_the_window_are_rejected():
    with pytest.raises(ValueError):
        VARYING.interval_of([101.0])


def test_edges_must_increase():
    with pytest.raises(ValueError):
        Baseline((0.0, 0.0))
