from __future__ import annotations

import hashlib
import json
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest

from riskmanage.evidence import (
    _git_worktree_paths,
    _json_safe,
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



def test_json_safe_serializes_sets_in_stable_order_and_arrays_as_lists():
    assert _json_safe({"values": {3, 1, 2}}) == {"values": [1, 2, 3]}
    assert _json_safe({"matrix": np.array([[1, 2], [3, 4]])}) == {
        "matrix": [[1, 2], [3, 4]]
    }


def test_json_safe_rejects_mapping_keys_that_collapse_to_same_string():
    with pytest.raises(ValueError, match="collide"):
        _json_safe({1: "integer key", "1": "string key"})


def test_json_safe_rejects_non_finite_float_values():
    with pytest.raises(ValueError, match="NaN or infinity"):
        _json_safe({"estimate": float("nan")})


def test_git_worktree_snapshot_preserves_unusual_names_and_rename_sources(monkeypatch):
    import riskmanage.evidence as evidence

    payload = (
        b" M path with spaces.csv\0"
        b"?? line\nbreak.csv\0"
        b"R  new name.csv\0old name.csv\0"
    )
    monkeypatch.setattr(
        evidence.subprocess,
        "run",
        lambda *args, **kwargs: SimpleNamespace(returncode=0, stdout=payload),
    )

    paths = _git_worktree_paths(Path("."))

    assert paths == ["line\nbreak.csv", "new name.csv", "old name.csv", "path with spaces.csv"]


def test_verifier_rejects_non_object_manifest_even_with_valid_checksum(tmp_path: Path):
    root = _bundle(tmp_path)
    manifest_path = root / "manifest.json"
    payload = b"[]\n"
    manifest_path.write_bytes(payload)
    (root / "manifest.sha256").write_text(
        f"{hashlib.sha256(payload).hexdigest()}  manifest.json\n",
        encoding="ascii",
    )

    result = verify_evidence_bundle(manifest_path)

    assert result["valid"] is False
    assert "manifest root must be a JSON object" in result["errors"]


def test_verifier_rejects_malformed_artifact_metadata_with_valid_manifest_checksum(
    tmp_path: Path,
):
    root = _bundle(tmp_path)
    manifest = build_run_manifest(
        bundle_root=root,
        experiment_id="malformed-entry",
        command=["python", "run.py"],
    )
    manifest["artifacts"][0]["role"] = "input-or-output"
    manifest_path = write_run_manifest(manifest, root)
    payload = manifest_path.read_bytes()
    # Re-signing the checksum models a structurally invalid but internally rehashed manifest.
    (root / "manifest.sha256").write_text(
        f"{hashlib.sha256(payload).hexdigest()}  manifest.json\n",
        encoding="ascii",
    )

    result = verify_evidence_bundle(manifest_path)

    assert result["valid"] is False
    assert any("invalid artifact role" in error for error in result["errors"])


def test_verifier_rejects_symlinked_manifest_checksum(tmp_path: Path):
    root = _bundle(tmp_path)
    manifest = build_run_manifest(
        bundle_root=root,
        experiment_id="symlink-checksum",
        command=["python", "run.py"],
    )
    manifest_path = write_run_manifest(manifest, root)
    checksum_path = root / "manifest.sha256"
    outside = tmp_path.parent / f"{tmp_path.name}-external-checksum"
    outside.write_text(checksum_path.read_text(encoding="ascii"), encoding="ascii")
    checksum_path.unlink()
    checksum_path.symlink_to(outside)

    result = verify_evidence_bundle(manifest_path)

    assert result["valid"] is False
    assert any("must not be a symlink" in error for error in result["errors"])



def test_manifest_redaction_rejects_colliding_mapping_keys(tmp_path: Path):
    root = _bundle(tmp_path)
    with pytest.raises(ValueError, match="collide"):
        build_run_manifest(
            bundle_root=root,
            experiment_id="colliding-keys",
            command=["python", "run.py"],
            parameters={1: "first", "1": "second"},
        )


def test_verifier_rejects_boolean_schema_version_even_with_valid_checksum(
    tmp_path: Path,
):
    root = _bundle(tmp_path)
    manifest = build_run_manifest(
        bundle_root=root,
        experiment_id="boolean-schema-version",
        command=["python", "run.py"],
    )
    manifest["schema_version"] = True
    manifest_path = write_run_manifest(manifest, root)
    payload = manifest_path.read_bytes()
    (root / "manifest.sha256").write_text(
        f"{hashlib.sha256(payload).hexdigest()}  manifest.json\n",
        encoding="ascii",
    )

    result = verify_evidence_bundle(manifest_path)

    assert result["valid"] is False
    assert any("schema_version must be an integer" in error for error in result["errors"])


def test_verifier_rejects_malformed_command_even_with_valid_checksum(tmp_path: Path):
    root = _bundle(tmp_path)
    manifest = build_run_manifest(
        bundle_root=root,
        experiment_id="malformed-command",
        command=["python", "run.py"],
    )
    manifest["command"] = "--seed 123"
    manifest_path = write_run_manifest(manifest, root)
    payload = manifest_path.read_bytes()
    (root / "manifest.sha256").write_text(
        f"{hashlib.sha256(payload).hexdigest()}  manifest.json\n",
        encoding="ascii",
    )

    result = verify_evidence_bundle(manifest_path)

    assert result["valid"] is False
    assert any("command must be a non-empty list of strings" in error for error in result["errors"])
