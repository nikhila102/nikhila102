"""Offline latency monitoring on synthetic hourly network measurements."""
import argparse
import json
from random import Random
from statistics import median


def simulate(seed):
    rng = Random(seed)
    for t in range(28 * 24):
        day, hour = divmod(t, 24)
        peak = 17 <= hour <= 21
        latency = 32 + 24 * peak + rng.gauss(0, 3)
        # Repeat incidents across quiet and peak hours in the final week.
        incident = day >= 21 and hour in (3, 4, 19, 20)
        yield latency + incident * (10 + day % 4 * 3), incident


def fit(history, seasonal=True):
    """Estimate upper limits from complete days starting at midnight."""
    if len(history) < 24 or len(history) % 24:
        raise ValueError("Expected complete days of hourly history")
    limits = []
    for hour in range(24):
        values = history[hour::24] if seasonal else history
        center = median(values)
        deviation = median(abs(x - center) for x in values)
        # Convert median absolute deviation to a normal-scale estimate.
        limits.append(center + 3 * max(1.0, 1.4826 * deviation))
    return limits


def evaluate(rows, limits):
    hits = missed = false = 0
    events = []
    for t, (latency, incident) in enumerate(rows):
        limit = limits[t % 24]
        alert = latency > limit
        hits += alert and incident
        missed += incident and not alert
        false += alert and not incident
        if alert or incident:
            events.append(dict(hour=t, latency_ms=round(latency, 2),
                               limit_ms=round(limit, 2), alert=alert, incident=incident))
    return dict(detected=hits, missed=missed, false_alarms=false, events=events)


def benchmark(seed=42, details=False):
    rows = list(simulate(seed))
    split = 21 * 24
    history = [value for value, _ in rows[:split]]
    results = {}
    for name, seasonal in (("global", False), ("hourly", True)):
        report = evaluate(rows[split:], fit(history, seasonal))
        if not details:
            del report["events"]
        results[name] = report
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    print(json.dumps(benchmark(args.seed, args.details), indent=2))
