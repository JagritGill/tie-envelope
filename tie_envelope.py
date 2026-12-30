"""Audit metric totals for rank pages when equal scores can reorder."""
import argparse
from collections import defaultdict
import json
from math import comb
from pathlib import Path


def audit(data):
    if type(data) is not dict or set(data) != {"offset", "limit", "rows"}:
        raise ValueError("expected exactly offset, limit and rows")
    offset, limit, rows = (data[key] for key in ("offset", "limit", "rows"))
    if any(type(n) is not int or n < 0 for n in (offset, limit)) or type(rows) is not list:
        raise ValueError("offset and limit must be nonnegative integers; rows must be a list")
    if len(rows) > 10_000:
        raise ValueError("at most 10,000 rows are supported")
    groups = defaultdict(list)
    ids = set()
    for row in rows:
        if type(row) is not dict or set(row) != {"id", "score", "amount"}:
            raise ValueError("each row must have exactly id, score and amount")
        ident, score, amount = (row[key] for key in ("id", "score", "amount"))
        if type(ident) is not str or not ident.strip() or ident in ids:
            raise ValueError("row IDs must be unique nonempty strings")
        if type(score) is not int or type(amount) is not int:
            raise ValueError("score and amount must be integers")
        if abs(amount) > 10**18:
            raise ValueError("amount magnitude must be at most 10^18")
        ids.add(ident)
        groups[score].append((amount, ident))

    cursor = 0
    low_total = high_total = 0
    low_ids, high_ids, forced, partial = [], [], [], []
    possible_sets = 1
    for score, group in sorted(groups.items(), reverse=True):
        end = cursor + len(group)
        slots = min(end, offset + limit) - max(cursor, offset)
        cursor = end
        if slots <= 0:
            continue
        if slots == len(group):
            lo = hi = sorted(group, key=lambda row: row[1])
            forced.extend(ident for _, ident in lo)
        else:
            lo = sorted(group)[:slots]
            hi = sorted(group, key=lambda row: (-row[0], row[1]))[:slots]
            partial.append({"score": score, "slots": slots,
                            "candidates": sorted(ident for _, ident in group)})
            possible_sets *= comb(len(group), slots)
        low_total += sum(amount for amount, _ in lo)
        high_total += sum(amount for amount, _ in hi)
        low_ids.extend(sorted(ident for _, ident in lo))
        high_ids.extend(sorted(ident for _, ident in hi))
    return {"selected_count": len(low_ids), "possible_memberships": possible_sets,
            "forced": forced, "partial_groups": partial,
            "minimum": {"total": low_total, "ids": low_ids},
            "maximum": {"total": high_total, "ids": high_ids}}


def unique_object(pairs):
    """Reject repeated JSON object keys before they can overwrite data."""
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate JSON object key")
        result[key] = value
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    args = parser.parse_args()
    try:
        data = json.loads(args.input.read_text(encoding="utf-8"),
                          object_pairs_hook=unique_object)
        print(json.dumps(audit(data), indent=2))
    except (ValueError, OSError) as exc:
        parser.exit(2, f"tie-envelope: {exc}\n")


if __name__ == "__main__":
    main()
