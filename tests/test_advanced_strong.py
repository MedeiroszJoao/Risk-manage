import runpy
from pathlib import Path
import numpy as np
from riskmanage.heston_study import contract


def test_common_driver():
    mod = runpy.run_path(str(Path(__file__).resolve().parents[1] / "scripts/advanced_strong.py"))
    z = np.random.default_rng(19).normal(size=(16, 2, 32))
    w = mod["block"](z, 4)
    np.testing.assert_allclose(w.sum(0) / 2, z.sum(0) / 4)
    p, _, T = contract("safe")
    for method in ["implicit", "fte", "qe"]:
        a = mod["path"](p, T, z, 4, method)
        assert np.isfinite(a).all() and np.min(a[:, :, 0]) >= 0
        np.testing.assert_allclose(a, mod["path"](p, T, w, 4, method))
    x = mod["path"](p, T, z, 16, "qe")
    q, _, _ = contract("safe")
    np.testing.assert_allclose(
        x[0, :, 0], mod["_qe_step"](np.full(32, q.variance0), z[0, 0], q, T / 16, 1.5)[0]
    )
