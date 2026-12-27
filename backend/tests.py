#!/usr/bin/env python3
"""Simple tests for data structures + API logic. Run: python3 tests.py"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from data_structures import (LinkedList, Queue, PriorityQueue, Stack,
                             build_family_tree, preorder, height,
                             linear_search, binary_search, ALGORITHMS)

passed = failed = 0


def check(name, condition):
    global passed, failed
    if condition:
        passed += 1
        print(f"PASS  {name}")
    else:
        failed += 1
        print(f"FAIL  {name}")


# Linked List
ll = LinkedList()
for name in ["Aslam", "Bilal", "Fatima"]:
    ll.append({"full_name": name})
check("linked list size", len(ll) == 3)
check("linked list find", ll.find(lambda c: c["full_name"] == "Bilal") is not None)
ll.delete(lambda c: c["full_name"] == "Bilal")
check("linked list delete", [c["full_name"] for c in ll] == ["Aslam", "Fatima"])

# Queue FIFO
q = Queue()
q.enqueue("A-001"); q.enqueue("A-002")
check("queue FIFO order", q.dequeue() == "A-001" and q.peek() == "A-002")

# Priority Queue: emergency jumps ahead, FIFO inside same level
pq = PriorityQueue()
pq.push("normal-1", "normal")
pq.push("normal-2", "normal")
pq.push("senior-1", "senior")
pq.push("emergency-1", "emergency")
order = [pq.pop(), pq.pop(), pq.pop(), pq.pop()]
check("priority queue order",
      order == ["emergency-1", "senior-1", "normal-1", "normal-2"])

# Stack LIFO (undo)
s = Stack()
s.push("add"); s.push("update"); s.push("delete")
check("stack LIFO order", [s.pop(), s.pop(), s.pop()] == ["delete", "update", "add"])

# Tree
family = [
    {"full_name": "Father", "cnic": "1", "parent_cnic": None},
    {"full_name": "Son", "cnic": "2", "parent_cnic": "1"},
    {"full_name": "Grandson", "cnic": "3", "parent_cnic": "2"},
]
roots = build_family_tree(family)
check("tree one root", len(roots) == 1)
check("tree preorder", [c["full_name"] for c in preorder(roots[0])]
      == ["Father", "Son", "Grandson"])
check("tree height/generations", height(roots[0]) == 3)

# Searching
names = ["Ahmed", "Bilal", "Fatima", "Zainab"]
check("linear search found", linear_search(names, "fatima")["index"] == 2)
check("linear search missing", not linear_search(names, "Usman")["found"])
result = binary_search(names, "Zainab")
check("binary search found", result["found"] and result["index"] == 3)
check("binary fewer comparisons",
      binary_search(names, "Zainab")["comparisons"]
      < linear_search(names, "Zainab")["comparisons"])

# Sorting: every algorithm, numbers + names
numbers = [42, 7, 19, 3, 88, 15]
for algo_name, func in ALGORITHMS.items():
    result = func(numbers)
    check(f"{algo_name} sort numbers",
          result["sorted"] == sorted(numbers) and result["comparisons"] > 0)
    check(f"{algo_name} sort names",
          func(["Zainab", "Ahmed", "Bilal"])["sorted"] == ["Ahmed", "Bilal", "Zainab"])
check("sorting does not mutate input", numbers == [42, 7, 19, 3, 88, 15])

print(f"\n{passed} passed, {failed} failed")
sys.exit(1 if failed else 0)
