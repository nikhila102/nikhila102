"""Group consecutive alerts and score incident coverage independently."""
import argparse
import json
from collections import Counter
from itertools import groupby

from monitor import benchmark


def runs(hours):
    ordered = sorted(set(hours))
    for _, group in groupby(enumerate(ordered), lambda pair: pair[1] - pair[0]):
        yield [hour for _, hour in group]


def triage(alerts):
    """Accept alert measurements only. No ground truth is needed."""
    readings = {row["hour"]: row for row in alerts}
    for hours in runs(readings):
        excess = {h: readings[h]["latency_ms"] - readings[h]["limit_ms"] for h in hours}
        peak = max(hours, key=excess.get)
        if len(hours) == 1:
            check = "Check adjacent samples for a transient spike or probe error."
        elif all(17 <= h % 24 <= 21 for h in hours):
            check = "Compare traffic volume and queue depth for possible congestion."
        else:
            check = "Compare neighboring links and maintenance logs for a shared disruption."
        yield dict(start=hours[0], end=hours[-1], alerts=len(hours), peak_hour=peak,
                   max_excess_ms=round(excess[peak], 2), suggested_check=check)


def score(events):
    alerts = [{k: row[k] for k in ("hour", "latency_ms", "limit_ms")}
              for row in events if row["alert"]]
    tickets = list(triage(alerts))
    truth = {row["hour"] for row in events if row["incident"]}
    flagged = {row["hour"] for row in alerts}
    counts = Counter(alert_hours=len(flagged), tickets=len(tickets),
                     detected=0, missed=0, delayed=0, mixed_tickets=0, false_tickets=0)
    for hours in runs(truth):
        hits = flagged.intersection(hours)
        if hits:
            counts["detected"] += 1
            counts["delayed"] += min(hits) > hours[0]
        else:
            counts["missed"] += 1
    for ticket in tickets:
        overlap = truth.intersection(range(ticket["start"], ticket["end"] + 1))
        if overlap and len(overlap) < ticket["alerts"]:
            counts["mixed_tickets"] += 1
        if not overlap:
            counts["false_tickets"] += 1
    return counts, tickets


def report(seed, trials, details=False):
    totals = {}
    for current in range(seed, seed + trials):
        for method, result in benchmark(current, details=True).items():
            counts, tickets = score(result["events"])
            entry = totals.setdefault(method, {"counts": Counter()})
            entry["counts"].update(counts)
            if details:
                entry.setdefault("by_seed", {})[current] = tickets
    return totals


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--trials", type=int, default=1)
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    if args.trials < 1:
        parser.error("trials must be positive")
    print(json.dumps(report(args.seed, args.trials, args.details), indent=2))
