from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pytest

from riskmanage.evidence import verify_evidence_bundle
from riskmanage.experiments import create_experiment_bundle


def _sources(tmp_path: Path) -> tuple[Path, Path]:
    first = tmp_path / "input.csv"
    second = tmp_path / "result.json"
    first.write_bytes(b"date,value\n2026-01-01,1.25\n")
    second.write_bytes(b'{"estimate": 1.25}\n')
    return first, second


def test_experiment_bundle_copies_bytes_and_verifies_declared_roles(tmp_path: Path):
    source_input, source_output = _sources(tmp_path)
    input_digest_before = hashlib.sha256(source_input.read_bytes()).hexdigest()
    output_digest_before = hashlib.sha256(source_output.read_bytes()).hexdigest()
    final = tmp_path / "evidence" / "case-001"

    manifest_path = create_experiment_bundle(
        bundle_root=final,
        experiment_id="case-001",
        command=["python", "run.py", "--seed", "17"],
        parameters={"observations": 1},
        seed={"seed": 17, "bit_generator": "PCG64"},
        artifact_sources={
            "inputs/market.csv": source_input,
            "results/report.json": source_output,
        },
        artifact_roles={"inputs/market.csv": "input"},
        data_provenance={"classification": "synthetic_not_observed"},
    )

    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    assert manifest_path == final / "manifest.json"
    assert (final / "inputs/market.csv").read_bytes() == source_input.read_bytes()
    assert (final / "results/report.json").read_bytes() == source_output.read_bytes()
    assert hashlib.sha256(source_input.read_bytes()).hexdigest() == input_digest_before
    assert hashlib.sha256(source_output.read_bytes()).hexdigest() == output_digest_before
    assert {row["path"]: row["role"] for row in manifest["artifacts"]} == {
        "inputs/market.csv": "input",
        "results/report.json": "output",
    }
    assert all(len(row["sha256"]) == 64 for row in manifest["artifacts"])
    verification = verify_evidence_bundle(manifest_path)
    assert verification["valid"] is True
    assert verification["verified_files"] == 2
    assert verification["errors"] == []


@pytest.mark.parametrize(
    "destination",
    [
        "../outside.json",
        "/absolute/outside.json",
        "manifest.json",
        "manifest.sha256",
        "nested/../outside.json",
    ],
)
def test_experiment_bundle_rejects_unsafe_destination_paths(
    tmp_path: Path,
    destination: str,
):
    source, _ = _sources(tmp_path)
    with pytest.raises(ValueError):
        create_experiment_bundle(
            bundle_root=tmp_path / "bundle",
            experiment_id="unsafe-path",
            command=["python", "run.py"],
            parameters={},
            seed=None,
            artifact_sources={destination: source},
        )


def test_experiment_bundle_rejects_duplicate_and_prefix_colliding_destinations(
    tmp_path: Path,
):
    source, _ = _sources(tmp_path)
    with pytest.raises(ValueError, match="duplicate"):
        create_experiment_bundle(
            bundle_root=tmp_path / "duplicate",
            experiment_id="duplicate-path",
            command=["python", "run.py"],
            parameters={},
            seed=None,
            artifact_sources={"nested/./report.json": source, "nested/report.json": source},
        )
    with pytest.raises(ValueError, match="cannot contain"):
        create_experiment_bundle(
            bundle_root=tmp_path / "prefix",
            experiment_id="prefix-collision",
            command=["python", "run.py"],
            parameters={},
            seed=None,
            artifact_sources={"report": source, "report/detail.json": source},
        )


def test_experiment_bundle_rejects_role_map_errors(tmp_path: Path):
    source, _ = _sources(tmp_path)
    arguments = {
        "bundle_root": tmp_path / "bad-role",
        "experiment_id": "bad-role",
        "command": ["python", "run.py"],
        "parameters": {},
        "seed": None,
        "artifact_sources": {"report.json": source},
    }
    with pytest.raises(ValueError, match="unknown destinations"):
        create_experiment_bundle(
            **arguments,
            artifact_roles={"not-a-destination": "input"},
        )
    with pytest.raises(ValueError, match="must be 'input' or 'output'"):
        create_experiment_bundle(
            **arguments,
            artifact_roles={"report.json": "intermediate"},
        )
    with pytest.raises(ValueError, match="artifact_roles must be a mapping"):
        create_experiment_bundle(**arguments, artifact_roles=[])


def test_experiment_bundle_rejects_missing_and_symlinked_sources(tmp_path: Path):
    source, _ = _sources(tmp_path)
    with pytest.raises(FileNotFoundError):
        create_experiment_bundle(
            bundle_root=tmp_path / "missing",
            experiment_id="missing-source",
            command=["python", "run.py"],
            parameters={},
            seed=None,
            artifact_sources={"missing.csv": tmp_path / "missing.csv"},
        )

    symlink_source = tmp_path / "source-link.csv"
    symlink_source.symlink_to(source)
    with pytest.raises(ValueError, match="symlink"):
        create_experiment_bundle(
            bundle_root=tmp_path / "symlink",
            experiment_id="symlink-source",
            command=["python", "run.py"],
            parameters={},
            seed=None,
            artifact_sources={"source.csv": symlink_source},
        )


def test_experiment_bundle_rejects_existing_destination_and_does_not_overwrite(
    tmp_path: Path,
):
    source, _ = _sources(tmp_path)
    destination = tmp_path / "existing"
    destination.mkdir()
    sentinel = destination / "keep.txt"
    sentinel.write_text("preserve", encoding="utf-8")

    with pytest.raises(FileExistsError):
        create_experiment_bundle(
            bundle_root=destination,
            experiment_id="no-overwrite",
            command=["python", "run.py"],
            parameters={},
            seed=None,
            artifact_sources={"report.json": source},
        )
    assert sentinel.read_text(encoding="utf-8") == "preserve"


def test_experiment_bundle_copy_failure_leaves_no_partial_publication(
    tmp_path: Path,
    monkeypatch,
):
    import riskmanage.experiments as experiments

    source_a, source_b = _sources(tmp_path)
    destination = tmp_path / "failed-publication"
    original_copy = experiments.shutil.copyfile
    calls = 0

    def fail_on_second_copy(source, target, *args, **kwargs):
        nonlocal calls
        calls += 1
        if calls == 2:
            raise OSError("simulated copy failure")
        return original_copy(source, target, *args, **kwargs)

    monkeypatch.setattr(experiments.shutil, "copyfile", fail_on_second_copy)

    with pytest.raises(OSError, match="simulated copy failure"):
        create_experiment_bundle(
            bundle_root=destination,
            experiment_id="failed-copy",
            command=["python", "run.py"],
            parameters={},
            seed=None,
            artifact_sources={
                "a/input.csv": source_a,
                "b/result.json": source_b,
            },
        )

    assert not destination.exists()
    assert list(tmp_path.glob(".failed-publication.staging-*")) == []


def test_experiment_bundle_rejects_symlink_in_source_parent(tmp_path: Path):
    source, _ = _sources(tmp_path)
    target_directory = tmp_path / "real-directory"
    target_directory.mkdir()
    target = target_directory / "file.csv"
    target.write_bytes(source.read_bytes())
    linked_directory = tmp_path / "linked-directory"
    linked_directory.symlink_to(target_directory, target_is_directory=True)

    with pytest.raises(ValueError, match="contains a symlink"):
        create_experiment_bundle(
            bundle_root=tmp_path / "parent-symlink",
            experiment_id="parent-symlink",
            command=["python", "run.py"],
            parameters={},
            seed=None,
            artifact_sources={"source.csv": linked_directory / "file.csv"},
        )
