"""Check archived replication at full CSV precision, independent of the reducers."""

import csv
import gzip
import hashlib
import json
from pathlib import Path

import pytest

from riskmanage.evidence import verify_evidence_bundle

ROOT = Path(__file__).resolve().parents[1]


def records(path):
    reader = gzip.open if path.suffix == ".gz" else open
    with reader(path, "rt", newline="") as f:
        rows = csv.DictReader(f)
        noise = {"elapsed", "prep", "cost", "fit", "rss", "worker_peak_rss", "seconds"}
        return [
            tuple((k, v) for k, v in row.items() if k not in noise and not k.endswith("_s"))
            for row in rows
        ]


@pytest.mark.parametrize("study", ["sampling", "strong", "weak", "joint"])
def test_replay(study):
    root = ROOT / "reports/advanced" / study
    files = []
    for label in ["confirm", "replay"]:
        path = root / label / "manifest.json"
        assert verify_evidence_bundle(path)["valid"]
        m = json.loads(path.read_text())
        assert m["code"]["working_tree_state"] == "clean"
        assert m["parameters"]["label"] == label
        for f in [
            ROOT / "uv.lock",
            ROOT / "scripts" / f"advanced_{study}.py",
            ROOT / "docs/advanced" / f"{study}_protocol.md",
        ]:
            assert hashlib.sha256(f.read_bytes()).hexdigest() == m["parameters"]["sha256"][f.name]
        files.append({file.name for file in path.parent.glob("*.csv*")})
    assert files[0] and files[0] == files[1]
    for name in files[0]:
        a = records(root / "confirm" / name)
        b = records(root / "replay" / name)
        assert a and len(a) == len(b)
        for x, y in zip(a, b, strict=True):
            assert x == y
