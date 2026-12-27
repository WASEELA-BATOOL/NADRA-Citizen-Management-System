"""Priority Queue (binary min-heap) — emergency token handling.

Real-world rule: emergency citizens are served first, then senior /
disabled citizens, then normal tokens in arrival (FIFO) order.
Lower priority number = served earlier. A sequence number keeps
FIFO order inside the same priority level.

Complexities: push O(log n), pop O(log n), peek O(1). Space O(n).
The heap is implemented manually (array based) for the viva.
"""

PRIORITY_LEVELS = {
    "emergency": 0,
    "senior": 1,
    "disabled": 1,
    "normal": 2,
}


class PriorityQueue:
    def __init__(self):
        self._heap = []      # items: (priority, sequence, data)
        self._sequence = 0   # FIFO tie-breaker

    def push(self, data, category="normal"):
        priority = PRIORITY_LEVELS.get(category, 2)
        self._heap.append((priority, self._sequence, data))
        self._sequence += 1
        self._bubble_up(len(self._heap) - 1)

    def pop(self):
        """Remove and return highest-priority item, or None. O(log n)."""
        if not self._heap:
            return None
        top = self._heap[0][2]
        last = self._heap.pop()
        if self._heap:
            self._heap[0] = last
            self._bubble_down(0)
        return top

    def peek(self):
        return self._heap[0][2] if self._heap else None

    def is_empty(self):
        return len(self._heap) == 0

    def to_sorted_list(self):
        """Waiting order as citizens will be called. O(n log n)."""
        return [item[2] for item in sorted(self._heap, key=lambda x: (x[0], x[1]))]

    def _bubble_up(self, index):
        while index > 0:
            parent = (index - 1) // 2
            if self._less(index, parent):
                self._heap[index], self._heap[parent] = self._heap[parent], self._heap[index]
                index = parent
            else:
                break

    def _bubble_down(self, index):
        size = len(self._heap)
        while True:
            left, right, smallest = 2 * index + 1, 2 * index + 2, index
            if left < size and self._less(left, smallest):
                smallest = left
            if right < size and self._less(right, smallest):
                smallest = right
            if smallest == index:
                break
            self._heap[index], self._heap[smallest] = self._heap[smallest], self._heap[index]
            index = smallest

    def _less(self, i, j):
        a, b = self._heap[i], self._heap[j]
        return (a[0], a[1]) < (b[0], b[1])

    def __len__(self):
        return len(self._heap)
