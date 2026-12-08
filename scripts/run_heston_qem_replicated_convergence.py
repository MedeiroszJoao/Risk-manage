from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

import numpy as np
from scipy.stats import t as student_t

from riskmanage.heston import (
    HestonParameters,
    heston_monte_carlo_price,
    heston_price_fourier,
)


DEFAULT_FIXTURE = Path("tests/fixtures/heston_fourier_reference.json")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=(
            "Replicated QE-M time-step study separating within-run Monte Carlo "
            "error from between-replication uncertainty and reference bias."
        )
    )
    parser.add_argument("--paths", type=int, default=20_000)
    parser.add_argument("--pilot-paths", type=int, default=2_048)
    parser.add_argument("--replicates", type=int, default=20)
    parser.add_argument("--steps", type=int, nargs="+", default=[8, 16, 32, 64, 128, 256])
    parser.add_argument(
        "--parameter-sets",
        nargs="+",
        choices=["feller_satisfied", "feller_violating"],
        default=["feller_satisfied", "feller_violating"],
    )
    parser.add_argument("--seed", type=int, default=20261208)
    parser.add_argument("--fixture", type=Path, default=DEFAULT_FIXTURE)
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("reports/generated/heston_qem_replicated_convergence.json"),
    )
    return parser


def _load_reference(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def _reference_case(reference: dict, parameter_set: str) -> dict:
    for case in reference["fourier_price_references"]:
        if (
            case["parameter_set"] == parameter_set
            and case["case_id"].endswith("_atm_short")
        ):
            return case
    raise ValueError(f"no ATM short-maturity reference for {parameter_set}")


def _summarize_replicates(
    observations: list[dict], reference_price: float, confidence_level: float
) -> dict:
    prices = np.asarray([row["price"] for row in observations], dtype=float)
    run_errors = np.asarray([row["standard_error"] for row in observations], dtype=float)
    run_intervals = np.asarray(
        [row["confidence_interval"] for row in observations], dtype=float
    )
    stock_errors = np.asarray(
        [row["stock_martingale_relative_error"] for row in observations], dtype=float
    )
    count = prices.size
    if count < 2:
        raise ValueError("at least two independent replications are required")

    bias = float(np.mean(prices) - reference_price)
    empirical_se_of_mean = float(np.std(prices, ddof=1) / math.sqrt(count))
    predicted_se_of_mean = float(
        math.sqrt(float(np.mean(run_errors**2)) / count)
    )
    critical = float(student_t.ppf(0.5 + confidence_level / 2.0, count - 1))
    bias_interval = (
        bias - critical * empirical_se_of_mean,
        bias + critical * empirical_se_of_mean,
    )
    centered_variance = float(np.mean((prices - np.mean(prices)) ** 2))
    rmse = float(math.sqrt(np.mean((prices - reference_price) ** 2)))
    coverage_mask = (
        (run_intervals[:, 0] <= reference_price)
        & (reference_price <= run_intervals[:, 1])
    )
    coverage_successes = int(np.count_nonzero(coverage_mask))
    coverage_rate = coverage_successes / count
    wilson_z = 1.959963984540054
    wilson_denominator = 1.0 + wilson_z**2 / count
    wilson_center = (
        coverage_rate + wilson_z**2 / (2.0 * count)
    ) / wilson_denominator
    wilson_half_width = (
        wilson_z
        * math.sqrt(
            coverage_rate * (1.0 - coverage_rate) / count
            + wilson_z**2 / (4.0 * count**2)
        )
        / wilson_denominator
    )

    return {
        "replicates": count,
        "reference_price": float(reference_price),
        "mean_price": float(np.mean(prices)),
        "mean_bias_vs_reference": bias,
        "bias_confidence_interval_across_replications": [
            float(bias_interval[0]),
            float(bias_interval[1]),
        ],
        "empirical_standard_error_of_mean_across_replications": empirical_se_of_mean,
        "predicted_standard_error_of_mean_from_run_intervals": predicted_se_of_mean,
        "replicate_dispersion_standard_deviation": float(np.std(prices, ddof=1)),
        "within_run_standard_error_mean": float(np.mean(run_errors)),
        "within_run_standard_error_rms": float(math.sqrt(np.mean(run_errors**2))),
        "rmse_of_replication_estimates_vs_reference": rmse,
        "rmse_decomposition": {
            "squared_bias": float(bias**2),
            "within_replication_price_dispersion": centered_variance,
            "identity_residual": float(rmse**2 - bias**2 - centered_variance),
        },
        "run_interval_reference_coverage": float(coverage_rate),
        "run_interval_reference_coverage_successes": coverage_successes,
        "run_interval_reference_coverage_wilson_95_interval": [
            float(max(0.0, wilson_center - wilson_half_width)),
            float(min(1.0, wilson_center + wilson_half_width)),
        ],
        "run_interval_reference_coverage_confidence_level": 0.95,
        "nominal_run_interval_confidence_level": float(confidence_level),
        "mean_stock_martingale_relative_error": float(np.mean(stock_errors)),
        "replications": observations,
    }


def run_study(args: argparse.Namespace) -> dict:
    if args.paths < 4 or args.pilot_paths < 4 or args.replicates < 2:
        raise ValueError("paths and pilot-paths must be >= 4; replicates must be >= 2")
    if args.paths % 2 or args.pilot_paths % 2:
        raise ValueError("paths and pilot-paths must be even for antithetic sampling")
    if not args.steps or any(step < 1 for step in args.steps):
        raise ValueError("all time-step counts must be positive integers")
    if len(set(args.steps)) != len(args.steps):
        raise ValueError("time-step counts must be unique")
    if len(set(args.parameter_sets)) != len(args.parameter_sets):
        raise ValueError("parameter sets must be unique")

    reference = _load_reference(args.fixture)
    confidence_level = 0.95
    results = []
    seed_sequence = np.random.SeedSequence(args.seed)
    child_sequences = iter(seed_sequence.spawn(
        len(args.parameter_sets) * len(args.steps) * args.replicates
    ))

    for parameter_set in args.parameter_sets:
        params = HestonParameters(**reference["parameter_sets"][parameter_set])
        reference_case = _reference_case(reference, parameter_set)
        strike = float(reference_case["strike"])
        maturity = float(reference_case["maturity_years"])
        fourier = heston_price_fourier(
            strike, maturity, params, "call", epsabs=1e-11, epsrel=1e-11, limit=500
        )
        reference_price = float(reference_case["expected_call_price"])
        fourier_reference_difference = float(fourier["price"] - reference_price)

        for n_steps in args.steps:
            observations = []
            for replicate in range(args.replicates):
                child = next(child_sequences)
                replicate_seed = int(child.generate_state(1, dtype=np.uint64)[0])
                result = heston_monte_carlo_price(
                    strike,
                    maturity,
                    params,
                    n_paths=args.paths,
                    n_steps=n_steps,
                    seed=replicate_seed,
                    antithetic=True,
                    control_variate=True,
                    pilot_paths=args.pilot_paths,
                    confidence_level=confidence_level,
                )
                observations.append(
                    {
                        "replicate": replicate,
                        "seed": replicate_seed,
                        "price": result["price"],
                        "standard_error": result["standard_error"],
                        "confidence_interval": [
                            float(result["confidence_interval"][0]),
                            float(result["confidence_interval"][1]),
                        ],
                        "unadjusted_price": result["unadjusted_price"],
                        "unadjusted_standard_error": result[
                            "unadjusted_standard_error"
                        ],
                        "control_beta_from_independent_pilot": result[
                            "control_beta_from_independent_pilot"
                        ],
                        "variance_reduction_factor": result[
                            "variance_reduction_factor"
                        ],
                        "stock_martingale_relative_error": result[
                            "stock_martingale_relative_error"
                        ],
                        "effective_samples": result["effective_samples"],
                    }
                )

            summary = _summarize_replicates(
                observations, reference_price, confidence_level
            )
            results.append(
                {
                    "parameter_set": parameter_set,
                    "feller_ratio": params.feller_ratio,
                    "feller_condition_satisfied": params.feller_condition_satisfied,
                    "strike": strike,
                    "maturity_years": maturity,
                    "n_steps": int(n_steps),
                    "dt_years": maturity / n_steps,
                    "paths_per_replication": args.paths,
                    "pilot_paths_per_replication": args.pilot_paths,
                    "fourier_price": fourier["price"],
                    "fourier_quadrature_error_estimate": fourier[
                        "quadrature_error_estimate"
                    ],
                    "high_precision_reference_price": reference_price,
                    "fourier_minus_high_precision_reference": fourier_reference_difference,
                    **summary,
                }
            )

    return {
        "title": "Replicated Heston QE-M time-discretization study",
        "classification": "synthetic_parameters_numerical_method_validation",
        "seed": args.seed,
        "randomization": (
            "Independent SeedSequence child streams for every replication; "
            "antithetic pairs within each replication; independent pilot for "
            "control-variate beta estimation."
        ),
        "reference": {
            "fixture": str(args.fixture),
            "precision_decimal_digits": reference["precision_decimal_digits"],
            "method": reference["reference_method"],
            "cases": [
                {
                    "parameter_set": name,
                    "case_id": _reference_case(reference, name)["case_id"],
                    "expected_call_price": _reference_case(
                        reference, name
                    )["expected_call_price"],
                }
                for name in args.parameter_sets
            ],
        },
        "uncertainty_accounting": {
            "within_replication": (
                "Each QE-M run reports a Student-t interval conditional on its "
                "time discretization and independently estimated control beta."
            ),
            "between_replications": (
                "The standard error and t interval for mean bias are estimated "
                "from independent replication-level prices. This quantifies "
                "Monte Carlo uncertainty in the estimated bias; it does not "
                "remove discretization bias."
            ),
            "rmse": (
                "Replication-estimate RMSE is decomposed into squared estimated "
                "bias plus empirical within-grid replication dispersion."
            ),
            "excluded": [
                "Heston parameter uncertainty",
                "model risk",
                "market-data uncertainty",
                "calibration uncertainty",
            ],
        },
        "configuration": {
            "paths_per_replication": args.paths,
            "pilot_paths_per_replication": args.pilot_paths,
            "replicates_per_grid_point": args.replicates,
            "time_steps": args.steps,
            "parameter_sets": args.parameter_sets,
            "confidence_level": confidence_level,
            "antithetic": True,
            "control_variate": "discounted terminal stock; independent pilot beta",
        },
        "results": results,
    }


def main() -> None:
    args = build_parser().parse_args()
    report = run_study(args)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(
        f"Wrote {len(report['results'])} parameter/grid summaries "
        f"({args.replicates} independent replications each) to {args.output}"
    )


if __name__ == "__main__":
    main()
