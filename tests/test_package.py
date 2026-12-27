"""Check that the package and its subpackages are installed."""

import importlib

import pytest


@pytest.mark.parametrize("name", ["data", "models", "analysis"])
def test_subpackage_imports(name):
    assert importlib.import_module(f"grid_collapse.{name}").__doc__
