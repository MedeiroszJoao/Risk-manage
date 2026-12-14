"""CI gate independent of the pandas reducer."""

import csv
import gzip
import math
from pathlib import Path
from statistics import mean, stdev

import pytest
from scipy.stats import t
from riskmanage.evidence import verify_evidence_bundle

ROOT = Path(__file__).resolve().parents[1] / "reports/heston"


def rows(stage):
    assert verify_evidence_bundle(ROOT / stage / "manifest.json")["valid"]
    with gzip.open(ROOT / stage / "rows.csv.gz", "rt") as f:
        return list(csv.DictReader(f))


def test_confirmatory_tables():
    refs = {r["case"]: float(r["ref"]) for r in rows("reference") if r["accepted"] == "True"}
    assert len(refs) == 6
    raw = rows("temporal")
    assert len(raw) == 560 and len(rows("fixed")) == 128
    with (ROOT / "results/temporal.csv").open() as f:
        table = list(csv.DictReader(f))
    assert len(table) == 14
    for r in table:
        x = [
            float(a["price"]) - refs[r["case"]]
            for a in raw
            if (a["case"], a["steps"]) == (r["case"], r["steps"])
        ]
        assert len(x) == 40
        bound = abs(mean(x)) + t.isf(0.025 / 26, 39) * stdev(x) / math.sqrt(40)
        assert float(r["abs_bound"]) == pytest.approx(bound, abs=1e-12)
        assert (r["equivalent"] == "True") == bool(bound < 0.01 - 1e-7)
    runs = rows("benchmark")
    assert len(runs) == 3120
    with (ROOT / "results/efficiency.csv").open() as f:
        cells = list(csv.DictReader(f))
    assert len(cells) == 156
    for cell in cells:
        method, _, cv = cell["method"].partition("+")
        group = [
            a
            for a in runs
            if a["method"] == method and all(a[k] == cell[k] for k in ("case", "steps", "n"))
        ]
        assert sorted(int(a["rep"]) for a in group) == list(range(40))
        values = [float(a["price" if cv else "raw"]) for a in group]
        cost = mean(float(a["total_s"]) - (0 if cv else float(a["pilot_s"])) for a in group)
        assert float(cell["variance_seconds"]) == pytest.approx(stdev(values) ** 2 * cost, rel=1e-8)
        rmse = math.sqrt(mean((x - refs[cell["case"]]) ** 2 for x in values))
        assert float(cell["rmse"]) == pytest.approx(rmse, abs=1e-12)


def test_ci_smoke_separate_from_confirmation(tmp_path):
    import subprocess
    import sys

    dest = tmp_path / "smoke"
    subprocess.run(
        [
            sys.executable,
            "scripts/run_heston_study.py",
            "smoke",
            "--workers",
            "1",
            "--out",
            str(dest),
        ],
        check=True,
        cwd=ROOT.parents[1],
    )
    assert verify_evidence_bundle(dest / "manifest.json")["valid"]
    with gzip.open(dest / "rows.csv.gz", "rt") as f:
        assert len(list(csv.DictReader(f))) == 28
