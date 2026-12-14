import importlib.util
from pathlib import Path


def test_budget_floor_and_repetitions():
    spec = importlib.util.spec_from_file_location(
        "advanced_joint", Path(__file__).resolve().parents[1] / "scripts/advanced_joint.py"
    )
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    assert m.repeats(0.01, 0.01, 0.01) is None
    assert m.repeats(0.006, 0.04, 0.01) == 25
    assert m.repeats(0, 0.001, 0.01) == 8
