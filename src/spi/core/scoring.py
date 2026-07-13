from collections.abc import Mapping, Sequence

PILLARS = ("T", "A", "E", "R", "I")
EQUAL_WEIGHTS = {pillar: 0.2 for pillar in PILLARS}


def min_max_score(
    value: float,
    lower_bound: float,
    upper_bound: float,
    *,
    higher_is_better: bool = True,
) -> float:
    """Normalize an observation to a bounded 0–100 policy score."""

    if upper_bound <= lower_bound:
        raise ValueError("upper_bound must be greater than lower_bound")
    clipped = min(max(value, lower_bound), upper_bound)
    score = 100.0 * (clipped - lower_bound) / (upper_bound - lower_bound)
    return round(score if higher_is_better else 100.0 - score, 4)


def validate_weights(weights: Mapping[str, float], *, tolerance: float = 1e-8) -> None:
    missing = set(PILLARS) - set(weights)
    extra = set(weights) - set(PILLARS)
    if missing or extra:
        message = f"weights must contain exactly {PILLARS}; missing={missing}, extra={extra}"
        raise ValueError(message)
    if any(value < 0 for value in weights.values()):
        raise ValueError("weights cannot be negative")
    if abs(sum(weights.values()) - 1.0) > tolerance:
        raise ValueError("weights must sum to 1.0")


def spatial_progress_index(
    pillar_scores: Mapping[str, float],
    weights: Mapping[str, float] | None = None,
) -> float:
    """Compute SPI while preserving the five underlying pillar scores."""

    selected_weights = weights or EQUAL_WEIGHTS
    validate_weights(selected_weights)
    missing = set(PILLARS) - set(pillar_scores)
    if missing:
        raise ValueError(f"missing pillar scores: {sorted(missing)}")
    values = [float(pillar_scores[pillar]) for pillar in PILLARS]
    if any(value < 0 or value > 100 for value in values):
        raise ValueError("pillar scores must be between 0 and 100")
    return round(
        sum(pillar_scores[pillar] * selected_weights[pillar] for pillar in PILLARS),
        2,
    )


def population_weighted_mean(values: Sequence[float], populations: Sequence[float]) -> float:
    """Aggregate grid scores without treating empty cells as populated places."""

    if len(values) != len(populations) or not values:
        raise ValueError("values and populations must have equal non-zero length")
    if any(population < 0 for population in populations):
        raise ValueError("populations cannot be negative")
    denominator = sum(populations)
    if denominator == 0:
        raise ValueError("population sum must be positive")
    return round(sum(v * p for v, p in zip(values, populations, strict=True)) / denominator, 2)
