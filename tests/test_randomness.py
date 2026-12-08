from __future__ import annotations

import numpy as np
import pytest

from riskmanage.randomness import create_rng, seed_manifest_metadata, spawn_rngs


def test_same_seed_and_bit_generator_reproduce_sequence():
    first, first_meta = create_rng(20261208, bit_generator="PCG64")
    second, second_meta = create_rng(20261208, bit_generator="PCG64")

    np.testing.assert_array_equal(first.standard_normal(32), second.standard_normal(32))
    assert first_meta == second_meta
    assert first_meta["bit_generator"] == "PCG64"


def test_spawned_streams_are_distinct_and_reproducible_by_spawn_key():
    streams_a, metadata_a = spawn_rngs(12345, n_streams=4, bit_generator="PCG64")
    streams_b, metadata_b = spawn_rngs(12345, n_streams=4, bit_generator="PCG64")

    assert metadata_a == metadata_b
    assert [item["spawn_key"] for item in metadata_a["streams"]] == [[0], [1], [2], [3]]
    draws_a = [rng.integers(0, 2**31, size=64) for rng in streams_a]
    draws_b = [rng.integers(0, 2**31, size=64) for rng in streams_b]
    for left, right in zip(draws_a, draws_b, strict=True):
        np.testing.assert_array_equal(left, right)
    assert len({tuple(values[:8]) for values in draws_a}) == 4


def test_spawned_streams_reject_nonpositive_count():
    with pytest.raises(ValueError, match="positive"):
        spawn_rngs(1, n_streams=0)


def test_unknown_bit_generator_is_rejected():
    with pytest.raises(ValueError, match="Unsupported"):
        create_rng(1, bit_generator="UnknownGenerator")


def test_seed_manifest_metadata_records_complete_seed_sequence_lineage():
    seed = 20261124
    metadata = seed_manifest_metadata(seed, bit_generator="PCG64")

    assert metadata["seed"] == seed
    assert metadata["seed_entropy"] == seed
    assert metadata["bit_generator"] == "PCG64"
    assert metadata["spawn_key"] == []
    assert metadata["pool_size"] == 4
    assert metadata["numpy_version"] == np.__version__


def test_synthetic_market_fixture_exports_its_rng_provenance():
    from riskmanage.fixtures import build_synthetic_market_data

    frame = build_synthetic_market_data(n=300, seed=20261124)

    assert frame.attrs["rng_provenance"] == {
        key: value
        for key, value in seed_manifest_metadata(20261124).items()
        if key != "seed"
    }
