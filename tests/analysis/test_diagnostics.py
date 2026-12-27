import numpy as np
import pandas as pd
import pytest

from grid_collapse.analysis.clock import days_since, year_edges
from grid_collapse.analysis.diagnostics import residual_distance, shuffle_test
from grid_collapse.analysis.fit import fit
from grid_collapse.analysis.simulate import simulate
from grid_collapse.models.baseline import Baseline
from grid_collapse.models.point_process import PointProcess

CONSTANT = Baseline((0.0, 5000.0))


def test_expected_count_and_rate_agree_with_the_likelihood():
    model = PointProcess(Baseline((0.0, 30.0, 100.0)), excited=True)
    parameters, times = np.array([0.04, 0.02, 0.4, 0.3]), np.array([3.0, 10.0, 40.0])
    value, _ = model.log_likelihood(parameters, times)
    rates = model.rate_at(parameters, times, times)
    expected = model.expected_by(parameters, times, [100.0])[0]
    assert np.log(rates).sum() - expected == pytest.approx(value)


def test_wrong_model_has_larger_residual_distance():
    times = simulate(CONSTANT, [0.02], 0.7, 1.0, np.random.default_rng(7))
    poisson = fit(PointProcess(CONSTANT, excited=False), times)
    hawkes = fit(PointProcess(CONSTANT, excited=True), times)
    assert residual_distance(hawkes, times) < residual_distance(poisson, times) / 2


def test_shuffle_test_ignores_bad_spells_but_finds_quick_followers():
    rng = np.random.default_rng(8)
    spells = Baseline(tuple(np.arange(0.0, 5001.0, 100.0)))
    rates = np.where(np.arange(50) % 5 == 0, 0.05, 0.003)
    p_spells = [
        shuffle_test(simulate(spells, rates, 0, 1.0, rng), 5000, 30, 5, 100, 2, i)
        for i in range(60)
    ]
    assert np.mean(np.array(p_spells) < 0.05) < 0.15
    triggered = simulate(CONSTANT, [0.01], 0.5, 0.5, rng)
    assert shuffle_test(triggered, 5000, 30, 5, 500) < 0.05


def test_calendar_conversion():
    assert year_edges("2021-01-01", "2022-06-30") == (0.0, 365.0, 546.0)
    dates = pd.to_datetime(pd.Series(["2021-01-02", "2021-01-03"]))
    days = days_since("2021-01-01", dates, pd.Series(["06:00", ""]))
    assert days.tolist() == [1.25, 2.5]
