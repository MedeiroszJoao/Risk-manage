
import importlib.util
import json
import math
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest
from scipy.special import ndtr

from riskmanage.heston import (
    HestonParameters,
    heston_characteristic_function,
    heston_monte_carlo_price,
    heston_price_fourier,
    heston_prices_fourier_batch,
    heston_option_price_delta_fourier_batch,
    heston_simulate_paths,
)

def baseline(**overrides):
    values = dict(
        spot=100.0,
        variance0=0.04,
        mean_reversion=1.5,
        long_run_variance=0.04,
        vol_of_variance=0.5,
        correlation=-0.7,
        risk_free_rate=0.03,
        dividend_yield=0.01,
    )
    values.update(overrides)
    return HestonParameters(**values)


def test_qe_variance_transition_matches_cir_moments_with_sampling_error_budget():
    from riskmanage.heston import _qe_variance_step

    rng = np.random.default_rng(91)
    sample_size = 150_000
    cases = [
        (baseline(vol_of_variance=0.35), 0.04, 1.0 / 252.0, "low"),
        (
            baseline(
                variance0=0.005,
                mean_reversion=0.25,
                long_run_variance=0.16,
                vol_of_variance=1.25,
                correlation=-0.45,
            ),
            0.005,
            0.25,
            "high",
        ),
        (
            baseline(
                variance0=0.04,
                mean_reversion=1.0,
                long_run_variance=0.06,
                vol_of_variance=0.84,
            ),
            0.04,
            0.1,
            "near_threshold_low",
        ),
        (
            baseline(
                variance0=0.04,
                mean_reversion=1.0,
                long_run_variance=0.06,
                vol_of_variance=0.85,
            ),
            0.04,
            0.1,
            "near_threshold_high",
        ),
    ]

    for params, variance_now, dt, branch_case in cases:
        draws = np.full(sample_size, variance_now)
        shocks = rng.standard_normal(sample_size)
        simulated, conditional_mean, psi = _qe_variance_step(
            draws, shocks, params, dt, 1.5
        )
        decay = math.exp(-params.mean_reversion * dt)
        target_mean = params.long_run_variance + (
            variance_now - params.long_run_variance
        ) * decay
        target_variance = (
            variance_now
            * params.vol_of_variance**2
            * decay
            * (1.0 - decay)
            / params.mean_reversion
            + params.long_run_variance
            * params.vol_of_variance**2
            * (1.0 - decay) ** 2
            / (2.0 * params.mean_reversion)
        )

        # The exact CIR transition is a scaled non-central chi-square:
        # V(t+dt) = scale * chi2_nu(lambda). Its fourth central moment
        # supplies a sampling-error budget for the unbiased sample variance.
        xi = params.vol_of_variance
        scale = xi**2 * (1.0 - decay) / (4.0 * params.mean_reversion)
        degrees = 4.0 * params.mean_reversion * params.long_run_variance / xi**2
        noncentrality = (
            4.0
            * params.mean_reversion
            * decay
            * variance_now
            / (xi**2 * (1.0 - decay))
        )
        chi_square_variance = 2.0 * (degrees + 2.0 * noncentrality)
        chi_square_fourth_central = (
            48.0 * (degrees + 4.0 * noncentrality)
            + 3.0 * chi_square_variance**2
        )
        target_fourth_central = scale**4 * chi_square_fourth_central
        mean_standard_error = math.sqrt(target_variance / sample_size)
        sample_variance_standard_error = math.sqrt(
            (
                target_fourth_central
                - (sample_size - 3.0) / (sample_size - 1.0) * target_variance**2
            )
            / sample_size
        )

        observed_psi = float(np.mean(psi))
        if branch_case == "low":
            assert observed_psi < 0.1
        elif branch_case == "high":
            assert observed_psi > 10.0
        elif branch_case == "near_threshold_low":
            assert 1.4 < observed_psi < 1.5
        else:
            assert 1.5 < observed_psi < 1.6

        # Six standard errors provide a fixed, distribution-aware Monte Carlo
        # allowance; this replaces broad hand-selected relative tolerances.
        assert abs(float(np.mean(simulated)) - target_mean) <= 6.0 * mean_standard_error
        assert (
            abs(float(np.var(simulated, ddof=1)) - target_variance)
            <= 6.0 * sample_variance_standard_error
        )
        assert np.all(simulated >= 0.0)
        assert np.allclose(conditional_mean, target_mean)
        assert np.all(psi >= 0.0)


def test_characteristic_function_normalization_and_risk_neutral_forward():
    params = baseline()
    assert heston_characteristic_function(0.0, 1.0, params) == pytest.approx(1.0 + 0j, abs=1e-12)
    assert heston_characteristic_function(-1j, 1.0, params) == pytest.approx(
        params.spot * math.exp(params.risk_free_rate - params.dividend_yield),
        rel=1e-11,
    )


def test_characteristic_function_conjugate_symmetry():
    params = baseline()
    frequencies = np.array([0.2, 0.8, 1.7, 4.0])
    positive = heston_characteristic_function(frequencies, 1.3, params)
    negative = heston_characteristic_function(-frequencies, 1.3, params)
    assert negative == pytest.approx(np.conjugate(positive), rel=1e-11, abs=1e-11)


def test_deterministic_variance_limit_matches_black_scholes():
    params = baseline(
        variance0=0.04,
        long_run_variance=0.09,
        vol_of_variance=0.0,
    )
    maturity = 1.7
    strike = 103.0
    integrated_variance = (
        params.long_run_variance * maturity
        + (params.variance0 - params.long_run_variance)
        * (1.0 - math.exp(-params.mean_reversion * maturity))
        / params.mean_reversion
    )
    d1 = (
        math.log(params.spot / strike)
        + (params.risk_free_rate - params.dividend_yield) * maturity
        + 0.5 * integrated_variance
    ) / math.sqrt(integrated_variance)
    d2 = d1 - math.sqrt(integrated_variance)
    expected = (
        params.spot * math.exp(-params.dividend_yield * maturity) * ndtr(d1)
        - strike * math.exp(-params.risk_free_rate * maturity) * ndtr(d2)
    )
    actual = heston_price_fourier(strike, maturity, params)
    assert actual["price"] == pytest.approx(expected, rel=2e-9, abs=2e-9)
    assert actual["quadrature_error_estimate"] < 1e-7


def test_call_put_parity_and_no_arbitrage_bounds():
    params = baseline()
    call = heston_price_fourier(95.0, 0.8, params, "call")["price"]
    put = heston_price_fourier(95.0, 0.8, params, "put")["price"]
    parity = (
        params.spot * math.exp(-params.dividend_yield * 0.8)
        - 95.0 * math.exp(-params.risk_free_rate * 0.8)
    )
    assert call - put == pytest.approx(parity, abs=1e-8)
    assert max(parity, 0.0) <= call <= params.spot * math.exp(-params.dividend_yield * 0.8)
    assert max(-parity, 0.0) <= put <= 95.0 * math.exp(-params.risk_free_rate * 0.8)


def test_qe_m_monte_carlo_agrees_with_fourier_within_sampling_interval():
    params = baseline()
    fourier_price = heston_price_fourier(100.0, 1.0, params)["price"]
    mc = heston_monte_carlo_price(
        100.0,
        1.0,
        params,
        n_paths=40_000,
        n_steps=128,
        seed=17,
        pilot_paths=2_048,
    )
    lower, upper = mc["confidence_interval"]
    # A small additional allowance is explicit for QE time-discretization bias.
    assert lower - 0.08 <= fourier_price <= upper + 0.08
    assert mc["standard_error"] < mc["unadjusted_standard_error"]
    assert mc["variance_reduction_factor"] > 1.0
    assert not mc["discretization_bias_included_in_interval"]


def test_qe_m_preserves_discounted_stock_martingale_in_mc_tolerance():
    params = baseline()
    mc = heston_monte_carlo_price(
        100.0,
        1.0,
        params,
        n_paths=60_000,
        n_steps=96,
        seed=2026,
        control_variate=False,
    )
    target = params.spot * math.exp(-params.dividend_yield)
    assert abs(mc["discounted_terminal_stock_mean"] - target) < 0.015 * target


def test_qe_high_psi_branch_produces_nonnegative_variance_and_preserves_martingale():
    params = baseline(
        variance0=0.005,
        mean_reversion=0.25,
        long_run_variance=0.16,
        vol_of_variance=1.25,
        correlation=-0.45,
    )
    mc = heston_monte_carlo_price(
        100.0,
        1.0,
        params,
        n_paths=30_000,
        n_steps=4,
        seed=27,
        control_variate=False,
    )
    target = params.spot * math.exp(-params.dividend_yield)
    assert abs(mc["discounted_terminal_stock_mean"] - target) < 0.035 * target


def test_feller_violation_is_reported_not_silently_rejected():
    params = baseline(vol_of_variance=0.8)
    assert not params.feller_condition_satisfied
    mc = heston_monte_carlo_price(
        100.0,
        0.5,
        params,
        n_paths=2_000,
        n_steps=32,
        seed=11,
        control_variate=False,
    )
    assert mc["feller_condition_satisfied"] is False
    assert mc["feller_ratio"] == pytest.approx(params.feller_ratio)


def test_validation_rejects_odd_antithetic_path_count_and_invalid_strike():
    params = baseline()
    with pytest.raises(ValueError, match="even"):
        heston_monte_carlo_price(100, 1, params, n_paths=101)
    with pytest.raises(ValueError, match="strike"):
        heston_price_fourier(0, 1, params)



def test_vector_fourier_prices_match_scalar_calls_and_puts():
    params = baseline()
    strikes = np.array([85.0, 95.0, 100.0, 105.0, 115.0])
    option_types = ["put", "put", "call", "call", "call"]
    batch = heston_prices_fourier_batch(
        strikes, 0.75, params, option_types
    )
    scalar = np.array(
        [
            heston_price_fourier(strike, 0.75, params, option_type)["price"]
            for strike, option_type in zip(strikes, option_types, strict=True)
        ]
    )
    assert batch["prices"] == pytest.approx(scalar, rel=1e-8, abs=1e-8)
    assert batch["quadrature_error_norm_units"] == "vector_integrand_l2"


def test_vector_fourier_validation_rejects_mismatched_option_types():
    params = baseline()
    with pytest.raises(ValueError, match="one 'call' or 'put'"):
        heston_prices_fourier_batch([90.0, 100.0], 1.0, params, ["call"])



def test_state_vector_fourier_prices_and_deltas_match_scalar_reference():
    params = baseline()
    spots = np.array([90.0, 100.0, 110.0])
    variances = np.array([0.025, 0.04, 0.075])
    batch = heston_option_price_delta_fourier_batch(
        spots, variances, 100.0, 0.8, params, "call"
    )
    for index, (spot, variance) in enumerate(zip(spots, variances, strict=True)):
        state = baseline(spot=float(spot), variance0=float(variance))
        scalar = heston_price_fourier(100.0, 0.8, state, "call")["price"]
        bump = 0.02
        up = heston_price_fourier(
            100.0, 0.8, baseline(spot=float(spot + bump), variance0=float(variance))
        )["price"]
        down = heston_price_fourier(
            100.0, 0.8, baseline(spot=float(spot - bump), variance0=float(variance))
        )["price"]
        delta_reference = (up - down) / (2.0 * bump)
        assert batch["prices"][index] == pytest.approx(scalar, rel=2e-7, abs=2e-7)
        assert batch["deltas"][index] == pytest.approx(delta_reference, rel=2e-5, abs=2e-5)


def test_state_vector_fourier_put_call_parity():
    params = baseline()
    spots = np.array([90.0, 100.0, 110.0])
    variances = np.array([0.025, 0.04, 0.075])
    call = heston_option_price_delta_fourier_batch(
        spots, variances, 100.0, 0.8, params, "call"
    )
    put = heston_option_price_delta_fourier_batch(
        spots, variances, 100.0, 0.8, params, "put"
    )
    assert call["prices"] - put["prices"] == pytest.approx(
        spots * math.exp(-params.dividend_yield * 0.8)
        - 100.0 * math.exp(-params.risk_free_rate * 0.8),
        abs=2e-7,
    )
    assert call["deltas"] - put["deltas"] == pytest.approx(
        math.exp(-params.dividend_yield * 0.8), abs=2e-7
    )


def test_full_path_simulation_risk_neutral_stock_martingale():
    params = baseline()
    paths = heston_simulate_paths(
        params, 1.0, n_steps=32, n_paths=30_000, seed=717
    )
    discounted = math.exp(-params.risk_free_rate) * paths["spots"][:, -1]
    target = params.spot * math.exp(-params.dividend_yield)
    assert np.mean(discounted) == pytest.approx(target, rel=0.008)


def test_full_path_simulation_supports_deterministic_variance_limit():
    params = baseline(
        variance0=0.04,
        long_run_variance=0.09,
        vol_of_variance=0.0,
    )
    paths = heston_simulate_paths(
        params, 1.0, n_steps=24, n_paths=3_000, seed=81
    )
    expected_variance = params.long_run_variance + (
        params.variance0 - params.long_run_variance
    ) * math.exp(-params.mean_reversion)
    assert paths["variances"][:, -1] == pytest.approx(
        expected_variance, abs=1e-12
    )


@pytest.mark.parametrize("value", [True, False, "100.0"])
def test_heston_parameters_reject_boolean_and_string_scalars(value):
    with pytest.raises(ValueError, match="numeric scalars"):
        baseline(spot=value)


@pytest.mark.parametrize("value", [True, False, "0.5"])
def test_heston_fourier_rejects_boolean_and_string_scalars(value):
    with pytest.raises(ValueError, match="numeric scalar"):
        heston_price_fourier(value, 1.0, baseline())


def test_heston_batch_rejects_mixed_boolean_and_numeric_strikes():
    with pytest.raises(ValueError, match="boolean"):
        heston_prices_fourier_batch([True, 100.0], 1.0, baseline())


def test_heston_characteristic_function_rejects_mixed_boolean_frequency():
    with pytest.raises(ValueError, match="boolean"):
        heston_characteristic_function([True, 0.5, 1.0], 1.0, baseline())

def _load_heston_high_precision_reference():
    reference_path = (
        Path(__file__).parent / "fixtures" / "heston_fourier_reference.json"
    )
    return json.loads(reference_path.read_text(encoding="utf-8"))


def test_characteristic_function_matches_independent_riccati_ode_reference():
    reference = _load_heston_high_precision_reference()
    for parameter_name, parameter_values in reference["parameter_sets"].items():
        params = HestonParameters(**parameter_values)
        for observation in reference["characteristic_function_references"][parameter_name]:
            frequency = complex(
                float(observation["frequency_real"]),
                float(observation["frequency_imag"]),
            )
            expected = complex(
                float(observation["expected_real"]),
                float(observation["expected_imag"]),
            )
            actual = heston_characteristic_function(
                frequency,
                reference["characteristic_function_maturity_years"],
                params,
            )
            assert actual == pytest.approx(expected, rel=2e-10, abs=2e-12), (
                parameter_name, frequency
            )


def test_characteristic_function_is_continuous_on_real_and_lewis_contours():
    reference = _load_heston_high_precision_reference()
    frequencies = np.linspace(0.0, 30.0, 3_001)
    for parameter_name, parameter_values in reference["parameter_sets"].items():
        params = HestonParameters(**parameter_values)
        for imaginary_shift in (0.0, -0.5):
            values = heston_characteristic_function(
                frequencies + 1j * imaginary_shift,
                reference["characteristic_function_maturity_years"],
                params,
            )
            assert np.isfinite(values.real).all()
            assert np.isfinite(values.imag).all()
            normalized_adjacent_changes = (
                np.abs(np.diff(values)) / (1.0 + np.abs(values[:-1]))
            )
            assert float(np.max(normalized_adjacent_changes)) < 0.05, (
                parameter_name, imaginary_shift,
                float(np.max(normalized_adjacent_changes)),
            )


def test_fourier_price_matches_high_precision_reference_cases():
    reference = _load_heston_high_precision_reference()
    for case in reference["fourier_price_references"]:
        params = HestonParameters(
            **reference["parameter_sets"][case["parameter_set"]]
        )
        result = heston_price_fourier(
            float(case["strike"]),
            float(case["maturity_years"]),
            params,
            "call",
            epsabs=1e-10,
            epsrel=1e-10,
            limit=500,
        )
        expected = float(case["expected_call_price"])
        assert result["price"] == pytest.approx(
            expected, rel=1e-9, abs=1e-8
        ), case["case_id"]
        assert np.isfinite(result["quadrature_error_estimate"])
        assert result["quadrature_error_estimate"] >= 0.0


def test_fourier_tolerance_refinement_reduces_reference_error():
    reference = _load_heston_high_precision_reference()
    case = next(
        row for row in reference["fourier_price_references"]
        if row["case_id"] == "baseline_atm_short"
    )
    params = HestonParameters(**reference["parameter_sets"][case["parameter_set"]])
    expected = float(case["expected_call_price"])
    outcomes = []
    for tolerance in (1e-6, 1e-8, 1e-10):
        result = heston_price_fourier(
            float(case["strike"]),
            float(case["maturity_years"]),
            params,
            "call",
            epsabs=tolerance,
            epsrel=tolerance,
            limit=500,
        )
        outcomes.append(
            (
                abs(result["price"] - expected),
                result["quadrature_error_estimate"],
            )
        )

    assert outcomes[-1][0] < outcomes[0][0]
    assert outcomes[-1][0] < 1e-8
    assert outcomes[-1][1] < outcomes[0][1]



def test_replicated_qe_m_convergence_runner_reports_separate_error_sources(tmp_path):
    output = tmp_path / "qem_convergence.json"
    repository_root = Path(__file__).resolve().parents[1]
    subprocess.run(
        [
            sys.executable,
            "scripts/run_heston_qem_replicated_convergence.py",
            "--paths", "256",
            "--pilot-paths", "128",
            "--replicates", "3",
            "--steps", "4", "8",
            "--seed", "12345",
            "--output", str(output),
        ],
        cwd=repository_root,
        check=True,
        capture_output=True,
        text=True,
    )
    report = json.loads(output.read_text(encoding="utf-8"))
    assert len(report["results"]) == 4
    for row in report["results"]:
        assert row["replicates"] == 3
        assert np.isfinite(row["mean_bias_vs_reference"])
        assert row["empirical_standard_error_of_mean_across_replications"] >= 0.0
        assert row["within_run_standard_error_rms"] > 0.0
        assert row["rmse_of_replication_estimates_vs_reference"] >= 0.0
        assert abs(row["rmse_decomposition"]["identity_residual"]) < 1e-10
        assert row["run_interval_reference_coverage_successes"] in range(4)
        coverage_interval = row["run_interval_reference_coverage_wilson_95_interval"]
        assert 0.0 <= coverage_interval[0] <= coverage_interval[1] <= 1.0
        assert len(row["replications"]) == 3
        assert len({rep["seed"] for rep in row["replications"]}) == 3



def _run_heston_reference_generator(*args):
    repository_root = Path(__file__).resolve().parents[1]
    return subprocess.run(
        [
            sys.executable,
            "scripts/generate_heston_fourier_reference.py",
            *map(str, args),
        ],
        cwd=repository_root,
        capture_output=True,
        text=True,
        check=False,
    )


@pytest.mark.skipif(
    importlib.util.find_spec("mpmath") is None,
    reason="install the optional reference extra to run high-precision reference tests",
)
def test_heston_high_precision_reference_generator_check_mode():
    result = _run_heston_reference_generator("--check")
    assert result.returncode == 0, result.stdout + result.stderr
    assert "reference fixture is reproducible" in result.stdout.lower()


@pytest.mark.skipif(
    importlib.util.find_spec("mpmath") is None,
    reason="install the optional reference extra to run high-precision reference tests",
)
def test_heston_high_precision_reference_generator_writes_valid_fixture(tmp_path):
    output = tmp_path / "regenerated_reference.json"
    result = _run_heston_reference_generator("--output", output)
    assert result.returncode == 0, result.stdout + result.stderr

    import mpmath

    generated = json.loads(output.read_text(encoding="utf-8"))
    committed = _load_heston_high_precision_reference()

    reference_keys = {
        "characteristic_function_references",
        "fourier_price_references",
    }
    assert generated.keys() == committed.keys()
    for key in committed.keys() - reference_keys:
        assert generated[key] == committed[key]

    with mpmath.workdps(50):
        for parameter_set, expected_rows in committed[
            "characteristic_function_references"
        ].items():
            actual_rows = generated["characteristic_function_references"][
                parameter_set
            ]
            assert len(actual_rows) == len(expected_rows)
            for index, (actual, expected) in enumerate(
                zip(actual_rows, expected_rows, strict=True)
            ):
                for field in ("frequency_real", "frequency_imag"):
                    assert actual[field] == expected[field]
                for field in ("expected_real", "expected_imag"):
                    expected_value = mpmath.mpf(expected[field])
                    actual_value = mpmath.mpf(actual[field])
                    tolerance = max(
                        mpmath.mpf("1e-46"),
                        mpmath.mpf("1e-43") * abs(expected_value),
                    )
                    assert abs(actual_value - expected_value) <= tolerance, (
                        parameter_set,
                        index,
                        field,
                    )

        actual_prices = generated["fourier_price_references"]
        expected_prices = committed["fourier_price_references"]
        assert len(actual_prices) == len(expected_prices)
        for actual, expected in zip(actual_prices, expected_prices, strict=True):
            for field in (
                "case_id",
                "parameter_set",
                "strike",
                "maturity_years",
                "integration_cutoff",
            ):
                assert actual[field] == expected[field]
            expected_price = mpmath.mpf(expected["expected_call_price"])
            actual_price = mpmath.mpf(actual["expected_call_price"])
            price_tolerance = max(
                mpmath.mpf("1e-46"),
                mpmath.mpf("1e-43") * abs(expected_price),
            )
            assert abs(actual_price - expected_price) <= price_tolerance, (
                expected["case_id"],
                "expected_call_price",
            )

            expected_cutoff = mpmath.mpf(expected["cutoff_160_abs_difference"])
            actual_cutoff = mpmath.mpf(actual["cutoff_160_abs_difference"])
            cutoff_tolerance = max(
                mpmath.mpf("1e-48"),
                mpmath.mpf("1e-10") * abs(expected_cutoff),
            )
            assert abs(actual_cutoff - expected_cutoff) <= cutoff_tolerance, (
                expected["case_id"],
                "cutoff_160_abs_difference",
            )


@pytest.mark.skipif(
    importlib.util.find_spec("mpmath") is None,
    reason="install the optional reference extra to run high-precision reference tests",
)
def test_heston_high_precision_reference_generator_detects_fixture_drift(tmp_path):
    fixture_path = tmp_path / "tampered_reference.json"
    fixture = _load_heston_high_precision_reference()
    fixture["fourier_price_references"][0]["expected_call_price"] = "999.0"
    fixture_path.write_text(json.dumps(fixture), encoding="utf-8")

    result = _run_heston_reference_generator("--check", "--fixture", fixture_path)
    assert result.returncode != 0
    assert "mismatch" in (result.stdout + result.stderr).lower()

@pytest.mark.skipif(
    importlib.util.find_spec("mpmath") is None,
    reason="install the optional reference extra to run high-precision reference tests",
)
def test_heston_high_precision_reference_generator_detects_characteristic_function_drift(
    tmp_path,
):
    fixture_path = tmp_path / "tampered_characteristic_function.json"
    fixture = _load_heston_high_precision_reference()
    fixture["characteristic_function_references"]["feller_satisfied"][0][
        "expected_real"
    ] = "999.0"
    fixture_path.write_text(json.dumps(fixture), encoding="utf-8")

    result = _run_heston_reference_generator("--check", "--fixture", fixture_path)

    assert result.returncode != 0
    assert "characteristic-function" in (result.stdout + result.stderr).lower()
    assert "mismatch" in (result.stdout + result.stderr).lower()


@pytest.mark.skipif(
    importlib.util.find_spec("mpmath") is None,
    reason="install the optional reference extra to run high-precision reference tests",
)
def test_heston_reference_fixture_rejects_mislabeled_feller_regime():
    import runpy

    generator = Path(__file__).resolve().parents[1] / "scripts" / "generate_heston_fourier_reference.py"
    namespace = runpy.run_path(str(generator))
    fixture_path = Path(__file__).resolve().parent / "fixtures" / "heston_fourier_reference.json"
    fixture = json.loads(fixture_path.read_text(encoding="utf-8"), parse_float=str)
    fixture["parameter_sets"]["feller_satisfied"]["vol_of_variance"] = "0.75"

    with pytest.raises(ValueError, match="mislabeled.*Feller"):
        namespace["_validate_fixture"](fixture)


@pytest.mark.skipif(
    importlib.util.find_spec("mpmath") is None,
    reason="install the optional reference extra to run high-precision reference tests",
)
def test_heston_reference_feller_boundary_is_classified_as_satisfied():
    import runpy

    generator = Path(__file__).resolve().parents[1] / "scripts" / "generate_heston_fourier_reference.py"
    namespace = runpy.run_path(str(generator))
    boundary_parameters = {
        "mean_reversion": "2",
        "long_run_variance": "0.0625",
        "vol_of_variance": "0.5",
    }

    assert namespace["_feller_condition_satisfied"](boundary_parameters) is True


@pytest.mark.skipif(
    importlib.util.find_spec("mpmath") is None,
    reason="install the optional reference extra to run high-precision reference tests",
)
def test_heston_reference_generator_rejects_non_finite_reference_values():
    import runpy

    import mpmath

    generator = Path(__file__).resolve().parents[1] / "scripts" / "generate_heston_fourier_reference.py"
    namespace = runpy.run_path(str(generator))

    with pytest.raises(ArithmeticError, match="non-finite"):
        namespace["_format"](mpmath.mpf("nan"))

