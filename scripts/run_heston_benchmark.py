from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import sys

import numpy as np

from riskmanage.experiments import create_experiment_bundle
from riskmanage.randomness import seed_manifest_metadata

from riskmanage.heston import (
    HestonParameters,
    heston_monte_carlo_price,
    heston_price_fourier,
)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Compare Heston Fourier prices with QE-M Monte Carlo estimates."
    )
    parser.add_argument("--paths", type=int, default=20_000)
    parser.add_argument("--steps", type=int, default=96)
    parser.add_argument("--pilot-paths", type=int, default=2_048)
    parser.add_argument("--seed", type=int, default=20261125)
    parser.add_argument(
        "--evidence-dir",
        type=Path,
        default=None,
        help="optional new directory for a closed, hash-verified experiment evidence bundle",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("reports/generated/heston_benchmark.json"),
    )
    return parser


def build_heston_benchmark_seed_schedule(root_seed: int) -> dict[str, list[dict[str, object]]]:
    """Describe every seed passed to the benchmark without changing its schedule."""
    pricing_calls = []
    for maturity in (0.5, 1.0):
        for moneyness in (0.90, 1.00, 1.10):
            seed = root_seed + len(pricing_calls)
            pricing_calls.append(
                {
                    "call_index": len(pricing_calls),
                    "maturity_years": maturity,
                    "moneyness": moneyness,
                    "seed": seed,
                }
            )

    convergence_calls = []
    for maturity in (0.5, 1.0):
        for step_count in (16, 32, 64, 128, 256):
            seed = root_seed + 10_000 + int(100 * maturity) + step_count
            convergence_calls.append(
                {
                    "call_index": len(convergence_calls),
                    "maturity_years": maturity,
                    "n_steps": step_count,
                    "seed": seed,
                }
            )
    return {
        "pricing_calls": pricing_calls,
        "time_step_convergence_calls": convergence_calls,
    }


def main() -> None:
    args = build_parser().parse_args()
    if args.paths < 4 or args.steps < 1 or args.pilot_paths < 4:
        raise SystemExit("paths, steps and pilot-paths must be positive (minimum 4 paths)")
    if args.paths % 2 or args.pilot_paths % 2:
        raise SystemExit("paths and pilot-paths must be even when antithetic sampling is enabled")

    started_at_utc = datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")
    seed_schedule = build_heston_benchmark_seed_schedule(args.seed)
    default_rng_bit_generator = type(np.random.default_rng(args.seed).bit_generator).__name__
    rng_metadata = seed_manifest_metadata(
        args.seed, bit_generator=default_rng_bit_generator
    )
    params = HestonParameters(
        spot=100.0,
        variance0=0.04,
        mean_reversion=1.5,
        long_run_variance=0.04,
        vol_of_variance=0.5,
        correlation=-0.7,
        risk_free_rate=0.03,
        dividend_yield=0.01,
    )
    cases = []
    for seed_entry in seed_schedule["pricing_calls"]:
        maturity = float(seed_entry["maturity_years"])
        moneyness = float(seed_entry["moneyness"])
        seed = int(seed_entry["seed"])
        strike = params.spot * moneyness
        fourier = heston_price_fourier(strike, maturity, params, "call")
        monte_carlo = heston_monte_carlo_price(
            strike,
            maturity,
            params,
            n_paths=args.paths,
            n_steps=args.steps,
            seed=seed,
            pilot_paths=args.pilot_paths,
        )
        standard_error = monte_carlo["standard_error"]
        cases.append(
            {
                "maturity_years": maturity,
                "strike": strike,
                "seed": seed,
                "moneyness": moneyness,
                "fourier_price": fourier["price"],
                "fourier_quadrature_error_estimate": fourier[
                    "quadrature_error_estimate"
                ],
                "qe_monte_carlo_price": monte_carlo["price"],
                "monte_carlo_standard_error": standard_error,
                "monte_carlo_confidence_interval": monte_carlo[
                    "confidence_interval"
                ],
                "price_difference_mc_minus_fourier": (
                    monte_carlo["price"] - fourier["price"]
                ),
                "difference_in_standard_errors": (
                    (monte_carlo["price"] - fourier["price"]) / standard_error
                    if standard_error > 0.0
                    else None
                ),
                "variance_reduction_factor": monte_carlo[
                    "variance_reduction_factor"
                ],
                "stock_martingale_relative_error": monte_carlo[
                    "stock_martingale_relative_error"
                ],
                "n_paths": monte_carlo["n_paths"],
                "n_steps": monte_carlo["n_steps"],
                "effective_samples": monte_carlo["effective_samples"],
            }
        )

    convergence = []
    for seed_entry in seed_schedule["time_step_convergence_calls"]:
        maturity = float(seed_entry["maturity_years"])
        step_count = int(seed_entry["n_steps"])
        seed = int(seed_entry["seed"])
        strike = params.spot
        fourier_price = heston_price_fourier(strike, maturity, params, "call")["price"]
        monte_carlo = heston_monte_carlo_price(
            strike,
            maturity,
            params,
            n_paths=args.paths,
            n_steps=step_count,
            seed=seed,
            pilot_paths=args.pilot_paths,
        )
        standard_error = monte_carlo["standard_error"]
        convergence.append(
            {
                "maturity_years": maturity,
                "strike": strike,
                "n_steps": step_count,
                "seed": seed,
                "qe_monte_carlo_price": monte_carlo["price"],
                "monte_carlo_standard_error": standard_error,
                "monte_carlo_confidence_interval": monte_carlo[
                    "confidence_interval"
                ],
                "fourier_reference_price": fourier_price,
                "price_difference_mc_minus_fourier": (
                    monte_carlo["price"] - fourier_price
                ),
                "difference_in_standard_errors": (
                    (monte_carlo["price"] - fourier_price) / standard_error
                    if standard_error > 0.0
                    else None
                ),
                "stock_martingale_relative_error": monte_carlo[
                    "stock_martingale_relative_error"
                ],
            }
        )

    report = {
        "title": "Heston Fourier vs QE-M Monte Carlo benchmark",
        "classification": "synthetic_parameters_not_market_calibration",
        "seed": args.seed,
        "random_number_generation": {
            **rng_metadata,
            "generator": "numpy.random.default_rng inside heston_monte_carlo_price",
            "stream_derivation": (
                "pricing call seed = root_seed + call_index; convergence seed = "
                "root_seed + 10_000 + int(100 * maturity_years) + n_steps"
            ),
            "seed_schedule": seed_schedule,
        },
        "parameters": {
            "spot": params.spot,
            "variance0": params.variance0,
            "mean_reversion": params.mean_reversion,
            "long_run_variance": params.long_run_variance,
            "vol_of_variance": params.vol_of_variance,
            "correlation": params.correlation,
            "risk_free_rate": params.risk_free_rate,
            "dividend_yield": params.dividend_yield,
            "feller_ratio": params.feller_ratio,
            "feller_condition_satisfied": params.feller_condition_satisfied,
        },
        "simulation": {
            "paths_per_case": args.paths,
            "time_steps": args.steps,
            "pilot_paths": args.pilot_paths,
            "antithetic": True,
            "control_variate": "discounted stock, beta estimated on independent pilot",
        },
        "uncertainty_boundary": (
            "Monte Carlo confidence intervals are conditional on QE time discretization; "
            "they exclude discretization bias, parameter uncertainty and model risk. "
            "Fourier quadrature error is reported separately."
        ),
        "cases": cases,
        "time_step_convergence": convergence,
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {len(cases)} benchmark cases to {args.output}")

    if args.evidence_dir is not None:
        completed_at_utc = datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")
        manifest_path = create_experiment_bundle(
            bundle_root=args.evidence_dir,
            experiment_id="heston-fourier-qem-benchmark",
            command=[sys.executable, *sys.argv],
            parameters={
                "paths": args.paths,
                "steps": args.steps,
                "pilot_paths": args.pilot_paths,
                "root_seed": args.seed,
                "heston_parameters": report["parameters"],
                "seed_schedule": seed_schedule,
                "maturities_years": [0.5, 1.0],
                "moneyness_grid": [0.90, 1.00, 1.10],
            },
            seed=report["random_number_generation"],
            artifact_sources={"heston_benchmark.json": args.output},
            data_provenance={
                "classification": "synthetic_heston_parameter_benchmark",
                "market_data_input_consumed": False,
                "market_data_source": None,
            },
            repo_root=Path(__file__).resolve().parents[1],
            started_at_utc=started_at_utc,
            completed_at_utc=completed_at_utc,
        )
        print(f"Verified Heston evidence bundle: {manifest_path}")


if __name__ == "__main__":
    main()
