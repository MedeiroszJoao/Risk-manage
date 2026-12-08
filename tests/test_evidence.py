from __future__ import annotations

import json
from pathlib import Path

import pytest

from riskmanage.evidence import (
    build_run_manifest,
    verify_evidence_bundle,
    write_run_manifest,
)


def _bundle(tmp_path: Path) -> Path:
    (tmp_path / "inputs").mkdir()
    (tmp_path / "outputs").mkdir()
    (tmp_path / "inputs" / "market.csv").write_text("date,value\n2026-01-01,1\n")
    (tmp_path / "outputs" / "result.json").write_text('{"var": 2.5}\n')
    return tmp_path


def test_manifest_records_hashes_environment_git_and_rng_metadata(tmp_path: Path):
    root = _bundle(tmp_path)
    manifest = build_run_manifest(
        bundle_root=root,
        experiment_id="case-001",
        command=["python", "run.py", "--seed", "17"],
        parameters={"observations": 1},
        seed={"seed": 17, "bit_generator": "PCG64", "spawn_key": []},
        data_provenance={"classification": "synthetic_not_observed"},
    )

    assert manifest["schema"] == "riskmanage.evidence-manifest"
    assert manifest["schema_version"] == 1
    assert manifest["experiment_id"] == "case-001"
    assert manifest["environment"]["python_version"]
    assert manifest["code"]["git_commit"] is None or len(manifest["code"]["git_commit"]) == 40
    assert manifest["rng"]["bit_generator"] == "PCG64"
    assert {item["role"] for item in manifest["artifacts"]} == {"input", "output"}
    assert all(len(item["sha256"]) == 64 for item in manifest["artifacts"])


def test_manifest_write_and_verify_bundle(tmp_path: Path):
    root = _bundle(tmp_path)
    manifest = build_run_manifest(
        bundle_root=root,
        experiment_id="case-verify",
        command=["python", "run.py"],
    )
    manifest_path = write_run_manifest(manifest, root)

    result = verify_evidence_bundle(manifest_path)

    assert result["valid"] is True
    assert result["verified_files"] == 2
    assert result["errors"] == []
    assert (root / "manifest.sha256").is_file()


def test_verifier_detects_tampered_artifact(tmp_path: Path):
    root = _bundle(tmp_path)
    manifest = build_run_manifest(
        bundle_root=root,
        experiment_id="case-tamper",
        command=["python", "run.py"],
    )
    manifest_path = write_run_manifest(manifest, root)
    (root / "outputs" / "result.json").write_text('{"var": 9.5}\n')

    result = verify_evidence_bundle(manifest_path)

    assert result["valid"] is False
    assert any("hash mismatch" in error.lower() for error in result["errors"])


def test_verifier_detects_missing_artifact(tmp_path: Path):
    root = _bundle(tmp_path)
    manifest = build_run_manifest(
        bundle_root=root,
        experiment_id="case-missing",
        command=["python", "run.py"],
    )
    manifest_path = write_run_manifest(manifest, root)
    (root / "inputs" / "market.csv").unlink()

    result = verify_evidence_bundle(manifest_path)

    assert result["valid"] is False
    assert any("missing" in error.lower() for error in result["errors"])


def test_manifest_rejects_path_traversal_and_absolute_paths(tmp_path: Path):
    root = _bundle(tmp_path)
    for unsafe in ("../outside.csv", str((tmp_path.parent / "outside.csv").resolve())):
        with pytest.raises(ValueError):
            build_run_manifest(
                bundle_root=root,
                experiment_id="unsafe",
                command=["python", "run.py"],
                artifacts=[{"path": unsafe, "role": "input"}],
            )


def test_manifest_redacts_secret_values_from_command(tmp_path: Path):
    root = _bundle(tmp_path)
    manifest = build_run_manifest(
        bundle_root=root,
        experiment_id="redaction",
        command=["python", "run.py", "--api-key", "do-not-record", "--token=also-secret"],
    )
    serialized = json.dumps(manifest)

    assert "do-not-record" not in serialized
    assert "also-secret" not in serialized
    assert "[REDACTED]" in serialized


def test_verifier_rejects_undeclared_artifact_added_after_manifest_creation(tmp_path: Path):
    root = _bundle(tmp_path)
    manifest = build_run_manifest(
        bundle_root=root,
        experiment_id="case-extra-file",
        command=["python", "run.py"],
    )
    manifest_path = write_run_manifest(manifest, root)
    (root / "outputs" / "unlisted.csv").write_text("not in the manifest\n")

    result = verify_evidence_bundle(manifest_path)

    assert result["valid"] is False
    assert any("undeclared artifact" in error.lower() for error in result["errors"])


def test_manifest_classifies_market_data_as_an_input_artifact(tmp_path: Path):
    root = _bundle(tmp_path)
    (root / "market_data_input.csv").write_text("date,value\n2026-01-01,1\n")

    manifest = build_run_manifest(
        bundle_root=root,
        experiment_id="case-market-input",
        command=["python", "run.py"],
    )

    market_input = next(
        item for item in manifest["artifacts"] if item["path"] == "market_data_input.csv"
    )
    assert market_input["role"] == "input"


def test_manifest_records_pull_request_head_and_base_commits(tmp_path: Path, monkeypatch):
    root = _bundle(tmp_path)
    head_sha = "a" * 40
    base_sha = "b" * 40
    monkeypatch.setenv("GITHUB_PR_HEAD_SHA", head_sha)
    monkeypatch.setenv("GITHUB_PR_BASE_SHA", base_sha)

    manifest = build_run_manifest(
        bundle_root=root,
        experiment_id="case-pr-provenance",
        command=["python", "run.py"],
    )

    assert manifest["ci"]["GITHUB_PR_HEAD_SHA"] == head_sha
    assert manifest["ci"]["GITHUB_PR_BASE_SHA"] == base_sha
