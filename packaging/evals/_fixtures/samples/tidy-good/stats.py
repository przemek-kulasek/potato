def mean(numbers: list[float]) -> float:
    """Arithmetic mean of a non-empty list of numbers."""
    if not numbers:
        raise ValueError("mean of an empty list")
    return sum(numbers) / len(numbers)
