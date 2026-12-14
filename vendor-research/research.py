"""Compare synthetic vendor specifications with source-level evidence."""
import argparse
import json
import math
import re
from collections import Counter

# Source ID, vendor, excerpt. All vendor records are fictional.
DOCS = [
    ("A1", "Aster", "Cloud storage capacity: 200 GB"),
    ("A2", "Aster", "Monthly subscription price: 35 USD"),
    ("B1", "Birch", "Cloud storage capacity: 150 GB"),
    ("B2", "Birch", "Monthly subscription price: 20 USD"),
    ("B3", "Birch", "Monthly subscription price: 25 USD"),
    ("C1", "Cedar", "Monthly subscription price: 15 USD"),
    ("C2", "Cedar", "Backup storage capacity: 300 GB"),
]


def words(text):
    return re.findall("[a-z0-9]+", text.lower())


def rank(query, docs):
    """Rank field names by BM25, retaining all positive matches."""
    fields = [Counter(words(row[2].partition(":")[0])) for row in docs]
    avg = sum(f.total() for f in fields) / max(len(fields), 1)
    df = Counter(term for field in fields for term in field)
    hits = []
    for row, field in zip(docs, fields):
        score = 0
        for term in sorted(set(words(query)) & field.keys()):
            weight = math.log(1 + (len(fields) - df[term] + .5) / (df[term] + .5))
            score += weight * field[term] * 2.2 / (
                field[term] + 1.2 * (.25 + .75 * field.total() / avg))
        if score:
            hits.append((score, row))
    return sorted(hits, key=lambda hit: (-hit[0], hit[1][0]))


def compare(query, docs=DOCS):
    if not words(query):
        raise ValueError("Enter a field name")
    if len({row[0] for row in docs}) != len(docs):
        raise ValueError("Source IDs must be unique")
    hits = rank(query, docs)
    result = {}
    for vendor in sorted({row[1] for row in docs}):
        evidence = []
        for score, (source, name, quote) in hits:
            key, _, value = quote.partition(":")
            if name == vendor and set(words(key)) == set(words(query)) and value.strip():
                evidence.append(dict(source=source, quote=quote, score=round(score, 4)))
        values = {e["quote"].split(":", 1)[1].strip() for e in evidence}
        status = "missing" if not values else "matched" if len(values) == 1 else "conflict"
        result[vendor] = dict(status=status, value=next(iter(values)) if len(values) == 1
                              else None, evidence=evidence)
    return {"candidates": [row[0] for _, row in hits], "vendors": result}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("field")
    args = parser.parse_args()
    try:
        print(json.dumps(compare(args.field), indent=2))
    except ValueError as error:
        parser.error(str(error))
