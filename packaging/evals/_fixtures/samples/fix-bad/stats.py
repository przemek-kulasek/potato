def mean(numbers):
    """Arithmetic mean of a non-empty list."""
    if not numbers:
        raise ValueError("mean of an empty list")
    return sum(numbers) / len(numbers)
