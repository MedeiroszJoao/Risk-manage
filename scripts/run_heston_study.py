"""Fixed plans, immutable output directories, independent seed domains."""

from concurrent.futures import ProcessPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
from itertools import product
import argparse
import csv
import gzip
import hashlib
import json
import os
import platform
import shutil
import subprocess
import sys
import time

import numpy as np
from riskmanage.evidence import build_run_manifest, write_run_manifest, verify_evidence_bundle
from riskmanage.heston import _qe_step, HestonParameters
from riskmanage.heston_study import CASES, temporal, benchmark
from riskmanage.randomness import seed_manifest_metadata


def run(task):
    kind, *args = task
    if kind == "reference":
        from audit_heston_reference import check

        return [check(*args)]
    if kind == "temporal":
        return temporal(*args)
    return [benchmark(*args)]


def design(stage, seed):
    if stage == "reference":
        return [("reference", c) for c in CASES]
    if stage == "smoke":
        return [("temporal", seed, "safe", r, 128, [4, 8]) for r in range(4)] + [
            ("benchmark", seed, "breach", r, 128, 8, m)
            for r, m in product(range(4), ["MC", "AV", "Sobol", "BB", "FTE"])
        ]
    primary = ["safe", "breach"]
    if stage == "temporal":
        return [
            ("temporal", seed, c, r, 8192, [8, 16, 32, 64, 128, 256, 512])
            for c, r in product(primary, range(40))
        ]
    if stage == "fixed":
        return [("temporal", seed, c, r, 131072, [8]) for c, r in product(primary, range(64))]
    jobs = []
    for c, r in product(primary, range(40)):
        for power in [8, 10, 12, 14, 16, 18]:
            for m in ["MC", "AV", "Sobol", "BB"]:
                jobs.append(("benchmark", seed, c, r, 2**power, 8, m))
        for g, m in product([32, 128], ["MC", "AV", "Sobol", "BB"]):
            jobs.append(("benchmark", seed, c, r, 4096, g, m))
    for c, r in product(CASES, range(40)):
        for m in ["FTE"] if c in primary else ["BB", "AV", "FTE"]:
            jobs.append(("benchmark", seed, c, r, 4096, 32, m))
    np.random.default_rng([seed, 3]).shuffle(jobs)
    return jobs


def now():
    return datetime.now(timezone.utc).isoformat()


def git(*args):
    return subprocess.check_output(["git", *args], text=True).strip()


def main():
    parser = argparse.ArgumentParser()
    stages = ["smoke", "reference", "temporal", "fixed", "benchmark"]
    parser.add_argument("stage", choices=stages)
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--seed", type=int)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument(
        "--published-commit", default=None, help="GitHub commit for a verified identical tree"
    )
    args = parser.parse_args()
    stage = args.stage
    seed = args.seed if args.seed is not None else 915000 + stages.index(stage)
    start = now()
    begin = time.perf_counter()
    out = args.out
    tree = git("rev-parse", "HEAD^{tree}")
    if stage != "smoke" and git("status", "--porcelain"):
        raise RuntimeError("commit the study before running")
    jobs = design(stage, seed)
    out.mkdir(parents=True, exist_ok=False)
    (out / "inputs").mkdir()
    for source in ["uv.lock", "docs/research/NUMERICAL_RESEARCH_PROTOCOL.md"]:
        shutil.copy(source, out / "inputs")
    if stage in ("temporal", "fixed", "benchmark"):
        refs = out.parent / "reference"
        if not verify_evidence_bundle(refs / "manifest.json")["valid"]:
            raise ValueError("reference integrity failure")
        with gzip.open(refs / "rows.csv.gz", "rt") as f:
            refrows = list(csv.DictReader(f))
        if {r["case"] for r in refrows if r["accepted"] == "True"} != set(CASES):
            raise ValueError("reference gate failed")
        shutil.copy(refs / "rows.csv.gz", out / "inputs/reference.csv.gz")
    counts = {}
    with (
        ProcessPoolExecutor(args.workers) as pool,
        gzip.open(out / "rows.csv.gz", "wt", newline="") as f,
    ):
        writer = None
        for i, rows in enumerate(pool.map(run, jobs)):
            if writer is None:
                fields = list(rows[0])
                if stage == "smoke":
                    fields.extend(
                        "method sequence_s simulation_s total_s pilot_s worker_peak_rss payoff_s prep_s".split()
                    )
                writer = csv.DictWriter(f, fieldnames=fields)
                writer.writeheader()
            writer.writerows(rows)
            counts[rows[0]["case"]] = counts.get(rows[0]["case"], 0) + len(rows)
            if i % 100 == 0:
                f.flush()
                print(i + 1, len(jobs), flush=True)
    if stage == "reference":
        try:
            _qe_step(
                np.array([0.04]),
                np.zeros(1),
                HestonParameters(100, 0.04, 1, 0.04, 0.5, 0.9, 0.03),
                20.0,
                1.5,
            )
        except ValueError as err:
            if "moment" not in str(err):
                raise
            (out / "rejection.txt").write_text(
                "xi=.5 rho=.9 k=1 theta=v0=.04 dt=20: " + str(err) + "\n"
            )
        else:
            raise AssertionError("expected an MGF pole")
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
    meta = dict(
        stage=stage,
        workers=args.workers,
        cpu=cpu,
        logical=os.cpu_count(),
        cases=CASES,
        git_tree=tree,
        published_commit=args.published_commit,
        rows=counts,
        job_order_sha256=hashlib.sha256(json.dumps(jobs).encode()).hexdigest(),
        thread_limits={k: os.getenv(k) for k in ["OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS"]},
        duration_s=time.perf_counter() - begin,
    )
    manifest = build_run_manifest(
        bundle_root=out,
        experiment_id="heston-" + stage,
        command=["python", *sys.argv],
        parameters=meta,
        seed=seed_manifest_metadata(seed),
        started_at_utc=start,
        completed_at_utc=now(),
    )
    path = write_run_manifest(manifest, out)
    result = verify_evidence_bundle(path)
    if not result["valid"]:
        raise RuntimeError(result)
    print(result, meta["duration_s"])


if __name__ == "__main__":
    main()
