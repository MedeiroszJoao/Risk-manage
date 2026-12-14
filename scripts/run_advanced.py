"""Execute one frozen design in a clean checkout, with a fresh evidence directory."""

import argparse
import hashlib
import importlib
import os
import platform
import resource
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from riskmanage.evidence import build_run_manifest, write_run_manifest, verify_evidence_bundle
from riskmanage.randomness import seed_manifest_metadata


def git(*args):
    return subprocess.check_output(["git", *args], text=True).strip()


def now():
    return datetime.now(timezone.utc).isoformat()


def main():
    p = argparse.ArgumentParser()
    studies = ["sampling", "weak", "strong", "joint"]
    p.add_argument("study", choices=studies)
    p.add_argument("label", choices=["confirm", "replay"])
    p.add_argument(
        "--published", help="Optional remote SHA of an independently verified identical tree"
    )
    args = p.parse_args()
    if git("status", "--porcelain"):
        raise RuntimeError("clean worktree required")
    seed = 817101 + studies.index(args.study)
    module = importlib.import_module("advanced_" + args.study)
    out = Path("reports/generated/advanced") / args.study / args.label
    out.mkdir(parents=True, exist_ok=False)
    start = now()
    begin = time.perf_counter()
    module.run(out, seed)
    elapsed = time.perf_counter() - begin
    cpu = platform.processor()
    if Path("/proc/cpuinfo").exists():
        cpu = next(
            (
                line.split(":")[-1].strip()
                for line in Path("/proc/cpuinfo").read_text().splitlines()
                if line.startswith("model name")
            ),
            cpu,
        )
    files = [
        Path("uv.lock"),
        Path(module.__file__),
        Path("docs/advanced") / (args.study + "_protocol.md"),
    ]
    meta = dict(
        git_tree=git("rev-parse", "HEAD^{tree}"),
        published=args.published,
        study=args.study,
        label=args.label,
        seconds=elapsed,
        cpu=cpu,
        logical=os.cpu_count(),
        maxrss_linux_kib=[
            resource.getrusage(i).ru_maxrss
            for i in (resource.RUSAGE_SELF, resource.RUSAGE_CHILDREN)
        ],
        thread_limits={k: os.getenv(k) for k in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS")},
        sha256={f.name: hashlib.sha256(f.read_bytes()).hexdigest() for f in files},
    )
    manifest = build_run_manifest(
        bundle_root=out,
        experiment_id="advanced-" + args.study,
        command=["python", *sys.argv],
        parameters=meta,
        seed=seed_manifest_metadata(seed),
        started_at_utc=start,
        completed_at_utc=now(),
    )
    result = verify_evidence_bundle(write_run_manifest(manifest, out))
    if not result["valid"] or manifest["code"]["working_tree_state"] != "clean":
        raise RuntimeError((result, manifest["code"]))
    print(args.study, args.label, elapsed, result)


if __name__ == "__main__":
    main()
