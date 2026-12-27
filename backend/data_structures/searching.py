"""Searching algorithms with comparison/step reporting for Algorithms Lab.

Linear Search: O(n) best O(1), works on unsorted data.
Binary Search: O(log n), requires data sorted by the search key.
Both return dicts: found, index, comparisons, steps (human readable).
"""


def linear_search(items, target, key=lambda x: x):
    """Scan one by one. Case-insensitive for strings."""
    steps, comparisons = [], 0
    target_norm = str(target).strip().lower()
    for index, item in enumerate(items):
        comparisons += 1
        value = str(key(item)).strip().lower()
        steps.append(f"Compare index {index}: '{key(item)}' vs '{target}'")
        if value == target_norm:
            steps.append(f"Found at index {index}")
            return {"found": True, "index": index, "item": item,
                    "comparisons": comparisons, "steps": steps}
    steps.append("Not found after scanning all records")
    return {"found": False, "index": -1, "item": None,
            "comparisons": comparisons, "steps": steps}


def linear_search_contains(items, target, key=lambda x: x):
    """Substring search (directory search box). Returns all matches. O(n)."""
    steps, comparisons, matches = [], 0, []
    needle = str(target).strip().lower()
    for index, item in enumerate(items):
        comparisons += 1
        if needle in str(key(item)).lower():
            matches.append(item)
            steps.append(f"Index {index}: '{key(item)}' contains '{target}' -> match")
    steps.append(f"{len(matches)} match(es) in {comparisons} comparisons")
    return {"found": bool(matches), "matches": matches,
            "comparisons": comparisons, "steps": steps}


def binary_search(sorted_items, target, key=lambda x: x):
    """Halve the range each step. Input MUST be sorted by key. O(log n)."""
    steps, comparisons = [], 0
    target_norm = str(target).strip().lower()
    low, high = 0, len(sorted_items) - 1
    while low <= high:
        mid = (low + high) // 2
        comparisons += 1
        value = str(key(sorted_items[mid])).strip().lower()
        steps.append(f"low={low}, high={high}, mid={mid}: '{key(sorted_items[mid])}' vs '{target}'")
        if value == target_norm:
            steps.append(f"Found at index {mid}")
            return {"found": True, "index": mid, "item": sorted_items[mid],
                    "comparisons": comparisons, "steps": steps}
        if value < target_norm:
            low = mid + 1
            steps.append("Target is greater -> search right half")
        else:
            high = mid - 1
            steps.append("Target is smaller -> search left half")
    steps.append("Range empty -> not found")
    return {"found": False, "index": -1, "item": None,
            "comparisons": comparisons, "steps": steps}
