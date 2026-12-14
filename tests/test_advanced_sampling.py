import runpy
from pathlib import Path
import numpy as np

study = runpy.run_path(str(Path(__file__).parents[1] / "scripts" / "advanced_sampling.py"))


def test_sampling_controls():
    x = np.arange(12.0)
    assert study["slope"](x, 2 * x + 1) == 2
    assert study["slope"](x, 10 * x) == 4
    assert study["slope"](x * 0, x) == 0


def test_sampling_replay():
    for m in study["METHODS"]:
        a = study["draw"](m, 0, 8, 11, 1, 0)
        b = study["draw"](m, 0, 8, 11, 1, 0)
        assert a[:3] == b[:3]
        assert a[0] != study["draw"](m, 0, 8, 11, 1, 1)[0]
