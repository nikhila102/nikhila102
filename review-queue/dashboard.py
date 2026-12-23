"""Generate a self-contained dashboard from the same seeded benchmark."""
import argparse
import json
from pathlib import Path

from queue_lab import benchmark


def render(seed=42):
    results = {n: benchmark(seed, n) for n in (5, 10, 15, 20, 30, 50)}
    template = Path(__file__).with_name("dashboard.html.in").read_text(encoding="utf8")
    return template.replace("@SEED@", str(int(seed))).replace("@DATA@", json.dumps(results))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--output", default="review.html")
    args = parser.parse_args()
    page = render(args.seed)
    try:
        with open(args.output, "x", encoding="utf8") as out:
            out.write(page)
    except FileExistsError:
        parser.error("Choose a new output filename")
