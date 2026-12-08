from __future__ import annotations

import os
from pathlib import Path, PurePosixPath
import shutil
import tempfile
from typing import Any, Mapping, Sequence

from .evidence import (
    _safe_relative_path,
    build_run_manifest,
    verify_evidence_bundle,
    write_run_manifest,
)


def _regular_source_file(raw_path: str | Path) -> Path:
    """Resolve a source file while rejecting symlinks in every path component."""
    source = Path(raw_path).expanduser()
    if not source.is_absolute():
        source = Path.cwd() / source

    # Walk the lexical path before resolving it. This also catches a symlink
    # component that would otherwise disappear if a later ".." were collapsed.
    probe = Path(source.anchor)
    for part in source.parts[1:]:
        if part == "..":
            probe = probe.parent
            continue
        if part in {"", "."}:
            continue
        probe = probe / part
        if probe.is_symlink():
            raise ValueError(f"artifact source path contains a symlink: {source}")

    resolved = source.resolve(strict=True)
    if not resolved.is_file():
        raise ValueError(f"artifact source is not a regular file: {source}")
    return resolved


def _bundle_destination(raw_path: str | Path) -> tuple[Path, Path]:
    """Return (final_path, resolved_parent), requiring a new bundle directory."""
    destination = Path(raw_path).expanduser()
    if not destination.is_absolute():
        destination = Path.cwd() / destination
    destination = Path(os.path.abspath(destination))
    if destination.name in {"", ".", ".."}:
        raise ValueError("bundle_root must name a new directory")

    destination.parent.mkdir(parents=True, exist_ok=True)
    parent = destination.parent.resolve(strict=True)
    final = parent / destination.name
    if final.is_symlink() or final.exists():
        raise FileExistsError(f"evidence bundle destination already exists: {final}")
    return final, parent


def _validate_destinations(
    artifact_sources: Mapping[str, str | Path],
    artifact_roles: Mapping[str, str] | None,
) -> tuple[list[tuple[str, PurePosixPath, Path, str]], list[dict[str, str]]]:
    if not isinstance(artifact_sources, Mapping) or not artifact_sources:
        raise ValueError("artifact_sources must be a non-empty mapping")

    if artifact_roles is None:
        role_map: Mapping[str, str] = {}
    elif not isinstance(artifact_roles, Mapping):
        raise ValueError("artifact_roles must be a mapping when supplied")
    else:
        role_map = artifact_roles
    unknown_roles = sorted(set(role_map) - set(artifact_sources))
    if unknown_roles:
        raise ValueError(f"artifact_roles contains unknown destinations: {unknown_roles}")

    entries: list[tuple[str, PurePosixPath, Path, str]] = []
    seen: dict[str, PurePosixPath] = {}
    for raw_destination, raw_source in artifact_sources.items():
        if not isinstance(raw_destination, str):
            raise ValueError("artifact destination paths must be strings")
        relative = _safe_relative_path(raw_destination)
        normalized = relative.as_posix()
        if normalized in seen:
            raise ValueError(f"duplicate artifact destination: {normalized}")
        seen[normalized] = relative

        role = role_map.get(raw_destination, "output")
        if role not in {"input", "output"}:
            raise ValueError(
                f"artifact role for {raw_destination!r} must be 'input' or 'output'"
            )
        source = _regular_source_file(raw_source)
        entries.append((raw_destination, relative, source, role))

    destinations = [relative for _, relative, _, _ in entries]
    for index, current in enumerate(destinations):
        for other in destinations[index + 1 :]:
            if current in other.parents or other in current.parents:
                raise ValueError(
                    "artifact destinations cannot contain another artifact path: "
                    f"{current.as_posix()} and {other.as_posix()}"
                )

    entries.sort(key=lambda item: item[1].as_posix())
    declarations = [
        {"path": relative.as_posix(), "role": role}
        for _, relative, _, role in entries
    ]
    return entries, declarations


def create_experiment_bundle(
    *,
    bundle_root: str | Path,
    experiment_id: str,
    command: Sequence[str],
    parameters: Mapping[str, Any],
    seed: Mapping[str, Any] | None,
    artifact_sources: Mapping[str, str | Path],
    artifact_roles: Mapping[str, str] | None = None,
    data_provenance: Mapping[str, Any] | None = None,
    repo_root: str | Path | None = None,
    started_at_utc: str | None = None,
    completed_at_utc: str | None = None,
    ci_metadata: Mapping[str, Any] | None = None,
) -> Path:
    """Publish a closed evidence bundle without changing source artifacts.

    Every source and destination is validated before copying. Files are staged
    in a temporary sibling directory, hashed by the existing manifest builder,
    verified by the existing verifier, and only then atomically renamed to the
    requested final directory. A failure leaves no partial final bundle.
    """
    final, parent = _bundle_destination(bundle_root)
    entries, declarations = _validate_destinations(artifact_sources, artifact_roles)

    staging = Path(
        tempfile.mkdtemp(prefix=f".{final.name}.staging-", dir=parent)
    )
    try:
        for _, relative, source, _ in entries:
            destination = staging.joinpath(*relative.parts)
            destination.parent.mkdir(parents=True, exist_ok=True)
            # Recheck immediately before opening to reduce the source-symlink
            # replacement window after initial validation.
            current_source = _regular_source_file(source)
            if current_source != source:
                raise ValueError(f"artifact source path changed during staging: {source}")
            shutil.copyfile(current_source, destination)

        manifest = build_run_manifest(
            bundle_root=staging,
            experiment_id=experiment_id,
            command=command,
            parameters=parameters,
            seed=seed,
            artifacts=declarations,
            data_provenance=data_provenance,
            repo_root=repo_root,
            started_at_utc=started_at_utc,
            completed_at_utc=completed_at_utc,
            ci_metadata=ci_metadata,
        )
        manifest_path = write_run_manifest(manifest, staging)
        verification = verify_evidence_bundle(manifest_path)
        if not verification["valid"]:
            raise RuntimeError(
                "staged evidence bundle failed verification: "
                + "; ".join(verification["errors"])
            )

        # The staging directory is a sibling of final, so rename stays on one
        # filesystem and publishes the complete verified bundle atomically.
        if final.exists() or final.is_symlink():
            raise FileExistsError(f"evidence bundle destination already exists: {final}")
        os.rename(staging, final)
        return final / "manifest.json"
    except Exception:
        shutil.rmtree(staging, ignore_errors=True)
        raise
