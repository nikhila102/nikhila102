"""Grade structured release questions using version-specific evidence."""
import argparse
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def unique(pairs):
    if len(dict(pairs)) != len(pairs):
        raise ValueError("Duplicate JSON key")
    return dict(pairs)


def load(path):
    return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique)


def grade(version, field, answer, sources):
    evidence = {key: row[field] for key, row in sources.items()
                if row["version"] == version and field in row}
    values = set(evidence.values())
    state = "missing" if not values else "conflict" if len(values) > 1 else "known"
    if answer is None:
        outcome = "missed" if state == "known" else "correct_abstention"
    else:
        if (not isinstance(answer, list) or len(answer) != 2
                or not all(isinstance(x, str) and x.strip() for x in answer)):
            raise ValueError("Expected null or [value, source_id] with nonempty strings")
        value, source = answer
        if state != "known":
            outcome = "unjustified_answer"
        elif value not in values:
            outcome = "wrong_value"
        elif source not in evidence:
            outcome = "wrong_citation"
        else:
            outcome = "supported"
    return dict(state=state, evidence=evidence, answer=answer, outcome=outcome)


def evaluate(answers):
    data = load(ROOT / "cases.json")
    questions = data["questions"]
    if not isinstance(answers, dict) or answers.keys() != questions.keys():
        raise ValueError("Provide exactly one entry for each question ID")
    rows = {key: grade(*question, answers[key], data["sources"])
            for key, question in questions.items()}
    counts = Counter(r["outcome"] for r in rows.values())
    return dict(total=len(rows), passed=counts["supported"] + counts["correct_abstention"],
                counts=dict(counts), cases=rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("answers", nargs="?", type=Path, default=ROOT / "answers.json")
    parser.add_argument("--strict", action="store_true", help="Exit 1 on grading failures")
    args = parser.parse_args()
    try:
        report = evaluate(load(args.answers))
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    print(json.dumps(report, indent=2))
    if args.strict and report["passed"] != report["total"]:
        raise SystemExit(1)
