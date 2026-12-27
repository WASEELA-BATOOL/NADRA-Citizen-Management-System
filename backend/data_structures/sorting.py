"""Sorting algorithms with comparisons/swaps/steps for Algorithms Lab.

Bubble    O(n^2) avg/worst, O(n) best, stable, in-place.
Selection O(n^2) always, not stable, in-place, few swaps.
Insertion O(n^2) avg/worst, O(n) best, stable, in-place.
Merge     O(n log n) always, stable, O(n) extra space.
Quick     O(n log n) avg, O(n^2) worst, not stable, in-place.

Each function takes a list and a key function, does NOT mutate the
caller's list, and returns:
{sorted, comparisons, swaps, steps}
Steps are capped so large inputs stay readable in the UI.
"""

MAX_STEPS = 200


def _result(sorted_items, comparisons, swaps, steps):
    if len(steps) > MAX_STEPS:
        steps = steps[:MAX_STEPS] + [f"... ({len(steps) - MAX_STEPS} more steps hidden)"]
    return {"sorted": sorted_items, "comparisons": comparisons,
            "swaps": swaps, "steps": steps}


def _label(item, key):
    return str(key(item))


def bubble_sort(items, key=lambda x: x):
    arr = list(items)
    comparisons = swaps = 0
    steps = []
    n = len(arr)
    for i in range(n):
        swapped = False
        for j in range(0, n - i - 1):
            comparisons += 1
            if key(arr[j]) > key(arr[j + 1]):
                steps.append(f"Swap '{_label(arr[j], key)}' and '{_label(arr[j+1], key)}'")
                arr[j], arr[j + 1] = arr[j + 1], arr[j]
                swaps += 1
                swapped = True
        steps.append(f"Pass {i + 1} complete")
        if not swapped:
            steps.append("No swaps in pass -> already sorted, stop early")
            break
    return _result(arr, comparisons, swaps, steps)


def selection_sort(items, key=lambda x: x):
    arr = list(items)
    comparisons = swaps = 0
    steps = []
    n = len(arr)
    for i in range(n):
        min_index = i
        for j in range(i + 1, n):
            comparisons += 1
            if key(arr[j]) < key(arr[min_index]):
                min_index = j
        if min_index != i:
            steps.append(f"Minimum '{_label(arr[min_index], key)}' swapped into position {i}")
            arr[i], arr[min_index] = arr[min_index], arr[i]
            swaps += 1
        else:
            steps.append(f"'{_label(arr[i], key)}' already at position {i}")
    return _result(arr, comparisons, swaps, steps)


def insertion_sort(items, key=lambda x: x):
    arr = list(items)
    comparisons = swaps = 0
    steps = []
    for i in range(1, len(arr)):
        current = arr[i]
        j = i - 1
        while j >= 0:
            comparisons += 1
            if key(arr[j]) > key(current):
                arr[j + 1] = arr[j]
                swaps += 1  # shift counts as a move
                j -= 1
            else:
                break
        arr[j + 1] = current
        steps.append(f"Inserted '{_label(current, key)}' at position {j + 1}")
    return _result(arr, comparisons, swaps, steps)


def merge_sort(items, key=lambda x: x):
    steps = []
    counters = {"comparisons": 0, "swaps": 0}  # swaps = merges/writes

    def merge(left, right):
        merged, i, j = [], 0, 0
        while i < len(left) and j < len(right):
            counters["comparisons"] += 1
            if key(left[i]) <= key(right[j]):  # <= keeps it stable
                merged.append(left[i]); i += 1
            else:
                merged.append(right[j]); j += 1
            counters["swaps"] += 1
        merged.extend(left[i:]); merged.extend(right[j:])
        steps.append("Merged -> [" + ", ".join(_label(x, key) for x in merged) + "]")
        return merged

    def divide(arr):
        if len(arr) <= 1:
            return arr
        mid = len(arr) // 2
        return merge(divide(arr[:mid]), divide(arr[mid:]))

    return _result(divide(list(items)), counters["comparisons"],
                   counters["swaps"], steps)


def quick_sort(items, key=lambda x: x):
    arr = list(items)
    counters = {"comparisons": 0, "swaps": 0}
    steps = []

    def partition(low, high):
        pivot = arr[high]
        steps.append(f"Pivot = '{_label(pivot, key)}' (range {low}-{high})")
        i = low - 1
        for j in range(low, high):
            counters["comparisons"] += 1
            if key(arr[j]) <= key(pivot):
                i += 1
                if i != j:
                    arr[i], arr[j] = arr[j], arr[i]
                    counters["swaps"] += 1
        if i + 1 != high:
            arr[i + 1], arr[high] = arr[high], arr[i + 1]
            counters["swaps"] += 1
        steps.append(f"Pivot placed at index {i + 1}")
        return i + 1

    def sort(low, high):
        if low < high:
            pivot_index = partition(low, high)
            sort(low, pivot_index - 1)
            sort(pivot_index + 1, high)

    sort(0, len(arr) - 1)
    return _result(arr, counters["comparisons"], counters["swaps"], steps)


ALGORITHMS = {
    "bubble": bubble_sort,
    "selection": selection_sort,
    "insertion": insertion_sort,
    "merge": merge_sort,
    "quick": quick_sort,
}

COMPLEXITY = {
    "bubble": "O(n^2) avg/worst, O(n) best",
    "selection": "O(n^2)",
    "insertion": "O(n^2) avg/worst, O(n) best",
    "merge": "O(n log n)",
    "quick": "O(n log n) avg, O(n^2) worst",
    "linear": "O(n)",
    "binary": "O(log n)",
}
