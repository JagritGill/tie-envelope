import itertools
import json
from pathlib import Path
import subprocess
import sys
import unittest

from tie_envelope import audit

ROOT = Path(__file__).resolve().parents[1]


class AuditTests(unittest.TestCase):
    def test_cli_example(self):
        args = [sys.executable, "-B", "tie_envelope.py"]
        result = json.loads(subprocess.check_output(
            args + ["examples/support.json"], cwd=ROOT))
        self.assertEqual(result["minimum"], {"total": 55, "ids": ["alder", "birch", "fir"]})
        self.assertEqual(result["maximum"], {"total": 155, "ids": ["cedar", "birch", "maple"]})
        self.assertEqual(result["forced"], ["birch"])
        self.assertEqual(result["possible_memberships"], 4)
        bad = subprocess.run(args + ["missing.json"], cwd=ROOT, capture_output=True)
        self.assertEqual(bad.returncode, 2)
        self.assertEqual(bad.stdout, b"")

    def test_exhaustive_oracle(self):
        ids = "abcd"
        cases = 0
        for scores in itertools.product(range(2), repeat=4):
            orders = [p for p in itertools.permutations(range(4))
                      if all(scores[a] >= scores[b] for a, b in zip(p, p[1:]))]
            for amounts in itertools.product((-2, 0, 3), repeat=4):
                rows = [dict(id=i, score=s, amount=a) for i, s, a in zip(ids, scores, amounts)]
                for offset, limit in itertools.product(range(5), repeat=2):
                    values = {frozenset(ids[i] for i in p[offset:offset + limit]):
                              sum(amounts[i] for i in p[offset:offset + limit]) for p in orders}
                    result = audit(dict(rows=rows, offset=offset, limit=limit))
                    self.assertEqual(result["possible_memberships"], len(values))
                    self.assertEqual(set(result["forced"]), frozenset.intersection(*values))
                    self.assertEqual(len(next(iter(values))), result["selected_count"])
                    for name, pick in (("minimum", min), ("maximum", max)):
                        witness = result[name]
                        self.assertEqual(witness["total"], pick(values.values()))
                        self.assertEqual(witness["total"], values[frozenset(witness["ids"])])
                    cases += 1
        self.assertEqual(cases, 32400)

    def test_order_and_tie_invariance(self):
        rows = [dict(id=i, score=0, amount=-5) for i in "cba"]
        actual = audit(dict(rows=rows, offset=1, limit=1))
        self.assertEqual(actual, audit(dict(rows=rows[::-1], offset=1, limit=1)))
        self.assertEqual(actual["minimum"], actual["maximum"])
        self.assertEqual(actual["possible_memberships"], 3)

    def test_empty_and_outside(self):
        for rows in ([], [{"id": "a", "score": 1, "amount": 4}]):
            actual = audit(dict(rows=rows, offset=10, limit=99))
            self.assertEqual(actual["possible_memberships"], 1)
            self.assertEqual(actual["maximum"], {"total": 0, "ids": []})

    def test_large_tie_uses_compressed_result(self):
        from math import comb

        rows = [dict(id=str(i), score=1, amount=1) for i in range(10_000)]
        result = audit(dict(rows=rows, offset=100, limit=5000))
        self.assertEqual(result["possible_memberships"], comb(10_000, 5000))
        self.assertEqual(result["maximum"]["total"], 5000)
        json.dumps(result)
        with self.assertRaises(ValueError):
            audit(dict(rows=rows + [rows[0]], offset=100, limit=5000))

    def test_bad_inputs(self):
        row = {"id": "a", "score": 1, "amount": 4}
        for data in ({"offset": True, "limit": 1, "rows": []},
                     {"offset": 0, "limit": -1, "rows": []},
                     {"offset": 0, "limit": 1, "rows": [row, row]},
                     {"offset": 0, "limit": 1, "rows": [dict(row, amount=1.0)]}):
            with self.subTest(data=data), self.assertRaises(ValueError):
                audit(data)
