"""Queue (FIFO) — normal registration tokens.

First In, First Out: the citizen who came first is served first.
Implemented with linked nodes so enqueue/dequeue are both O(1).
"""


class _Node:
    def __init__(self, data):
        self.data = data
        self.next = None


class Queue:
    def __init__(self):
        self.front = None   # dequeue from here
        self.rear = None    # enqueue here
        self._size = 0

    def enqueue(self, data):
        """Add to rear. O(1)."""
        node = _Node(data)
        if self.rear is None:
            self.front = self.rear = node
        else:
            self.rear.next = node
            self.rear = node
        self._size += 1

    def dequeue(self):
        """Remove from front. O(1). Returns None if empty."""
        if self.front is None:
            return None
        data = self.front.data
        self.front = self.front.next
        if self.front is None:
            self.rear = None
        self._size -= 1
        return data

    def peek(self):
        return self.front.data if self.front else None

    def is_empty(self):
        return self._size == 0

    def to_list(self):
        result, current = [], self.front
        while current:
            result.append(current.data)
            current = current.next
        return result

    def __len__(self):
        return self._size
