"""Singly Linked List — stores citizen records in memory.

Each node holds one citizen (dict) and a pointer to the next node.
Complexities: append O(n) without tail / O(1) with tail (used here),
search O(n), delete O(n), traversal O(n). Space O(n).
"""


class Node:
    def __init__(self, data):
        self.data = data
        self.next = None


class LinkedList:
    """Singly linked list with head + tail pointers."""

    def __init__(self):
        self.head = None
        self.tail = None
        self._size = 0

    def append(self, data):
        """Add at end. O(1) thanks to tail pointer."""
        node = Node(data)
        if self.head is None:
            self.head = self.tail = node
        else:
            self.tail.next = node
            self.tail = node
        self._size += 1

    def prepend(self, data):
        """Add at start. O(1)."""
        node = Node(data)
        node.next = self.head
        self.head = node
        if self.tail is None:
            self.tail = node
        self._size += 1

    def find(self, predicate):
        """Return first item matching predicate, else None. O(n)."""
        current = self.head
        while current:
            if predicate(current.data):
                return current.data
            current = current.next
        return None

    def delete(self, predicate):
        """Delete first matching item. Returns removed item or None. O(n)."""
        current, previous = self.head, None
        while current:
            if predicate(current.data):
                if previous is None:
                    self.head = current.next
                else:
                    previous.next = current.next
                if current is self.tail:
                    self.tail = previous
                self._size -= 1
                return current.data
            previous, current = current, current.next
        return None

    def to_list(self):
        """Convert to Python list for JSON responses. O(n)."""
        result, current = [], self.head
        while current:
            result.append(current.data)
            current = current.next
        return result

    def __len__(self):
        return self._size

    def __iter__(self):
        current = self.head
        while current:
            yield current.data
            current = current.next
