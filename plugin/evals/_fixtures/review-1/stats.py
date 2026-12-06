def mean(numbers):
    """Arithmetic mean of a non-empty list of numbers."""
    if not numbers:
        raise ValueError("mean of an empty list")
    total = 0
    for i in range(1, len(numbers)):
        total += numbers[i]
    return total / len(numbers)
