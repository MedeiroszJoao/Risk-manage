from __future__ import annotations

from collections.abc import Sequence
from typing import Any

import numpy as np


_BIT_GENERATORS = {
    "PCG64": np.random.PCG64,
    "PCG64DXSM": np.random.PCG64DXSM,
    "Philox": np.random.Philox,
    "SFC64": np.random.SFC64,
    "MT19937": np.random.MT19937,
}


def _entropy_value(value: Any) -> int | list[int]:
    if isinstance(value, (int, np.integer)):
        return int(value)
    return [int(item) for item in value]


def _bit_generator(name: str):
    try:
        return _BIT_GENERATORS[name]
    except KeyError as exc:
        supported = ", ".join(sorted(_BIT_GENERATORS))
        raise ValueError(f"Unsupported BitGenerator {name!r}; choose one of: {supported}") from exc


def _seed_metadata(seed_sequence: np.random.SeedSequence, bit_generator: str) -> dict[str, Any]:
    return {
        "bit_generator": bit_generator,
        "seed_entropy": _entropy_value(seed_sequence.entropy),
        "spawn_key": [int(item) for item in seed_sequence.spawn_key],
        "pool_size": int(seed_sequence.pool_size),
        "numpy_version": np.__version__,
    }


def create_rng(
    seed: int | Sequence[int],
    *,
    bit_generator: str = "PCG64",
) -> tuple[np.random.Generator, dict[str, Any]]:
    """Create a local Generator and machine-readable seed lineage.

    NumPy distribution sampling and stream compatibility are not promised
    to be invariant across all future library releases; record this version.
    """
    generator_type = _bit_generator(bit_generator)
    sequence = np.random.SeedSequence(seed)
    generator = np.random.Generator(generator_type(sequence))
    return generator, _seed_metadata(sequence, bit_generator)


def seed_manifest_metadata(
    seed: int | Sequence[int],
    *,
    bit_generator: str = "PCG64",
) -> dict[str, Any]:
    """Return complete root-seed lineage for an experiment evidence manifest."""
    _, metadata = create_rng(seed, bit_generator=bit_generator)
    return {"seed": _entropy_value(seed), **metadata}


def spawn_rngs(
    seed: int | Sequence[int],
    *,
    n_streams: int,
    bit_generator: str = "PCG64",
) -> tuple[list[np.random.Generator], dict[str, Any]]:
    """Create deterministic child streams for independent parallel replications."""
    if isinstance(n_streams, bool) or not isinstance(n_streams, int) or n_streams <= 0:
        raise ValueError("n_streams must be a positive integer")
    generator_type = _bit_generator(bit_generator)
    parent = np.random.SeedSequence(seed)
    children = parent.spawn(n_streams)
    generators = [np.random.Generator(generator_type(child)) for child in children]
    metadata = _seed_metadata(parent, bit_generator)
    metadata["n_streams"] = n_streams
    metadata["streams"] = [
        {"stream_id": index, "spawn_key": [int(item) for item in child.spawn_key]}
        for index, child in enumerate(children)
    ]
    return generators, metadata
