from __future__ import annotations

import json
from pathlib import Path
import runpy
import subprocess
import sys

from riskmanage.evidence import verify_evidence_bundle


_RUNNER = Path(__file__).resolve().parents[1] / "scripts" / "run_heston_benchmark.py"
_build_seed_schedule = runpy.run_path(str(_RUNNER))["build_heston_benchmark_seed_schedule"]


def test_heston_benchmark_seed_schedule_matches_existing_seed_formulas():
    root = 20261125
    schedule = _build_seed_schedule(root)

    pricing = schedule["pricing_calls"]
    convergence = schedule["time_step_convergence_calls"]
    assert len(pricing) == 6
    assert len(convergence) == 10
    assert [entry["seed"] for entry in pricing] == list(range(root, root + 6))
    assert [entry["seed"] for entry in convergence] == [
        root + 10_000 + int(100 * maturity) + steps
        for maturity in (0.5, 1.0)
        for steps in (16, 32, 64, 128, 256)
    ]
    assert len({entry["seed"] for entry in pricing + convergence}) == 16


def test_heston_benchmark_cli_creates_auditable_evidence_bundle(tmp_path: Path):
    repository_root = Path(__file__).resolve().parents[1]
    report_path = tmp_path / "heston_benchmark.json"
    bundle_path = tmp_path / "heston_evidence"
    subprocess.run(
        [
            sys.executable,
            "scripts/run_heston_benchmark.py",
            "--paths", "32",
            "--steps", "2",
            "--pilot-paths", "16",
            "--seed", "12345",
            "--output", str(report_path),
            "--evidence-dir", str(bundle_path),
        ],
        cwd=repository_root,
        check=True,
        capture_output=True,
        text=True,
    )

    report = json.loads(report_path.read_text(encoding="utf-8"))
    manifest_path = bundle_path / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    verification = verify_evidence_bundle(manifest_path)

    assert verification["valid"] is True
    assert verification["verified_files"] == 1
    assert (bundle_path / "heston_benchmark.json").read_bytes() == report_path.read_bytes()
    assert report["classification"] == "synthetic_parameters_not_market_calibration"
    assert len(report["cases"]) == 6
    assert len(report["time_step_convergence"]) == 10

    rng = report["random_number_generation"]
    assert rng["seed"] == 12345
    assert rng["bit_generator"] == "PCG64"
    assert manifest["rng"] == rng
    recorded_schedule = manifest["parameters"]["seed_schedule"]
    assert recorded_schedule == rng["seed_schedule"]

    report_pricing_seeds = [row["seed"] for row in report["cases"]]
    report_convergence_seeds = [row["seed"] for row in report["time_step_convergence"]]
    assert report_pricing_seeds == [
        row["seed"] for row in recorded_schedule["pricing_calls"]
    ]
    assert report_convergence_seeds == [
        row["seed"] for row in recorded_schedule["time_step_convergence_calls"]
    ]
    assert manifest["data_provenance"]["market_data_input_consumed"] is False
