"""Grade generated test data against a synthetic shipping fee contract."""
import argparse
import json
from pathlib import Path

PROMPT = """Generate up to 30 distinct tests as a JSON array of objects with
integer subtotal (0..10000 cents), boolean member, boolean express and integer
expected (shipping cents). Standard shipping costs 500 cents, waived for
members OR subtotals of at least 5000 cents. Express always adds 300 cents.
Target boundary conditions and interactions. Return JSON only."""


def fee(subtotal, member, express):
    base = 0 if member or subtotal >= 5000 else 500
    return base + 300 * express


# Each alternative deliberately changes one business rule.
BUGS = {
    "strict_threshold": lambda s, m, e: (0 if m or s > 5000 else 500) + 300 * e,
    "early_waiver": lambda s, m, e: (0 if m or s >= 4999 else 500) + 300 * e,
    "ignored_member": lambda s, m, e: fee(s, False, e),
    "free_express_for_members": lambda s, m, e: fee(s, m, e and not m),
    "free_express_over_threshold": lambda s, m, e: fee(s, m, e and s < 5000),
    "missing_standard_on_express": lambda s, m, e: 300 if e else fee(s, m, e),
}


def grade(rows):
    if type(rows) is not list or not 1 <= len(rows) <= 30:
        raise ValueError("Provide an array of 1 to 30 cases")
    seen, caught, errors = set(), {}, []
    for i, row in enumerate(rows, 1):
        if type(row) is not dict or set(row) != {"subtotal", "member", "express", "expected"}:
            raise ValueError(f"Case {i}: invalid fields")
        s, m, e, expected = (row[k] for k in ("subtotal", "member", "express", "expected"))
        if (type(s) is not int or not 0 <= s <= 10000 or type(expected) is not int
                or type(m) is not bool or type(e) is not bool):
            raise ValueError(f"Case {i}: invalid types or subtotal")
        inputs = s, m, e
        if expected != fee(*inputs):
            errors.append({"case": i, "correct": fee(*inputs)})
            continue
        seen.add(inputs)
        for name, buggy in BUGS.items():
            if buggy(*inputs) != expected:
                caught.setdefault(name, i)
    return dict(unique_correct=len(seen), wrong_answers=errors, first_detection=caught,
                missed=sorted(BUGS.keys() - caught.keys()), score=f"{len(caught)}/{len(BUGS)}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("suite", nargs="?", type=Path)
    parser.add_argument("--strict", action="store_true", help="Fail on wrong answers or missed bugs")
    args = parser.parse_args()
    if args.suite is None:
        if args.strict:
            parser.error("Supply a suite")
        print(PROMPT)
        parser.exit()
    try:
        report = grade(json.loads(args.suite.read_text(encoding="utf8")))
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
    print(json.dumps(report, indent=2))
    if args.strict and (report["wrong_answers"] or report["missed"]):
        raise SystemExit(1)
