# tie-envelope

Find how much an additive total can change when a ranked page slices
through tied scores. Get concrete lists of rows that prove both extremes
instead of relying on one accidental database order.

The synthetic support queue selects three rows after skipping the first.
Two priority ties straddle the page edges. The middle row is always
selected, but the workload can be **55 or 155 minutes**. There are four
possible page memberships.

```sh
python3 -B tie_envelope.py examples/support.json
python3 -B -m unittest discover -s tests -v
```

Python 3.13+; no installation or runtime dependencies. Supply one JSON
object with a nonnegative integer `offset` and `limit` and up to 10,000
`rows` of unique nonblank string `id`, integer `score` and signed integer
`amount` (magnitude up to 10¹⁸). Higher scores rank first. Ties can permute
freely. Amount might be minutes, cents or units. Invalid input exits 2
and emits no result. Duplicate JSON object names (including nested row
fields) are invalid, even if their values agree.

JSON lists forced rows, partially selected score groups, the number of
possible membership sets, and exact extreme totals with membership
witnesses. The witnesses are sets represented in deterministic order;
they are not execution order. Equal extreme totals do not imply stable
membership. Use a unique secondary sort key if membership must be stable.

This is a finite offline model, not a SQL parser, engine, nondeterminism
test or live-data integration. It does not model concurrent row changes,
NULLs, collations or an additional tie-break key.

[Architecture](docs/architecture.md) · [Related work](docs/related-work.md)
