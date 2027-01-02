"""Compare transcript accuracy with exact digit preservation."""
import json
import re
import sys
from pathlib import Path


def tokens(text):
    return re.findall(r"\w+", text.casefold())


def distance(a, b):
    """Minimum word insertions, deletions and substitutions."""
    prev = list(range(len(b) + 1))
    for i, word in enumerate(a, 1):
        row = [i]
        for j, other in enumerate(b, 1):
            row.append(min(prev[j] + 1, row[-1] + 1,
                           prev[j - 1] + (word != other)))
        prev = row
    return prev[-1]


def digits(text):
    return re.findall(r"\d+", text)


def audit(cases):
    words = errors = 0
    flagged = []
    seen = set()
    for case in cases:
        key = case["id"]
        if not key or key in seen:
            raise ValueError("Each row needs a unique nonempty ID")
        seen.add(key)
        ref, hyp = case["reference"], case["transcript"]
        a, b = tokens(ref), tokens(hyp)
        words += len(a)
        errors += distance(a, b)
        if digits(ref) != digits(hyp):
            flagged.append(key)
    if not words:
        raise ValueError("Need at least one reference word")
    return dict(cases=len(seen), words=words, edits=errors,
                word_error_pct=round(100 * errors / words, 2),
                digit_mismatches=flagged)


if __name__ == "__main__":
    paths = sys.argv[1:] or ["concise.json", "verbose.json"]
    for path in paths:
        print(path, json.dumps(audit(json.loads(Path(path).read_text(encoding="utf-8")))))
