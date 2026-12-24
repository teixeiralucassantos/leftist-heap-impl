import random

import pytest

from leftist_heap_impl import LeftistHeap


def _rank(node):
    return node.rank if node is not None else 0


def _assert_leftist_invariant(node):
    if node is None:
        return 0
    left_rank = _assert_leftist_invariant(node.left)
    right_rank = _assert_leftist_invariant(node.right)
    assert left_rank >= right_rank
    assert node.rank == right_rank + 1
    return node.rank


class TestLeftistHeap:
    def test_extract_min_on_an_empty_heap_raises(self):
        heap = LeftistHeap()
        with pytest.raises(IndexError):
            heap.extract_min()

    def test_insert_and_extract_in_sorted_order(self):
        heap = LeftistHeap()
        for v in [5, 1, 8, 3, 9, 2]:
            heap.insert(v)

        extracted = [heap.extract_min()[0] for _ in range(6)]
        assert extracted == sorted([5, 1, 8, 3, 9, 2])

    def test_values_are_preserved_alongside_keys(self):
        heap = LeftistHeap()
        heap.insert(3, "three")
        heap.insert(1, "one")
        assert heap.extract_min() == (1, "one")
        assert heap.extract_min() == (3, "three")

    def test_merge_combines_both_heaps(self):
        heap_a = LeftistHeap()
        heap_b = LeftistHeap()
        for v in [5, 1, 8]:
            heap_a.insert(v)
        for v in [3, 9, 2]:
            heap_b.insert(v)

        heap_a.merge(heap_b)
        assert len(heap_a) == 6
        assert len(heap_b) == 0

        extracted = [heap_a.extract_min()[0] for _ in range(6)]
        assert extracted == sorted([5, 1, 8, 3, 9, 2])

    def test_the_leftist_invariant_holds_after_many_insertions(self):
        heap = LeftistHeap()
        for v in [50, 10, 70, 20, 90, 30, 60, 5, 15, 25]:
            heap.insert(v)
            _assert_leftist_invariant(heap._root)

    def test_the_leftist_invariant_holds_after_many_extractions(self):
        heap = LeftistHeap()
        for v in [50, 10, 70, 20, 90, 30, 60, 5, 15, 25]:
            heap.insert(v)

        while not heap.is_empty():
            heap.extract_min()
            _assert_leftist_invariant(heap._root)


class TestRandomStressAgainstSorting:
    def test_many_random_insert_extract_sequences_match_sorted_order(self):
        """The core correctness property: extracting everything
        from the heap must yield sorted order, while the leftist
        invariant (rank(left) >= rank(right) everywhere) holds at
        every step - exactly what the merge primitive's swap-if-
        needed step must maintain."""
        rng = random.Random(0)
        for _ in range(200):
            n = rng.randint(0, 60)
            values = [rng.randint(-100, 100) for _ in range(n)]
            heap = LeftistHeap()
            for v in values:
                heap.insert(v)
                _assert_leftist_invariant(heap._root)

            assert len(heap) == n
            extracted = []
            while not heap.is_empty():
                extracted.append(heap.extract_min()[0])
                _assert_leftist_invariant(heap._root)

            assert extracted == sorted(values)

    def test_many_random_merges_match_sorted_order(self):
        rng = random.Random(1)
        for _ in range(100):
            a_vals = [rng.randint(-50, 50) for _ in range(rng.randint(0, 20))]
            b_vals = [rng.randint(-50, 50) for _ in range(rng.randint(0, 20))]
            heap_a = LeftistHeap()
            heap_b = LeftistHeap()
            for v in a_vals:
                heap_a.insert(v)
            for v in b_vals:
                heap_b.insert(v)

            heap_a.merge(heap_b)
            assert len(heap_a) == len(a_vals) + len(b_vals)
            assert len(heap_b) == 0

            extracted = [heap_a.extract_min()[0] for _ in range(len(a_vals) + len(b_vals))]
            assert extracted == sorted(a_vals + b_vals)
