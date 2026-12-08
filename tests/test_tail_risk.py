import numpy as np
import pandas as pd
import pytest
from scipy.stats import genpareto

from riskmanage.tail_risk import fit_pot_gpd_tail_risk


def test_pot_gpd_recovers_finite_mean_tail_and_reports_bootstrap_intervals():
    rng = np.random.default_rng(321)
    losses = genpareto.rvs(
        c=0.20, loc=0.0, scale=1.0, size=30_000, random_state=rng
    )
    result = fit_pot_gpd_tail_risk(
        losses,
        confidence_levels=(0.975, 0.99),
        threshold_quantiles=(0.80, 0.85, 0.90),
        min_exceedances=100,
        n_bootstrap=30,
        n_full_sample_bootstrap=15,
        seed=99,
    )
    assert len(result["threshold_fits"]) == 3
    stability = result["threshold_stability"]
    assert stability["automatic_threshold_selection"] is False
    assert stability["shape"]["successful_threshold_fits"] == 3
    assert stability["shape"]["range"] < 0.10
    assert stability["confidence_level_metrics"]["0.975"]["expected_shortfall"][
        "successful_threshold_fits"
    ] == 3
    for fit in result["threshold_fits"]:
        assert fit["status"] == "fitted"
        assert abs(fit["fit"]["shape"] - 0.20) < 0.10
        assert fit["fit"]["scale"] > 0.0
        full_bootstrap = fit["full_sample_iid_bootstrap"]
        assert full_bootstrap["threshold_reselected_each_replicate"] is True
        threshold_interval = full_bootstrap["threshold_value_interval"][
            "percentile_95_interval"
        ]
        assert threshold_interval[0] <= threshold_interval[1]
        for alpha in ("0.975", "0.99"):
            estimate = fit["confidence_levels"][alpha]
            assert estimate["status"] == "estimated"
            assert estimate["expected_shortfall"] > estimate["var"]
            interval = fit["conditional_exceedance_bootstrap"][
                "conditional_percentile_intervals"
            ][alpha]["var"]
            assert interval["percentile_95_interval"][0] <= interval["percentile_95_interval"][1]


def test_pot_gpd_flags_infinite_expected_shortfall_for_shape_above_one():
    rng = np.random.default_rng(552)
    losses = genpareto.rvs(
        c=1.15, loc=0.0, scale=1.0, size=20_000, random_state=rng
    )
    result = fit_pot_gpd_tail_risk(
        losses,
        confidence_levels=(0.975,),
        threshold_quantiles=(0.90,),
        min_exceedances=50,
        n_bootstrap=0,
        n_full_sample_bootstrap=0,
    )
    fit = result["threshold_fits"][0]
    assert fit["status"] == "fitted"
    assert fit["fit"]["shape"] >= 1.0
    assert fit["confidence_levels"]["0.975"]["expected_shortfall"] is None
    assert any("infinite" in warning for warning in fit["warnings"])


def test_pot_gpd_does_not_fit_below_minimum_exceedance_count():
    rng = np.random.default_rng(22)
    losses = rng.standard_normal(1_000)
    result = fit_pot_gpd_tail_risk(
        losses,
        confidence_levels=(0.99,),
        threshold_quantiles=(0.98,),
        min_exceedances=50,
        n_bootstrap=0,
        n_full_sample_bootstrap=0,
    )
    fit = result["threshold_fits"][0]
    assert fit["status"] == "not_fitted"
    assert fit["exceedance_count"] < 50


def test_pot_gpd_rejects_bad_thresholds_and_confidence_levels():
    losses = np.random.default_rng(2).standard_normal(1_000)
    with pytest.raises(ValueError, match="exceed"):
        fit_pot_gpd_tail_risk(losses, confidence_levels=(0.95,), threshold_quantiles=(0.95,))
    with pytest.raises(ValueError, match="unique"):
        fit_pot_gpd_tail_risk(losses, confidence_levels=(0.99,), threshold_quantiles=(0.90, 0.90))



def test_pot_gpd_bootstrap_is_reproducible_for_fixed_seed():
    rng = np.random.default_rng(932)
    losses = genpareto.rvs(
        c=0.15, loc=0.0, scale=1.2, size=8_000, random_state=rng
    )
    kwargs = dict(
        confidence_levels=(0.975,),
        threshold_quantiles=(0.90,),
        min_exceedances=50,
        n_bootstrap=20,
        n_full_sample_bootstrap=12,
        seed=81,
    )
    first = fit_pot_gpd_tail_risk(losses, **kwargs)
    second = fit_pot_gpd_tail_risk(losses, **kwargs)
    first_fit = first["threshold_fits"][0]
    second_fit = second["threshold_fits"][0]
    assert first_fit["fit"] == second_fit["fit"]
    assert first_fit["conditional_exceedance_bootstrap"] == second_fit[
        "conditional_exceedance_bootstrap"
    ]
    assert first_fit["full_sample_iid_bootstrap"] == second_fit[
        "full_sample_iid_bootstrap"
    ]


def test_pot_gpd_reports_empirical_tail_and_no_extrapolation_p_value():
    losses = np.random.default_rng(71).standard_t(df=5, size=5_000)
    result = fit_pot_gpd_tail_risk(
        losses,
        confidence_levels=(0.975,),
        threshold_quantiles=(0.90, 0.95),
        min_exceedances=20,
        n_bootstrap=0,
        n_full_sample_bootstrap=0,
    )
    assert result["empirical_var_es"]["0.975"]["status"] == "estimated"
    for fit in result["threshold_fits"]:
        if fit["status"] == "fitted":
            assert "ks_uniform_distance_descriptive" in fit["fit"]
            assert "p_value" not in fit["fit"]
            assert fit["exceedance_count"] >= 20


@pytest.mark.parametrize("losses", [["1", "2", "3"] * 20, [True, False] * 25])
def test_pot_gpd_rejects_string_and_boolean_loss_coercion(losses):
    with pytest.raises(ValueError, match="numeric vector"):
        fit_pot_gpd_tail_risk(losses, n_bootstrap=0, n_full_sample_bootstrap=0)


@pytest.mark.parametrize("kwargs", [
    {"confidence_levels": ("0.99",)},
    {"confidence_levels": (True,)},
    {"threshold_quantiles": ("0.90",)},
    {"threshold_quantiles": (False,)},
    {"min_exceedances": 5.5},
    {"n_bootstrap": 2.5},
    {"n_full_sample_bootstrap": True},
    {"seed": False},
])
def test_pot_gpd_rejects_implicit_scalar_coercion(kwargs):
    losses = np.random.default_rng(901).standard_normal(500)
    with pytest.raises(ValueError):
        options = {"n_bootstrap": 0, "n_full_sample_bootstrap": 0}
        options.update(kwargs)
        fit_pot_gpd_tail_risk(losses, **options)


def test_pot_gpd_rejects_boolean_mixed_with_float_before_numpy_promotion():
    losses = [True, *np.linspace(0.1, 10.0, 99)]
    with pytest.raises(ValueError, match="boolean"):
        fit_pot_gpd_tail_risk(
            losses, n_bootstrap=0, n_full_sample_bootstrap=0
        )


def test_stationary_bootstrap_indices_are_reproducible_and_in_range():
    from riskmanage.tail_risk import _stationary_bootstrap_indices

    first = _stationary_bootstrap_indices(
        2_000, 8.0, np.random.default_rng(113)
    )
    second = _stationary_bootstrap_indices(
        2_000, 8.0, np.random.default_rng(113)
    )

    assert first.shape == (2_000,)
    assert first.dtype.kind in "iu"
    assert np.all((0 <= first) & (first < 2_000))
    assert np.array_equal(first, second)


def test_stationary_bootstrap_has_geometric_block_continuation_rate():
    from riskmanage.tail_risk import _stationary_bootstrap_indices

    sample_size = 30_000
    mean_block_length = 8.0
    indices = _stationary_bootstrap_indices(
        sample_size,
        mean_block_length,
        np.random.default_rng(114),
    )
    observed_continuation = np.mean(
        indices[1:] == (indices[:-1] + 1) % sample_size
    )
    expected_continuation = (
        1.0 - 1.0 / mean_block_length
        + 1.0 / (mean_block_length * sample_size)
    )

    assert observed_continuation == pytest.approx(
        expected_continuation, abs=0.01
    )


@pytest.mark.parametrize(
    "sample_size,mean_block_length",
    [
        (1, 2.0),
        (10, 0.99),
        (10, 10.01),
        (10, True),
        (10, np.nan),
        (10, np.inf),
    ],
)
def test_stationary_bootstrap_rejects_invalid_sample_or_block_length(
    sample_size, mean_block_length
):
    from riskmanage.tail_risk import _stationary_bootstrap_indices

    with pytest.raises(ValueError):
        _stationary_bootstrap_indices(
            sample_size,
            mean_block_length,
            np.random.default_rng(115),
        )


def test_pot_gpd_stationary_bootstrap_reports_threshold_reselection_by_block_length():
    rng = np.random.default_rng(116)
    losses = genpareto.rvs(
        c=0.25, loc=0.0, scale=1.1, size=3_000, random_state=rng
    )
    dates = pd.bdate_range("2015-01-02", periods=losses.size, tz="UTC")

    result = fit_pot_gpd_tail_risk(
        losses,
        confidence_levels=(0.975,),
        threshold_quantiles=(0.90,),
        min_exceedances=20,
        n_bootstrap=0,
        n_full_sample_bootstrap=0,
        n_full_sample_stationary_bootstrap=3,
        stationary_mean_block_lengths=(5.0, 12.0),
        observation_dates=dates,
        seed=117,
    )
    bootstrap = result["threshold_fits"][0]["full_sample_stationary_bootstrap"]

    assert bootstrap["method"] == "stationary_bootstrap"
    assert "Politis and Romano (1994)" in bootstrap["method_reference"]
    assert bootstrap["threshold_reselected_each_replicate"] is True
    assert bootstrap["block_length_unit"] == "observations"
    assert bootstrap["observation_window"]["observations"] == losses.size
    assert bootstrap["observation_window"]["start"] == dates[0].isoformat()
    assert bootstrap["observation_window"]["end"] == dates[-1].isoformat()
    assert [
        row["mean_block_length_observations"]
        for row in bootstrap["by_mean_block_length"]
    ] == [5.0, 12.0]
    for row in bootstrap["by_mean_block_length"]:
        assert row["requested_replicates"] == 3
        assert (
            row["successful_replicates"] + row["failed_replicates"]
            == row["requested_replicates"]
        )
        assert row["threshold_reselected_each_replicate"] is True


def test_pot_gpd_stationary_bootstrap_requires_observation_dates():
    losses = genpareto.rvs(
        c=0.20, loc=0.0, scale=1.0, size=500,
        random_state=np.random.default_rng(118),
    )

    with pytest.raises(ValueError, match="observation_dates"):
        fit_pot_gpd_tail_risk(
            losses,
            confidence_levels=(0.975,),
            threshold_quantiles=(0.90,),
            n_bootstrap=0,
            n_full_sample_bootstrap=0,
            n_full_sample_stationary_bootstrap=2,
            stationary_mean_block_lengths=(5.0,),
        )


@pytest.mark.parametrize(
    "dates",
    [
        pd.date_range("2020-01-01", periods=100, freq="D")[::-1],
        pd.DatetimeIndex(
            ["2020-01-01", "2020-01-02", "2020-01-02"] + list(
                pd.date_range("2020-01-04", periods=97, freq="D")
            )
        ),
        ["2020-01-01", "not-a-date"] + list(
            pd.date_range("2020-01-03", periods=98, freq="D")
        ),
        list(range(100)),
    ],
)
def test_pot_gpd_stationary_bootstrap_rejects_invalid_observation_dates(dates):
    losses = np.linspace(0.1, 10.0, 100)

    with pytest.raises(ValueError, match="observation_dates"):
        fit_pot_gpd_tail_risk(
            losses,
            confidence_levels=(0.975,),
            threshold_quantiles=(0.90,),
            n_bootstrap=0,
            n_full_sample_bootstrap=0,
            n_full_sample_stationary_bootstrap=2,
            stationary_mean_block_lengths=(5.0,),
            observation_dates=dates,
        )


def test_pot_gpd_stationary_bootstrap_rejects_mismatched_date_length():
    losses = np.linspace(0.1, 10.0, 100)
    dates = pd.date_range("2020-01-01", periods=99, freq="D")

    with pytest.raises(ValueError, match="observation_dates"):
        fit_pot_gpd_tail_risk(
            losses,
            confidence_levels=(0.975,),
            threshold_quantiles=(0.90,),
            n_bootstrap=0,
            n_full_sample_bootstrap=0,
            n_full_sample_stationary_bootstrap=2,
            stationary_mean_block_lengths=(5.0,),
            observation_dates=dates,
        )


@pytest.mark.parametrize(
    "replicates,block_lengths",
    [
        (2, ()),
        (0, (5.0,)),
        (2, (0.5,)),
        (2, (5.0, 5.0)),
        (2, (True,)),
        (2, (np.nan,)),
        (2, (501.0,)),
    ],
)
def test_pot_gpd_stationary_bootstrap_rejects_invalid_block_configuration(
    replicates, block_lengths
):
    losses = np.linspace(0.1, 10.0, 500)
    dates = pd.date_range("2020-01-01", periods=losses.size, freq="D")

    with pytest.raises(ValueError, match="stationary|block length|block_lengths"):
        fit_pot_gpd_tail_risk(
            losses,
            confidence_levels=(0.975,),
            threshold_quantiles=(0.90,),
            n_bootstrap=0,
            n_full_sample_bootstrap=0,
            n_full_sample_stationary_bootstrap=replicates,
            stationary_mean_block_lengths=block_lengths,
            observation_dates=dates,
        )

def test_pot_gpd_stationary_bootstrap_reproducible_for_fixed_seed():
    losses = genpareto.rvs(
        c=0.25, loc=0.0, scale=1.1, size=1_500,
        random_state=np.random.default_rng(119),
    )
    dates = pd.bdate_range("2017-01-03", periods=losses.size)

    options = {
        "confidence_levels": (0.975,),
        "threshold_quantiles": (0.90,),
        "n_bootstrap": 0,
        "n_full_sample_bootstrap": 0,
        "n_full_sample_stationary_bootstrap": 3,
        "stationary_mean_block_lengths": (5.0, 10.0),
        "observation_dates": dates,
        "seed": 120,
    }
    first = fit_pot_gpd_tail_risk(losses, **options)
    second = fit_pot_gpd_tail_risk(losses, **options)

    assert (
        first["threshold_fits"][0]["full_sample_stationary_bootstrap"]
        == second["threshold_fits"][0]["full_sample_stationary_bootstrap"]
    )


def test_pot_gpd_stationary_bootstrap_does_not_perturb_existing_iid_streams():
    losses = genpareto.rvs(
        c=0.25, loc=0.0, scale=1.1, size=1_500,
        random_state=np.random.default_rng(121),
    )
    dates = pd.bdate_range("2018-01-02", periods=losses.size)

    iid_options = {
        "confidence_levels": (0.975,),
        "threshold_quantiles": (0.90,),
        "n_bootstrap": 0,
        "n_full_sample_bootstrap": 3,
        "seed": 122,
    }
    iid_only = fit_pot_gpd_tail_risk(losses, **iid_options)
    with_stationary = fit_pot_gpd_tail_risk(
        losses,
        **iid_options,
        n_full_sample_stationary_bootstrap=2,
        stationary_mean_block_lengths=(8.0,),
        observation_dates=dates,
    )

    iid_row = iid_only["threshold_fits"][0]
    stationary_row = with_stationary["threshold_fits"][0]
    assert (
        iid_row["full_sample_iid_bootstrap"]
        == stationary_row["full_sample_iid_bootstrap"]
    )
    assert "full_sample_stationary_bootstrap" not in iid_row
    assert "full_sample_stationary_bootstrap" in stationary_row

@pytest.mark.parametrize("confidence", [0.975, 0.99])
def test_gpd_exponential_limit_matches_closed_form_var_and_expected_shortfall(
    confidence,
):
    from riskmanage.tail_risk import _gpd_tail_quantiles

    # For Exp(1), the excess over u=2 is exactly GPD(xi=0, beta=1),
    # and the unconditional tail probability is exp(-2).
    threshold = 2.0
    tail_probability = float(np.exp(-threshold))
    result = _gpd_tail_quantiles(
        threshold,
        tail_probability,
        shape=0.0,
        scale=1.0,
        confidence_levels=(confidence,),
    )[str(confidence)]

    expected_var = -np.log(1.0 - confidence)
    expected_es = expected_var + 1.0

    assert result["var"] == pytest.approx(expected_var, rel=1e-12, abs=1e-12)
    assert result["expected_shortfall"] == pytest.approx(
        expected_es, rel=1e-12, abs=1e-12
    )

