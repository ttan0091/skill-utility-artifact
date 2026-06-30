"""Validate input.json and expected.json for SE05.

For each case:
  1. Spin up an in-memory SQLite DB
  2. Apply schema and seed_data
  3. Execute reference_sql
  4. Lex-sort actual and expected results
  5. Report any mismatches or SQL errors
"""

import json
import os
import sqlite3
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def _normalize(v):
    if isinstance(v, float):
        return round(v, 3)
    return v


def _lex(rows):
    return sorted(
        [[_normalize(v) for v in r] for r in rows],
        key=lambda r: [("" if v is None else str(v)) for v in r],
    )


def main() -> int:
    with open(os.path.join(HERE, "input.json")) as f:
        inputs = json.load(f)
    with open(os.path.join(HERE, "expected.json")) as f:
        expected = json.load(f)

    if len(inputs) != len(expected):
        print(f"FAIL: length mismatch — input has {len(inputs)}, expected has {len(expected)}")
        return 1

    by_id_expected = {c["id"]: c for c in expected}

    failures: list[str] = []
    passed = 0

    for case in inputs:
        cid = case["id"]
        if cid not in by_id_expected:
            failures.append(f"{cid}: missing in expected.json")
            continue
        ref_sql = by_id_expected[cid]["reference_sql"]

        conn = sqlite3.connect(":memory:")
        try:
            conn.executescript(case["schema"])
            conn.executescript(case["seed_data"])
            try:
                cur = conn.execute(ref_sql)
                rows = cur.fetchall()
            except sqlite3.Error as exc:
                failures.append(f"{cid}: SQL error -> {exc}\n  SQL: {ref_sql}")
                continue
        finally:
            conn.close()

        actual = _lex([list(r) for r in rows])
        want = _lex(case["expected_result"])

        if actual != want:
            failures.append(
                f"{cid}: result mismatch\n  expected: {want}\n  actual:   {actual}"
            )
            continue

        # Style checks on the reference SQL.
        if ref_sql.endswith(";"):
            failures.append(f"{cid}: reference_sql has trailing semicolon")
            continue
        if "--" in ref_sql or "/*" in ref_sql:
            failures.append(f"{cid}: reference_sql contains a comment")
            continue
        if "SELECT *" in ref_sql.upper():
            failures.append(f"{cid}: reference_sql uses SELECT *")
            continue

        passed += 1

    print(f"Passed: {passed}/{len(inputs)}")
    if failures:
        print("Failures:")
        for f in failures:
            print(f"  - {f}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
