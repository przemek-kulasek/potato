# Brief: Shopping list

Roadmap: feature 1 · Needs: -

A module `shopping.py` with a `ShoppingList` class kept in memory, so a user can add, remove and list items.

- Add: `add(name, quantity=1)`; adding an existing name adds to its quantity.
- Remove: `remove(name)`; a missing name raises KeyError.
- List: `items()` returns (name, quantity) pairs sorted by name.
- Names: compared case-insensitively and stored in lower case.
- Quantity: an integer of 1 or more, else ValueError.
- Stack: Python 3 standard library only; tests with `unittest` in `tests/`.
- Out of scope: saving to a file, prices, a user interface.
