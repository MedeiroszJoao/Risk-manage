from __future__ import annotations

import argparse
import json
from pathlib import Path
import shlex

from riskmanage.evidence import build_run_manifest, write_run_manifest
from riskmanage.randomness import seed_manifest_metadata


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Create a SHA-256 evidence manifest for files in an experiment bundle."
    )
    parser.add_argument("--bundle-dir", required=True, type=Path)
    parser.add_argument("--experiment-id", required=True)
    parser.add_argument("--command", required=True, help="original experiment command as shell text")
    parser.add_argument("--parameters", default="{}", help="JSON object with experiment parameters")
    parser.add_argument("--seed", type=int, default=None)
    parser.add_argument("--bit-generator", default="PCG64")
    args = parser.parse_args()

    try:
        parameters = json.loads(args.parameters)
    except json.JSONDecodeError as exc:
        parser.error(f"--parameters must be valid JSON: {exc}")
    if not isinstance(parameters, dict):
        parser.error("--parameters must decode to a JSON object")

    data_provenance = {}
    provenance_path = args.bundle_dir / "market_data_provenance.json"
    if provenance_path.is_file():
        loaded = json.loads(provenance_path.read_text(encoding="utf-8"))
        if isinstance(loaded, dict):
            data_provenance = loaded

    observed_rng = data_provenance.get("rng_provenance")
    if observed_rng is not None and not isinstance(observed_rng, dict):
        parser.error("market_data_provenance.json rng_provenance must be a JSON object")

    seed_metadata = (
        seed_manifest_metadata(args.seed, bit_generator=args.bit_generator)
        if args.seed is not None
        else None
    )
    if seed_metadata is not None and observed_rng is not None:
        for field in (
            "bit_generator",
            "seed_entropy",
            "spawn_key",
            "pool_size",
            "numpy_version",
        ):
            if observed_rng.get(field) != seed_metadata[field]:
                parser.error(
                    f"run RNG provenance mismatch for {field}: "
                    "the manifest seed/BitGenerator do not match market_data_provenance.json"
                )
        seed_metadata = {**observed_rng, "seed": seed_metadata["seed"]}
    elif seed_metadata is None and observed_rng is not None:
        seed_metadata = dict(observed_rng)
        if "seed" not in seed_metadata and isinstance(data_provenance.get("seed"), int):
            seed_metadata["seed"] = data_provenance["seed"]
    manifest = build_run_manifest(
        bundle_root=args.bundle_dir,
        experiment_id=args.experiment_id,
        command=shlex.split(args.command),
        parameters=parameters,
        seed=seed_metadata,
        data_provenance=data_provenance,
        repo_root=Path(__file__).resolve().parents[1],
    )
    destination = write_run_manifest(manifest, args.bundle_dir)
    print(
        json.dumps(
            {
                "manifest": str(destination),
                "artifacts": len(manifest["artifacts"]),
                "experiment_id": args.experiment_id,
                "working_tree_state": manifest["code"]["working_tree_state"],
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
