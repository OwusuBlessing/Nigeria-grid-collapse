import numpy as np
import pytest

from grid_collapse.analysis.explore import (
    detection_rate_after_thinning,
    dispersion_test,
    gaps_in_days,
)

DAYS = np.full(120, 30)
YEARS = np.repeat(np.arange(10), 12)


def test_index_is_variance_over_mean_when_periods_are_equal():
    counts = np.array([0, 3, 1, 0, 2, 6])
    result = dispersion_test(counts, np.full(6, 30), n_simulations=100)
    assert result.index == pytest.approx(counts.var(ddof=1) / counts.mean())


def test_false_alarm_rate_is_about_five_percent():
    rng = np.random.default_rng(1)
    p_values = [
        dispersion_test(rng.poisson(1, 120), DAYS, n_simulations=500, seed=i).p_value
        for i in range(400)
    ]
    assert 0.02 < np.mean(np.array(p_values) <= 0.05) < 0.08


def test_bad_years_look_bunched_until_years_are_allowed_for():
    rates = np.where(YEARS < 5, 0.2, 2.5)
    counts = np.random.default_rng(2).poisson(rates)
    assert dispersion_test(counts, DAYS, n_simulations=2000).p_value < 0.01
    assert dispersion_test(counts, DAYS, YEARS, n_simulations=2000).p_value > 0.05


def test_bunching_within_years_is_detected():
    counts = np.where(np.arange(120) % 12 == 0, 8, 0)
    assert dispersion_test(counts, DAYS, YEARS, n_simulations=2000).p_value < 0.01


def test_no_events_is_an_error():
    with pytest.raises(ValueError):
        dispersion_test(np.zeros(12), np.full(12, 30))


def test_gaps_are_sorted_whole_days():
    dates = np.array(["2024-10-19", "2024-10-14", "2024-11-05"], dtype="datetime64")
    assert gaps_in_days(dates).tolist() == [5, 17]


def test_fewer_events_make_bunching_harder_to_find():
    counts = np.where(np.arange(120) % 12 < 2, 5, 0)
    many = detection_rate_after_thinning(counts, DAYS, YEARS, 90, n_repeats=40)
    few = detection_rate_after_thinning(counts, DAYS, YEARS, 8, n_repeats=40)
    assert many == 1
    assert few < 0.8
