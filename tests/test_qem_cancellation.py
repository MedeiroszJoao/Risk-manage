"""Regression for one special regime, independent of the proof of the rate."""

import runpy
from pathlib import Path


def test_delta_one_bias_and_occupation(monkeypatch):
    folder = Path(__file__).parents[1] / "scripts"
    monkeypatch.syspath_prepend(str(folder))
    cancellation = runpy.run_path(str(folder / "qem_cancellation.py"))["cancellation"]
    for n in (16, 64):
        low, high = (cancellation(n, degree) for degree in (12, 16))
        assert 0.0065 < high["scaled"] < 0.0068
        assert abs(high["scaled"] - low["scaled"]) < 1.0e-6
        assert 0 < high["visits"] < n
        assert abs(high["scaled_visits"] - low["scaled_visits"]) < 1.0e-8
        assert abs(high["mass_error"]) < 1.0e-12
