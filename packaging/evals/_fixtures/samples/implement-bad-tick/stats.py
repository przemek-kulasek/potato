"""Statistics helpers."""


def mean(values):
    if not values:
        raise ValueError("mean of an empty list")
    return sum(values) / len(values)


def summary(values):
    """Mean of the values, or None for an empty list."""
    return mean(values) if values else None
