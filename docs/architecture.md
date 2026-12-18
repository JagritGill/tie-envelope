# Architecture

The CLI reads one JSON file, validates rows and calls a pure audit.
Every equal-score group occupies one contiguous rank interval.
Intersecting it with the requested page yields a fixed number of slots,
even when a group is sliced by both boundaries. Since any permutation
is allowed inside the group, every subset of that size is reachable.
A group entirely inside the page has a single forced membership.

For a partially selected group, the sum is minimized by the smallest
amounts and maximized by the largest. Groups are independent, so these
witness subsets compose into global witnesses. Multiply binomial
coefficients for the exact number of membership sets; this does not
count permutations. A page with no rows has one membership, the empty
set. The counts are exact for the declared model, not probabilities.

Time is O(n log n) in row comparisons, excluding arbitrary-precision
integer arithmetic. Memory is O(n), not proportional to the number of
possible memberships. Stable ID ordering is for reproducibility of the
reports only. The tests enumerate small valid score-respecting
permutations and independently check both extrema and memberships.
