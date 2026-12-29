"""Evaluate reviewed SQL on synthetic library loans."""
import json
import sqlite3
import sys
from collections import Counter
from contextlib import closing
from pathlib import Path

CASES = {
    "example": [(1, "East", None), (2, "West", "2026-01-02")],
    "repeat": [(1, "East", None), (1, "East", None), (2, "West", None)],
    "mixed": [(1, "West", None), (1, "East", None), (3, "West", "2026-01-03")],
    "returned": [(4, "East", "2026-01-04")],
    "empty": [],
}

CANDIDATES = {
    "count_loans": "SELECT branch, COUNT(*) FROM loans WHERE returned IS NULL GROUP BY branch",
    "distinct": "SELECT branch, COUNT(DISTINCT member) FROM loans WHERE returned IS NULL GROUP BY branch",
    "subquery": """SELECT branch, COUNT(*) FROM
        (SELECT DISTINCT branch, member FROM loans WHERE returned IS NULL)
        GROUP BY branch ORDER BY branch DESC""",
}


def expected(rows):
    active = {(branch, member) for member, branch, date in rows if date is None}
    return sorted(Counter(branch for branch, _ in active).items())


def execute(sql, rows):
    with closing(sqlite3.connect(":memory:")) as db:
        db.execute("CREATE TABLE loans(member INTEGER NOT NULL, branch TEXT NOT NULL, returned TEXT)")
        db.executemany("INSERT INTO loans VALUES (?, ?, ?)", rows)
        db.execute("PRAGMA query_only=ON")
        db.set_progress_handler(lambda: 1, 100_000)
        return db.execute(sql).fetchmany(len(rows) + 1)


def grade(sql):
    failures = {}
    for name, rows in CASES.items():
        target = expected(rows)
        try:
            actual = execute(sql, rows)
            if Counter(actual) != Counter(target):
                failures[name] = {"expected": target, "actual_prefix": actual}
        except sqlite3.Error as error:
            failures[name] = {"error": str(error)}
    return {"passed": len(CASES) - len(failures), "total": len(CASES), "failures": failures}


if __name__ == "__main__":
    if len(sys.argv) > 1:
        result = grade(Path(sys.argv[1]).read_text(encoding="utf-8"))
        print(json.dumps(result, indent=2, default=repr))
        sys.exit(int(bool(result["failures"])))
    print(json.dumps({name: grade(sql) for name, sql in CANDIDATES.items()}, indent=2))
