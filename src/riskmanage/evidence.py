from __future__ import annotations

from datetime import datetime, timezone
from importlib import metadata
import hashlib
import json
import math
import os
from pathlib import Path, PurePosixPath
import platform
import re
import subprocess
import sys
import tempfile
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


def _canonical_json_key(value: Any) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)


def _json_safe(value: Any) -> Any:
    """Convert supported values to deterministic JSON primitives.

    Sets are sorted by their canonical JSON representation; mappings that would
    collide after stringifying keys fail rather than silently overwriting data.
    NumPy-like arrays/scalars are converted through tolist()/item().
    """
    if value is None or isinstance(value, (str, bool, int)):
        return value
    if isinstance(value, float):
        if not math.isfinite(value):
            raise ValueError("manifest values must not contain NaN or infinity")
        return value
    if isinstance(value, Path):
        return value.name
    if isinstance(value, Mapping):
        converted: dict[str, Any] = {}
        for key, item in value.items():
            string_key = str(key)
            if string_key in converted:
                raise ValueError(
                    f"manifest mapping has keys that collide after string conversion: {string_key!r}"
                )
            converted[string_key] = _json_safe(item)
        return converted
    if isinstance(value, (list, tuple)):
        return [_json_safe(item) for item in value]
    if isinstance(value, (set, frozenset)):
        converted = [_json_safe(item) for item in value]
        return sorted(converted, key=_canonical_json_key)
    if hasattr(value, "tolist"):
        try:
            return _json_safe(value.tolist())
        except (TypeError, ValueError):
            pass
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
        redacted: dict[str, Any] = {}
        for child_key, child_value in value.items():
            string_key = str(child_key)
            if string_key in redacted:
                raise ValueError(
                    f"manifest mapping has keys that collide after string conversion: {string_key!r}"
                )
            redacted[string_key] = _redact(child_value, string_key)
        return redacted
    if isinstance(value, (list, tuple)):
        return [_redact(item) for item in value]
    if isinstance(value, (set, frozenset)):
        items = [_redact(item) for item in value]
        return sorted(items, key=_canonical_json_key)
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


def _git_worktree_paths(repo_root: Path) -> list[str] | None:
    """Return changed paths from NUL-delimited porcelain output.

    NUL delimiters preserve unusual filenames; rename/copy records contain both
    destination and source paths and both are retained in the provenance record.
    """
    try:
        result = subprocess.run(
            ["git", "status", "--porcelain=v1", "-z", "--untracked-files=all"],
            cwd=repo_root,
            check=False,
            capture_output=True,
            text=False,
            timeout=3,
        )
    except (OSError, subprocess.TimeoutExpired):
        return None
    if result.returncode != 0:
        return None

    records = result.stdout.split(b"\0")
    paths: set[str] = set()
    index = 0
    while index < len(records):
        record = records[index]
        index += 1
        if not record:
            continue
        if len(record) < 4:
            paths.add(os.fsdecode(record))
            continue
        status = record[:2].decode("ascii", errors="replace")
        paths.add(os.fsdecode(record[3:]))
        if "R" in status or "C" in status:
            if index < len(records) and records[index]:
                paths.add(os.fsdecode(records[index]))
                index += 1
    return sorted(paths)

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
    uncommitted_paths = _git_worktree_paths(repository)
    dirty_state = (
        "unavailable"
        if uncommitted_paths is None
        else ("dirty" if uncommitted_paths else "clean")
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


def _atomic_write(path: Path, payload: bytes) -> None:
    """Atomically replace one file using a uniquely created sibling temporary file."""
    descriptor, temporary_name = tempfile.mkstemp(
        prefix=f".{path.name}.", suffix=".tmp", dir=path.parent
    )
    temporary = Path(temporary_name)
    try:
        with os.fdopen(descriptor, "wb") as handle:
            handle.write(payload)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, path)
    finally:
        try:
            temporary.unlink()
        except FileNotFoundError:
            pass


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
    if manifest.get("schema_version") != MANIFEST_SCHEMA_VERSION:
        raise ValueError("unsupported evidence manifest schema version")
    payload = (
        json.dumps(_json_safe(manifest), indent=2, sort_keys=True, allow_nan=False) + "\n"
    ).encode("utf-8")
    destination = root / "manifest.json"
    digest = hashlib.sha256(payload).hexdigest()
    checksum_payload = f"{digest}  {destination.name}\n".encode("ascii")

    # Each replacement is atomic. A process interruption between the two
    # replacements yields a verifier-detectable mismatch, never a false pass.
    _atomic_write(destination, payload)
    _atomic_write(root / "manifest.sha256", checksum_payload)
    return destination

def verify_evidence_bundle(manifest_path: str | Path) -> dict[str, Any]:
    """Fail-closed verification of manifest structure, checksum and closed bundle."""
    raw_path = Path(manifest_path).expanduser()
    errors: list[str] = []
    verified_files = 0

    if raw_path.name != "manifest.json":
        return {
            "valid": False,
            "verified_files": 0,
            "errors": ["manifest file must be named manifest.json at the bundle root"],
            "manifest_path": raw_path.name,
        }
    if raw_path.is_symlink():
        return {
            "valid": False,
            "verified_files": 0,
            "errors": ["manifest file must not be a symlink"],
            "manifest_path": raw_path.name,
        }
    try:
        path = raw_path.resolve(strict=True)
        if not path.is_file():
            raise ValueError("manifest path is not a regular file")
        payload = path.read_bytes()
        manifest = json.loads(payload)
    except (OSError, ValueError, json.JSONDecodeError, RuntimeError) as exc:
        return {
            "valid": False,
            "verified_files": 0,
            "errors": [f"cannot read manifest: {exc}"],
            "manifest_path": raw_path.name,
        }

    if not isinstance(manifest, Mapping):
        return {
            "valid": False,
            "verified_files": 0,
            "errors": ["manifest root must be a JSON object"],
            "manifest_path": path.name,
        }

    required_top_level = {
        "schema",
        "schema_version",
        "experiment_id",
        "created_at_utc",
        "started_at_utc",
        "completed_at_utc",
        "reproducibility_claim",
        "code",
        "command",
        "parameters",
        "rng",
        "environment",
        "data_provenance",
        "ci",
        "artifacts",
        "integrity",
    }
    missing_top_level = sorted(required_top_level - set(manifest))
    if missing_top_level:
        errors.append(f"manifest is missing required fields: {missing_top_level}")
    if manifest.get("schema") != MANIFEST_SCHEMA:
        errors.append("unsupported or missing manifest schema")
    schema_version = manifest.get("schema_version")
    if isinstance(schema_version, bool) or not isinstance(schema_version, int):
        errors.append("manifest schema_version must be an integer")
    elif schema_version != MANIFEST_SCHEMA_VERSION:
        errors.append("unsupported or missing manifest schema version")
    if not isinstance(manifest.get("experiment_id"), str) or not manifest["experiment_id"].strip():
        errors.append("manifest experiment_id must be a non-empty string")

    created_at = manifest.get("created_at_utc")
    if not isinstance(created_at, str):
        errors.append("manifest created_at_utc must be an ISO-8601 timestamp")
    else:
        try:
            parsed_created_at = datetime.fromisoformat(created_at.replace("Z", "+00:00"))
            if parsed_created_at.tzinfo is None or parsed_created_at.utcoffset() != timezone.utc.utcoffset(parsed_created_at):
                errors.append("manifest created_at_utc must include a UTC timezone")
        except ValueError:
            errors.append("manifest created_at_utc must be a valid ISO-8601 timestamp")

    command = manifest.get("command")
    if not isinstance(command, list) or not command or any(
        not isinstance(argument, str) for argument in command
    ):
        errors.append("manifest command must be a non-empty list of strings")
    for field in ("parameters", "environment", "data_provenance", "ci", "code"):
        if not isinstance(manifest.get(field), Mapping):
            errors.append(f"manifest {field} metadata must be an object")
    rng = manifest.get("rng")
    if rng is not None and not isinstance(rng, Mapping):
        errors.append("manifest rng metadata must be an object or null")

    code = manifest.get("code")
    if isinstance(code, Mapping):
        dirty_state = code.get("working_tree_state")
        if dirty_state not in {"clean", "dirty", "unavailable"}:
            errors.append("manifest working_tree_state must be clean, dirty or unavailable")
        uncommitted_paths = code.get("uncommitted_paths")
        if uncommitted_paths is not None and (
            not isinstance(uncommitted_paths, list)
            or any(not isinstance(item, str) for item in uncommitted_paths)
        ):
            errors.append("manifest uncommitted_paths must be a list of strings or null")
        if dirty_state == "clean" and uncommitted_paths != []:
            errors.append("clean working tree must have an empty uncommitted_paths list")
        if dirty_state == "dirty" and not uncommitted_paths:
            errors.append("dirty working tree must identify at least one uncommitted path")
        commit = code.get("git_commit")
        if commit is not None and (
            not isinstance(commit, str) or not re.fullmatch(r"[0-9a-f]{40}", commit)
        ):
            errors.append("manifest git_commit must be a 40-character lowercase hexadecimal SHA or null")

    environment = manifest.get("environment")
    if isinstance(environment, Mapping) and not isinstance(environment.get("packages"), Mapping):
        errors.append("manifest environment.packages must be an object")

    integrity = manifest.get("integrity")
    if not isinstance(integrity, Mapping):
        errors.append("manifest integrity metadata must be an object")
    else:
        if integrity.get("hash_algorithm") != "sha256":
            errors.append("manifest hash_algorithm must be sha256")
        if integrity.get("manifest_checksum_file") != "manifest.sha256":
            errors.append("manifest checksum filename must be manifest.sha256")

    checksum_path = path.with_name("manifest.sha256")
    if checksum_path.is_symlink():
        errors.append("manifest checksum file must not be a symlink")
    else:
        try:
            checksum_line = checksum_path.read_text(encoding="ascii").strip()
            expected_digest, separator, named_file = checksum_line.partition("  ")
            actual_digest = hashlib.sha256(payload).hexdigest()
            if (
                not separator
                or not re.fullmatch(r"[0-9a-f]{64}", expected_digest)
                or named_file != path.name
                or expected_digest != actual_digest
            ):
                errors.append("manifest SHA-256 checksum mismatch")
        except (OSError, UnicodeError) as exc:
            errors.append(f"missing or unreadable manifest SHA-256 checksum file: {exc}")

    root = path.parent
    seen: set[str] = set()
    entries = manifest.get("artifacts")
    if not isinstance(entries, list):
        entries = []
        errors.append("manifest artifacts must be a list")

    for index, entry in enumerate(entries):
        if not isinstance(entry, Mapping):
            errors.append(f"invalid artifact entry at index {index}")
            continue
        raw_artifact_path = entry.get("path")
        role = entry.get("role")
        size_bytes = entry.get("size_bytes")
        digest = entry.get("sha256")
        if role not in {"input", "output"}:
            errors.append(f"invalid artifact role at index {index}")
            continue
        if (
            isinstance(size_bytes, bool)
            or not isinstance(size_bytes, int)
            or size_bytes < 0
        ):
            errors.append(f"invalid artifact size at index {index}")
            continue
        if not isinstance(digest, str) or not re.fullmatch(r"[0-9a-f]{64}", digest):
            errors.append(f"invalid artifact SHA-256 at index {index}")
            continue
        try:
            if not isinstance(raw_artifact_path, str):
                raise ValueError("artifact path must be a string")
            file_path, relative = _artifact_file(root, raw_artifact_path)
            if relative in seen:
                raise ValueError(f"duplicate artifact path: {relative}")
            seen.add(relative)
            actual_size = file_path.stat().st_size
            if actual_size != size_bytes:
                errors.append(f"size mismatch: {relative}")
                continue
            if _sha256(file_path) != digest:
                errors.append(f"hash mismatch: {relative}")
                continue
            verified_files += 1
        except (ValueError, FileNotFoundError, OSError, RuntimeError) as exc:
            errors.append(str(exc))
            continue

    try:
        for candidate in sorted(root.rglob("*")):
            relative = candidate.relative_to(root).as_posix()
            if candidate.is_symlink():
                errors.append(f"symlink found in evidence bundle: {relative}")
                continue
            if not candidate.is_file() or relative in {"manifest.json", "manifest.sha256"}:
                continue
            if relative not in seen:
                errors.append(f"undeclared artifact: {relative}")
    except OSError as exc:
        errors.append(f"cannot enumerate evidence bundle: {exc}")

    return {
        "valid": not errors,
        "verified_files": verified_files,
        "errors": errors,
        "manifest_path": path.name,
        "experiment_id": manifest.get("experiment_id"),
        "schema_version": manifest.get("schema_version"),
    }

