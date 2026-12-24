# leftist-heap-impl

A leftist heap - built entirely from scratch - a priority queue
built around a single primitive, merging two heaps, with insert
and extract-min both implemented as special cases of it (inserting
is merging with a single-node heap; extracting the minimum is
merging a root's two children).

## Decisions worth knowing

- **The invariant: shorter paths lean right.** Every node tracks
  its null path length ("rank"): the length of the shortest path
  down to a missing child. The heap keeps `rank(left) >=
  rank(right)` everywhere, guaranteeing the right spine's length is
  O(log n) - which is all `merge` needs, since it only ever
  recurses down right spines.
- **Merge, not a sift-down loop, is the core operation**: whichever
  root has the smaller key keeps its key and left subtree and
  becomes `merge(its own right subtree, the other heap)`; if that
  recursive result's rank now exceeds the surviving left subtree's
  rank, the two children are swapped to restore the invariant
  locally - which is enough, since only one node changes per
  recursive step.

## Usage

```python
from leftist_heap_impl import LeftistHeap

heap = LeftistHeap()
heap.insert(10, "task-a")
heap.insert(5, "task-b")
heap.extract_min()        # (5, "task-b")

other = LeftistHeap()
other.insert(3, "task-c")
heap.merge(other)          # O(log n)
```

## Tests

`pytest` (8 tests) plus an end-to-end demo: merging several event
streams into one timestamp-ordered queue, and 100 random multi-
shard merge sequences checked against sorted order.

- `test_many_random_insert_extract_sequences_match_sorted_order`
  is the strongest available correctness check - verifying both
  that extraction yields sorted order and that the leftist
  invariant holds at every single insert and extract step, which
  is exactly what the merge primitive's conditional swap must
  maintain.

## Known limitations

- No `decrease_key` or `delete` for an arbitrary element - only
  insert, extract-min, find-min and merge.
- Recursive merge, so an extremely unbalanced sequence of inputs
  could in principle hit Python's recursion limit, though the
  O(log n) right-spine-depth guarantee keeps this far out of reach
  for any realistic heap size.
