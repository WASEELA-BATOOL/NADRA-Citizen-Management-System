"""Tree — family relationships (parent -> children).

Each citizen is a node; children are linked under their parent
(parent_cnic). Traversals: pre-order DFS O(n), BFS level-order O(n),
height O(n). Space O(n).
"""
from collections import deque


class TreeNode:
    def __init__(self, data):
        self.data = data
        self.children = []

    def add_child(self, node):
        self.children.append(node)

    def to_dict(self):
        """Nested dict for the frontend tree view."""
        return {
            "citizen": self.data,
            "children": [child.to_dict() for child in self.children],
        }


def build_family_tree(citizens):
    """Build forest (list of roots) from citizen dicts of one family.

    A citizen whose parent_cnic is missing/not in the family is a root.
    """
    nodes = {c["cnic"]: TreeNode(c) for c in citizens}
    roots = []
    for citizen in citizens:
        parent_cnic = citizen.get("parent_cnic")
        if parent_cnic and parent_cnic in nodes and parent_cnic != citizen["cnic"]:
            nodes[parent_cnic].add_child(nodes[citizen["cnic"]])
        else:
            roots.append(nodes[citizen["cnic"]])
    return roots


def preorder(node, result=None):
    """DFS pre-order: parent before children. O(n)."""
    if result is None:
        result = []
    result.append(node.data)
    for child in node.children:
        preorder(child, result)
    return result


def level_order(node):
    """BFS: generation by generation. O(n)."""
    result, queue = [], deque([node])
    while queue:
        current = queue.popleft()
        result.append(current.data)
        queue.extend(current.children)
    return result


def height(node):
    """Longest root-to-leaf path (generations). O(n)."""
    if not node.children:
        return 1
    return 1 + max(height(child) for child in node.children)
