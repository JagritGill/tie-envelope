# Agent guide

Purpose: quantify additive total variation in a fixed ranked page.
Read the README and architecture proof first.

- `tie_envelope.py`: pure audit, input validation and CLI.
- `examples/support.json`: synthetic two-edge example.
- `tests/test_envelope.py`: permutation oracle, CLI and edge cases.
- `scripts/check_release.py`: staged inventory, known credential/path
  patterns, Python syntax and internal links.
- `docs/`: reasoning and pre-build comparative research.

No install needed. Verified from the root:
`python3 -B tie_envelope.py examples/support.json` and
`python3 -B -m unittest discover -s tests -v`. After staging,
`python3 -B scripts/check_release.py` and `git diff --cached --check`.
No separate lint or typecheck configured.

Preserve signed exact amounts, descending scores, zero-based offsets,
and membership counts (not permutation counts). Both page edges may cut
the same group. Don't use ID as a real sort criterion or assume a stable
total guarantees stable row membership. Keep witnesses deterministic,
fixtures synthetic and execution offline. Reject duplicate JSON object names
at the CLI loading boundary before auditing. After changing semantics rerun
the oracle, refresh docs, and flag any unverified scope in the handoff.
