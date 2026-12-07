def withdraw(balance, amount):
    """Return the new balance after taking amount out."""
    if amount <= 0:
        raise ValueError("amount must be positive")
    return balance - amount
