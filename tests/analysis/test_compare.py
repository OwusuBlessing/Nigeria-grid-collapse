import numpy as np

from grid_collapse.analysis import compare
from grid_collapse.analysis.simulate import simulate
from grid_collapse.models.baseline import Baseline

EDGES = (0.0, 2000.0, 4000.0)


def test_parameter_counts():
    models = compare.four_models(EDGES)
    assert [m.n_parameters for m in models.values()] == [1, 2, 3, 4]


def test_strong_triggering_is_chosen_and_gain_is_not_negative():
    rng = np.random.default_rng(6)
    times = simulate(Baseline((0.0, 4000.0)), [0.02], 0.6, 0.5, rng)
    fits = compare.fit_all(compare.four_models(EDGES), times)
    assert compare.best_by_aic(fits).endswith("hawkes")
    assert compare.excitation_gain(fits, "constant") > 10
    assert compare.excitation_gain(fits, "varying") >= 0
