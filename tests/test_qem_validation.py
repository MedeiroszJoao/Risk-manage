import math

import numpy as np
import pytest

from riskmanage.heston import (
    HestonParameters,
    _qe_variance_step,
    _qe_conditional_log_mgf,
    heston_characteristic_function,
    heston_monte_carlo_price,
    heston_simulate_paths,
)
from riskmanage.qmc import _brownian_bridge_increments, heston_randomized_qmc_price

P = HestonParameters(100.0, 0.04, 0.4, 0.04, 0.9, 0.8, 0.03, 0.01)


def test_removable_forward_singularity():
    np.testing.assert_allclose(
        heston_characteristic_function([0, -1j], 2.0, P), [1.0, 100 * math.exp(0.04)], rtol=1e-14
    )


@pytest.mark.parametrize("threshold", [0.9, 2.01])
@pytest.mark.parametrize("price", [heston_monte_carlo_price, heston_randomized_qmc_price])
def test_threshold(price, threshold):
    with pytest.raises(ValueError, match="psi_c"):
        price(100, 1.0, P, n_steps=1, psi_c=threshold)


def test_zero_initial_short_step_and_tail():
    v, m, psi = _qe_variance_step(np.zeros(2), np.array([9.0, 10.0]), P, 1e-17, 1.5)
    assert v[1] > v[0] > 0
    assert m[0] == pytest.approx(1.6e-19, rel=1e-14, abs=0)
    np.testing.assert_allclose(psi, 1 / P.feller_ratio)


def test_deterministic_mc_matches_constant_vol():
    p = HestonParameters(100.0, 0.04, 1.0, 0.04, 0.0, 0.5, 0.0)
    assert heston_monte_carlo_price(100.0, 1.0, p, n_steps=2)["price"] == pytest.approx(
        7.96557, abs=0.08
    )


def test_chronological_metadata():
    r = heston_randomized_qmc_price(100.0, 0.5, P, sobol_power=5, n_steps=3, brownian_bridge=False)
    assert "chronological" in r["scheme"]
    assert r["rng"]["n_streams"] == 9


@pytest.mark.parametrize("n", [1, 2, 3, 5, 8, 13, 32])
def test_exact_bridge_matrix(n):
    b = _brownian_bridge_increments(np.eye(n), 0.7)
    np.testing.assert_allclose(b.T @ b, np.eye(n), atol=2e-15)
    np.testing.assert_allclose(b.sum(1), np.eye(n)[0] * np.sqrt(n), atol=2e-15)


def test_mgf_poles_and_branch_moments():
    for psi in [1.499999, 1.5, 1.500001, 4.0]:
        m = np.array([0.08])

        def f(a):
            return _qe_conditional_log_mgf(a, m, np.array([psi]), 1.5)[0]

        h = 0.002
        assert (f(h) - f(-h)) / (2 * h) == pytest.approx(0.08, rel=1e-6)
        assert (f(h) + f(-h)) / h**2 == pytest.approx(0.08**2 * psi, rel=1e-6)
        with pytest.raises(ValueError, match="moment"):
            f(100.0)


def test_paths_near_deterministic():
    p = HestonParameters(100.0, 0.04, 1.0, 0.04, 1e-10, 0.5, 0.0)
    s = heston_simulate_paths(p, 1.0, 8, 30000)["spots"][:, -1]
    assert np.log(s).std() == pytest.approx(0.2, abs=0.005)


def test_conditioning_and_euler_limits():
    from riskmanage.heston_study import evaluate

    p = HestonParameters(100.0, 0.04, 1.0, 0.04, 0.0, 0.0, 0.0)
    z = np.zeros((3, 2))
    call, stock = evaluate(p, 100, 1, z)
    np.testing.assert_allclose(call, 7.9655674554)
    np.testing.assert_allclose(stock, 100.0)
    _, euler_stock = evaluate(p, 100, 1, z, z, euler=True)
    np.testing.assert_allclose(euler_stock, 100 * np.exp(-0.02))


def test_nested_design_and_replay():
    from riskmanage.heston_study import temporal

    rows = temporal(123, "safe", 0, 128, [2, 4])
    assert len(rows) == 2
    assert rows[0]["price"] == temporal(123, "safe", 0, 128, [2, 4])[0]["price"]
    assert rows[0]["price"] != temporal(123, "safe", 1, 128, [2, 4])[0]["price"]


def test_between_scramble_inference():
    from riskmanage.heston_study import interval

    mean, sd, se, half = interval([1.0, 2.0, 3.0], 2)
    assert mean == 2 and sd == 1
    assert se == pytest.approx(1 / np.sqrt(3))
    assert half > interval([1.0, 2.0, 3.0], 1)[3]


def test_near_deterministic_fourier_scalar_and_delta():
    from riskmanage.heston import heston_option_price_delta_fourier_batch, heston_price_fourier

    p = HestonParameters(100.0, 0.04, 1.0, 0.04, 1e-10, 0.5, 0.0)
    assert heston_price_fourier(100.0, 1.0, p)["price"] == pytest.approx(7.9655674554, abs=1e-8)
    batch = heston_option_price_delta_fourier_batch([100.0], [0.04], 100.0, 1.0, p)
    assert batch["prices"][0] == pytest.approx(7.9655674554, abs=1e-8)
    assert batch["deltas"][0] == pytest.approx(0.5398278373, abs=1e-8)
