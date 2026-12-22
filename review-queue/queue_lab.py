"""Compare two ways to allocate a fixed daily review budget."""
import argparse
import json
from collections import defaultdict
from dataclasses import dataclass
from math import log
from random import Random


@dataclass(frozen=True)
class Event:
    day: int
    index: int
    signals: tuple[bool, ...]
    fraud: bool


def simulate(seed=42):
    rng = Random(seed)
    for day in range(30):
        for index in range(200):
            fraud = rng.random() < 0.05
            # High value, new device, rapid purchases, address mismatch.
            # High value becomes less informative in the last five days.
            rates = (0.75 if day < 25 else 0.2, 0.65, 0.55, 0.45)
            if not fraud:
                rates = (0.15, 0.2, 0.08, 0.1)
            yield Event(day, index, tuple(rng.random() < p for p in rates), fraud)


def fit(events):
    """Bernoulli naive Bayes log odds with add-one smoothing."""
    groups = [[e.signals for e in events if e.fraud == label]
              for label in (False, True)]
    if not all(groups):
        raise ValueError("training requires both classes")

    def likelihood(rows):
        return [(sum(column) + 1) / (len(rows) + 2) for column in zip(*rows)]

    negative, positive = map(likelihood, groups)
    prior = log(len(groups[1]) / len(groups[0]))

    def score(signals):
        return prior + sum(log(p / n if flag else (1 - p) / (1 - n))
                           for flag, p, n in zip(signals, positive, negative))

    return score


def select(events, score, budget):
    if budget < 1:
        raise ValueError("daily budget must be positive")
    days = defaultdict(list)
    for event in events:
        days[event.day].append(event)
    return [event for day in sorted(days)
            for event in sorted(days[day],
                                key=lambda e: (-score(e.signals), e.index))[:budget]]


def evaluate(events, score, budget):
    chosen = select(events, score, budget)
    hits = sum(e.fraud for e in chosen)
    total = sum(e.fraud for e in events)
    return dict(reviewed=len(chosen), caught=hits, missed=total - hits,
                false_alarms=len(chosen) - hits,
                precision=round(hits / len(chosen), 4) if chosen else None,
                recall=round(hits / total, 4) if total else None)


def benchmark(seed=42, budget=10):
    events = list(simulate(seed))
    model = fit([e for e in events if e.day < 20])
    report = {}
    for name, start in (("stable", 20), ("shifted", 25)):
        sample = [e for e in events if start <= e.day < start + 5]
        report[name] = {
            "high_value_first": evaluate(sample, lambda flags: flags[0], budget),
            "naive_bayes": evaluate(sample, model, budget),
        }
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--budget", type=int, default=10)
    args = parser.parse_args()
    if args.budget < 1:
        parser.error("daily budget must be positive")
    print(json.dumps(benchmark(args.seed, args.budget), indent=2))
