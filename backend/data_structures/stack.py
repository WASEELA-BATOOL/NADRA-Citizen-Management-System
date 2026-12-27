"""Stack (LIFO) — Undo operations.

Last In, First Out: the most recent add/update/delete is undone first,
exactly like Ctrl+Z. Push/pop/peek are O(1).
"""


class Stack:
    def __init__(self):
        self._items = []

    def push(self, item):
        self._items.append(item)

    def pop(self):
        return self._items.pop() if self._items else None

    def peek(self):
        return self._items[-1] if self._items else None

    def is_empty(self):
        return len(self._items) == 0

    def to_list(self):
        """Top of stack first (most recent operation first)."""
        return list(reversed(self._items))

    def __len__(self):
        return len(self._items)
