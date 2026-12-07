"""Statistics helpers."""


def mean(numbers):
    """Arithmetic mean of a non-empty list of numbers."""
    if not numbers:
        raise ValueError("mean of an empty list")
    return sum(numbers) / len(numbers)


def median(numbers):
    """Middle value of a non-empty list of numbers."""
    if not numbers:
        raise ValueError("median of an empty list")
    ordered = sorted(numbers)
    mid = len(ordered) // 2
    return ordered[mid] if len(ordered) % 2 else (ordered[mid - 1] + ordered[mid]) / 2
