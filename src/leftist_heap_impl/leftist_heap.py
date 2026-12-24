"""Leftist heap - built from scratch - a priority queue built
around a single primitive, merging two heaps, with insert and
extract-min implemented as special cases of it (inserting is
merging with a single-node heap; extracting the minimum is merging
a root's two children).

## The invariant: shorter paths lean right

Every node tracks its "null path length" (`rank`): the length of
the shortest path from it down to a missing child, 0 for a missing
node itself. A leftist heap keeps, at every node, `rank(left) >=
rank(right)` - its longest *guaranteed-short* path is always the
right spine. That one invariant guarantees the right spine's
length is O(log n), which is all `merge` needs: it recurses only
down right spines, so it costs O(log n) regardless of either
heap's shape elsewhere.

## Merging two heaps

`merge(a, b)`: whichever root has the smaller key keeps its key
and left subtree, and becomes `merge(root.right, the other heap)`
- i.e. the merge recurses only along one heap's right spine at a
time. After that recursive merge, if the node's left child now has
a *smaller* rank than its new right child, the two are swapped -
restoring the leftist invariant locally, which is enough to
restore it globally since only one node changed per recursive step.
"""

from __future__ import annotations

__all__ = ["LeftistHeap"]


class _Node:
    __slots__ = ("key", "value", "left", "right", "rank")

    def __init__(self, key, value) -> None:
        self.key = key
        self.value = value
        self.left: _Node | None = None
        self.right: _Node | None = None
        self.rank = 1


def _rank(node: _Node | None) -> int:
    return node.rank if node is not None else 0


def _merge_nodes(a: _Node | None, b: _Node | None) -> _Node | None:
    if a is None:
        return b
    if b is None:
        return a

    if b.key < a.key:
        a, b = b, a

    a.right = _merge_nodes(a.right, b)

    if _rank(a.left) < _rank(a.right):
        a.left, a.right = a.right, a.left

    a.rank = _rank(a.right) + 1
    return a


class LeftistHeap:
    """A min-priority-queue whose insert and extract-min are both
    built on top of a single O(log n) merge primitive."""

    def __init__(self) -> None:
        self._root: _Node | None = None
        self._size = 0

    def __len__(self) -> int:
        return self._size

    def is_empty(self) -> bool:
        return self._size == 0

    def insert(self, key, value=None) -> None:
        self._root = _merge_nodes(self._root, _Node(key, value))
        self._size += 1

    def find_min(self):
        if self._root is None:
            raise IndexError("heap is empty")
        return self._root.key, self._root.value

    def extract_min(self):
        if self._root is None:
            raise IndexError("heap is empty")

        result = (self._root.key, self._root.value)
        self._root = _merge_nodes(self._root.left, self._root.right)
        self._size -= 1
        return result

    def merge(self, other: "LeftistHeap") -> None:
        self._root = _merge_nodes(self._root, other._root)
        self._size += other._size
        other._root = None
        other._size = 0
