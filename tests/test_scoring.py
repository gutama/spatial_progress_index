import pytest

from spi.core.scoring import (
    EQUAL_WEIGHTS,
    min_max_score,
    population_weighted_mean,
    spatial_progress_index,
    validate_weights,
)


def test_equal_weight_reference_score() -> None:
    scores = {"T": 58, "A": 76, "E": 64, "R": 61, "I": 78}
    assert spatial_progress_index(scores) == 67.4


def test_inverse_normalization() -> None:
    assert min_max_score(25, 25, 90, higher_is_better=False) == 100
    assert min_max_score(90, 25, 90, higher_is_better=False) == 0


def test_values_are_clipped_to_policy_range() -> None:
    assert min_max_score(-5, 0, 100) == 0
    assert min_max_score(120, 0, 100) == 100


def test_weights_must_sum_to_one() -> None:
    with pytest.raises(ValueError, match="sum to 1.0"):
        validate_weights({**EQUAL_WEIGHTS, "T": 0.3})


def test_population_weighting() -> None:
    assert population_weighted_mean([40, 80], [3, 1]) == 50
