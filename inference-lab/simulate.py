"""Offline static batching simulator. All times are synthetic milliseconds."""
import argparse
import json
import math
import random


def workload(seed=42, count=200):
    rng = random.Random(seed)
    arrival = 0
    rows = []
    for i in range(count):
        arrival += rng.choice([1, 3, 8, 40])
        rows.append((arrival, rng.choice([4, 8, 16, 64])))
    return rows


def simulate(rows, limit, wait_ms, target_ms=150):
    if any(type(v) is not int for row in rows for v in row):
        raise ValueError("Use integer arrival times and token counts")
    if not rows or any(t < 0 or n <= 0 for t, n in rows) or rows != sorted(rows, key=lambda r: r[0]):
        raise ValueError("Expected nonempty chronological requests with positive lengths")
    if limit < 1 or wait_ms < 0 or target_ms < 1:
        raise ValueError("Invalid batching settings")
    free = index = 0
    trace = []
    while index < len(rows):
        # A busy worker can outlast the oldest request's collection window.
        first = rows[index][0]
        last = index + limit - 1
        deadline = first + wait_ms
        if last < len(rows):
            deadline = min(deadline, rows[last][0])
        start = max(free, deadline)
        end = index + 1
        while end < min(index + limit, len(rows)) and rows[end][0] <= start:
            end += 1
        batch = rows[index:end]
        longest = max(n for _, n in batch)
        free = start + 5 + longest * (1 + 0.08 * (len(batch) - 1))
        trace.append(dict(first_index=index, size=len(batch), start=start, finish=free,
                          padded_tokens=longest * len(batch) - sum(n for _, n in batch)))
        index = end

    latency = sorted(b["finish"] - rows[i][0] for b in trace
                     for i in range(b["first_index"], b["first_index"] + b["size"]))
    return dict(limit=limit, wait_ms=wait_ms, requests=len(rows), batches=len(trace),
                requests_per_second=round(1000 * len(rows) / (free - rows[0][0]), 2),
                p95_ms=round(latency[math.ceil(.95 * len(rows)) - 1], 2),
                over_target=sum(t > target_ms for t in latency),
                padded_tokens=sum(b["padded_tokens"] for b in trace), trace=trace)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--trace", action="store_true")
    args = parser.parse_args()
    requests = workload(args.seed)
    results = [simulate(requests, size, wait) for size, wait in
               [(1, 0), (4, 0), (4, 10), (8, 10), (8, 40)]]
    if not args.trace:
        for result in results:
            del result["trace"]
    print(json.dumps(results, indent=2))
