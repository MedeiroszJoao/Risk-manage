"""Numerical smoke checks; not a proof or a certified enclosure."""
import runpy
from pathlib import Path

mod = runpy.run_path(str(Path(__file__).parents[1] / "scripts/qem_fractional_constant.py"))
kernel_ratio, prediction = mod["kernel_ratio"], mod["prediction"]


def test_boundary_ratio_refinement():
    coarse, _, _ = kernel_ratio(6, 16)
    fine, g, d = kernel_ratio(10, 64)
    assert g > 0 and d > 0
    assert abs(fine - coarse) < 0.003
    assert 3.56 < fine < 3.58


def test_macro_prediction():
    ratio, _, _ = kernel_ratio(10, 64)
    assert 0.00669 < prediction(ratio) < 0.00671
    assert prediction(ratio, v0=0) > 0
