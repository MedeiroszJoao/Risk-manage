from __future__ import annotations

from datetime import datetime, timezone
from importlib import metadata
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import platform
import re
import subprocess
import sys
from typing import Any, Mapping, Sequence


MANIFEST_SCHEMA = "riskmanage.evidence-manifest"
MANIFEST_SCHEMA_VERSION = 1
_SECRET_KEY = re.compile(
    r"(?:password|passwd|secret|token|api[_-]?key|authorization|credential)",
    re.IGNORECASE,
)
_SECRET_FLAG = re.compile(
    r"(?i)(--?[a-z0-9_-]*(?:password|passwd|secret|token|api[_-]?key|authorization|credential)[a-z0-9_-]*)(=.*)?$"
)
_CI_ENV_ALLOWLIST = (
    "GITHUB_ACTIONS",
    "GITHUB_RUN_ID",
    "GITHUB_RUN_ATTEMPT",
    "GITHUB_WORKFLOW",
    "GITHUB_JOB",
    "GITHUB_SHA",
    "GITHUB_REF",
    "GITHUB_EVENT_NAME",
    "GITHUB_PR_HEAD_SHA",
    "GITHUB_PR_BASE_SHA",
)


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def _json_safe(value: Any) -> Any:
    if value is None or isinstance(value, (str, int, float, bool)):
        return value
    if isinstance(value, Path):
        return value.name
    if isinstance(value, Mapping):
        return {str(key): _json_safe(item) for key, item in value.items()}
    if isinstance(value, (list, tuple, set)):
        return [_json_safe(item) for item in value]
    if hasattr(value, "item"):
        try:
            return _json_safe(value.item())
        except (TypeError, ValueError):
            pass
    return str(value)


def _redact(value: Any, key: str | None = None) -> Any:
    if key is not None and _SECRET_KEY.search(key):
        return "[REDACTED]"
    if isinstance(value, Mapping):
        return {
            str(child_key): _redact(child_value, str(child_key))
            for child_key, child_value in value.items()
        }
    if isinstance(value, (list, tuple)):
        return [_redact(item) for item in value]
    return _json_safe(value)


def _sanitize_command(command: Sequence[str]) -> list[str]:
    sanitized: list[str] = []
    redact_next = False
    for raw_arg in command:
        arg = str(raw_arg)
        if redact_next:
            sanitized.append("[REDACTED]")
            redact_next = False
            continue
        match = _SECRET_FLAG.match(arg)
        if match:
            flag = match.group(1)
            if "=" in arg:
                sanitized.append(f"{flag}=[REDACTED]")
            else:
                sanitized.append(flag)
                redact_next = True
            continue
        if "=" in arg:
            name, _ = arg.split("=", 1)
            if _SECRET_KEY.search(name):
                sanitized.append(f"{name}=[REDACTED]")
                continue
        sanitized.append(arg)
    return sanitized


def _safe_relative_path(raw_path: str) -> PurePosixPath:
    if not isinstance(raw_path, str) or not raw_path.strip():
        raise ValueError("artifact path must be a non-empty relative path")
    if "\\" in raw_path:
        raise ValueError("artifact paths must use POSIX separators")
    relative = PurePosixPath(raw_path)
    if relative.is_absolute() or any(part in {"", ".", ".."} for part in relative.parts):
        raise ValueError(f"unsafe artifact path: {raw_path!r}")
    if relative.as_posix() in {"manifest.json", "manifest.sha256"}:
        raise ValueError("manifest files cannot be listed as bundle artifacts")
    return relative


def _artifact_file(root: Path, raw_path: str) -> tuple[Path, str]:
    relative = _safe_relative_path(raw_path)
    candidate = root
    for part in relative.parts:
        candidate = candidate / part
        if candidate.is_symlink():
            raise ValueError(f"symlink artifacts are not permitted: {raw_path}")
    resolved = candidate.resolve(strict=True)
    if not resolved.is_relative_to(root.resolve()):
        raise ValueError(f"artifact escapes bundle root: {raw_path}")
    if not resolved.is_file():
        raise ValueError(f"artifact is not a regular file: {raw_path}")
    return resolved, relative.as_posix()


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _git_value(repo_root: Path, *args: str) -> str | None:
    try:
        result = subprocess.run(
            ["git", *args],
            cwd=repo_root,
            check=False,
            capture_output=True,
            text=True,
            timeout=3,
        )
    except (OSError, subprocess.TimeoutExpired):
        return None
    if result.returncode != 0:
        return None
    return result.stdout.strip()


def _runtime_environment() -> dict[str, Any]:
    installed: dict[str, str] = {}
    for distribution in metadata.distributions():
        name = distribution.metadata.get("Name")
        version = distribution.version
        if name:
            installed[name.lower().replace("_", "-")] = version
    return {
        "python_implementation": platform.python_implementation(),
        "python_version": platform.python_version(),
        "python_executable_basename": Path(sys.executable).name,
        "platform": platform.platform(),
        "system": platform.system(),
        "machine": platform.machine(),
        "packages": dict(sorted(installed.items())),
    }


def _artifact_entries(bundle_root: Path, artifacts: Sequence[Mapping[str, Any]] | None):
    if artifacts is None:
        discovered = []
        for path in sorted(bundle_root.rglob("*")):
            if path.is_symlink():
                raise ValueError(
                    f"symlink found in evidence bundle: {path.relative_to(bundle_root)}"
                )
            if path.is_file():
                rel = path.relative_to(bundle_root).as_posix()
                if rel in {"manifest.json", "manifest.sha256"}:
                    continue
                is_input = (
                    PurePosixPath(rel).parts[0] == "inputs"
                    or rel == "market_data_input.csv"
                )
                role = "input" if is_input else "output"
                discovered.append({"path": rel, "role": role})
        artifacts = discovered

    entries = []
    seen: set[str] = set()
    for item in artifacts:
        if not isinstance(item, Mapping):
            raise ValueError("each artifact entry must be a mapping")
        raw_path = item.get("path")
        role = item.get("role")
        if role not in {"input", "output"}:
            raise ValueError(f"artifact role must be 'input' or 'output': {role!r}")
        if not isinstance(raw_path, str):
            raise ValueError("artifact path must be a string")
        file_path, relative = _artifact_file(bundle_root, raw_path)
        if relative in seen:
            raise ValueError(f"duplicate artifact path: {relative}")
        seen.add(relative)
        entries.append(
            {
                "path": relative,
                "role": role,
                "size_bytes": file_path.stat().st_size,
                "sha256": _sha256(file_path),
            }
        )
    return sorted(entries, key=lambda entry: entry["path"])


def build_run_manifest(
    *,
    bundle_root: str | Path,
    experiment_id: str,
    command: Sequence[str],
    parameters: Mapping[str, Any] | None = None,
    seed: Mapping[str, Any] | None = None,
    artifacts: Sequence[Mapping[str, Any]] | None = None,
    data_provenance: Mapping[str, Any] | None = None,
    repo_root: str | Path | None = None,
    started_at_utc: str | None = None,
    completed_at_utc: str | None = None,
    ci_metadata: Mapping[str, Any] | None = None,
) -> dict[str, Any]:
    """Build a versioned, hash-linked manifest for files already in a bundle.

    Artifact paths are bundle-relative; absolute paths, traversal and symlinks fail closed.
    Hashes attest to captured bytes, not scientific correctness or empirical validity.
    """
    if not isinstance(experiment_id, str) or not experiment_id.strip():
        raise ValueError("experiment_id must be a non-empty string")
    if isinstance(command, (str, bytes)) or not command:
        raise ValueError("command must be a non-empty sequence of arguments")

    root = Path(bundle_root).expanduser().resolve()
    if not root.is_dir():
        raise NotADirectoryError(root)
    repository = Path(repo_root).expanduser().resolve() if repo_root else Path.cwd().resolve()
    commit = _git_value(repository, "rev-parse", "HEAD")
    dirty_result = _git_value(repository, "status", "--porcelain", "--untracked-files=all")
    dirty_state = "unavailable" if dirty_result is None else ("dirty" if dirty_result else "clean")
    uncommitted_paths = (
        [line[3:] for line in dirty_result.splitlines() if len(line) >= 4]
        if dirty_result is not None
        else None
    )

    ci_values = {
        key: os.environ[key]
        for key in _CI_ENV_ALLOWLIST
        if os.environ.get(key)
    }
    if ci_metadata:
        ci_values.update(_redact(ci_metadata))

    return {
        "schema": MANIFEST_SCHEMA,
        "schema_version": MANIFEST_SCHEMA_VERSION,
        "experiment_id": experiment_id,
        "created_at_utc": _utc_now(),
        "started_at_utc": started_at_utc,
        "completed_at_utc": completed_at_utc,
        "reproducibility_claim": "numerical_or_statistical_as_declared_by_experiment",
        "code": {
            "git_commit": commit,
            "working_tree_state": dirty_state,
            "uncommitted_paths": uncommitted_paths,
        },
        "command": _sanitize_command(command),
        "parameters": _redact(parameters or {}),
        "rng": _redact(seed) if seed is not None else None,
        "environment": _runtime_environment(),
        "data_provenance": _redact(data_provenance or {}),
        "ci": ci_values,
        "artifacts": _artifact_entries(root, artifacts),
        "integrity": {
            "hash_algorithm": "sha256",
            "manifest_checksum_file": "manifest.sha256",
            "artifact_paths_are_bundle_relative": True,
        },
    }


def write_run_manifest(
    manifest: Mapping[str, Any],
    bundle_root: str | Path,
    filename: str = "manifest.json",
) -> Path:
    """Write canonical JSON and a detached SHA-256 checksum for the manifest."""
    root = Path(bundle_root).expanduser().resolve()
    if not root.is_dir():
        raise NotADirectoryError(root)
    if filename != "manifest.json":
        raise ValueError("the manifest filename must be manifest.json at the bundle root")
    if manifest.get("schema") != MANIFEST_SCHEMA:
        raise ValueError("unsupported evidence manifest schema")
    payload = (
        json.dumps(_json_safe(manifest), indent=2, sort_keys=True, allow_nan=False) + "\n"
    ).encode()
    destination = root / "manifest.json"
    temporary = root / "manifest.json.tmp"
    temporary.write_bytes(payload)
    temporary.replace(destination)
    digest = hashlib.sha256(payload).hexdigest()
    (root / "manifest.sha256").write_text(
        f"{digest}  {destination.name}\n",
        encoding="ascii",
    )
    return destination


def verify_evidence_bundle(manifest_path: str | Path) -> dict[str, Any]:
    """Verify manifest checksum and every declared bundle artifact."""
    path = Path(manifest_path).expanduser().resolve()
    errors: list[str] = []
    verified_files = 0
    try:
        payload = path.read_bytes()
        manifest = json.loads(payload)
    except (OSError, json.JSONDecodeError) as exc:
        return {
            "valid": False,
            "verified_files": 0,
            "errors": [f"cannot read manifest: {exc}"],
            "manifest_path": path.name,
        }

    if manifest.get("schema") != MANIFEST_SCHEMA:
        errors.append("unsupported or missing manifest schema")
    if manifest.get("schema_version") != MANIFEST_SCHEMA_VERSION:
        errors.append("unsupported or missing manifest schema version")

    checksum_path = path.with_name(path.stem + ".sha256")
    try:
        checksum_line = checksum_path.read_text(encoding="ascii").strip()
        expected_digest, separator, named_file = checksum_line.partition("  ")
        actual_digest = hashlib.sha256(payload).hexdigest()
        if not separator or named_file != path.name or expected_digest != actual_digest:
            errors.append("manifest SHA-256 checksum mismatch")
    except OSError:
        errors.append("missing manifest SHA-256 checksum file")

    root = path.parent.resolve()
    seen: set[str] = set()
    entries = manifest.get("artifacts")
    if not isinstance(entries, list):
        entries = []
        errors.append("manifest artifacts must be a list")

    for entry in entries:
        if not isinstance(entry, Mapping):
            errors.append("invalid artifact entry")
            continue
        raw_path = entry.get("path")
        try:
            if not isinstance(raw_path, str):
                raise ValueError("artifact path must be a string")
            file_path, relative = _artifact_file(root, raw_path)
            if relative in seen:
                raise ValueError(f"duplicate artifact path: {relative}")
            seen.add(relative)
        except (ValueError, FileNotFoundError, OSError) as exc:
            errors.append(str(exc))
            continue

        if file_path.stat().st_size != entry.get("size_bytes"):
            errors.append(f"size mismatch: {relative}")
            continue
        if _sha256(file_path) != entry.get("sha256"):
            errors.append(f"hash mismatch: {relative}")
            continue
        verified_files += 1

    for candidate in sorted(root.rglob("*")):
        relative = candidate.relative_to(root).as_posix()
        if candidate.is_symlink():
            errors.append(f"symlink found in evidence bundle: {relative}")
            continue
        if not candidate.is_file() or relative in {"manifest.json", "manifest.sha256"}:
            continue
        if relative not in seen:
            errors.append(f"undeclared artifact: {relative}")

    return {
        "valid": not errors,
        "verified_files": verified_files,
        "errors": errors,
        "manifest_path": path.name,
        "experiment_id": manifest.get("experiment_id"),
        "schema_version": manifest.get("schema_version"),
    }
