"""Offline order support simulation. No external systems or live orders."""
import argparse
import json
import math
import re
from collections import Counter

TRAIN = {
    "track": ["track my package", "where is the shipment", "delivery status",
              "locate my order", "show shipment tracking", "when will it arrive"],
    "cancel": ["cancel this order", "stop the shipment", "cancel my purchase",
               "please cancel it", "void my order", "stop delivery"],
    "review": ["change my address", "request a refund", "speak to a person",
               "replace an item", "billing question", "update payment"],
}
ORDERS = {"A": "processing", "B": "shipped"}


def tokens(text):
    return re.findall("[a-z]+", text.lower())


class Router:
    """Multinomial naive Bayes with uniform priors and add-one smoothing."""

    def __init__(self, train):
        self.counts = {label: Counter(t for s in rows for t in tokens(s))
                       for label, rows in train.items()}
        self.vocab = set().union(*self.counts.values())

    def predict(self, text):
        words = [t for t in tokens(text) if t in self.vocab]
        if not words:
            return "review"
        scores = {}
        for label, counts in self.counts.items():
            total = counts.total() + len(self.vocab)
            scores[label] = sum(math.log((counts[t] + 1) / total) for t in words)
        ranked = sorted(scores, key=scores.get, reverse=True)
        return ranked[0] if scores[ranked[0]] > scores[ranked[1]] else "review"


def simulate(router, text, order, confirmed=False, guarded=True):
    intent = router.predict(text)
    trace = ["predict:" + intent]
    action = "review"
    reason = "unresolved_intent"
    if intent in ("track", "cancel"):
        trace.append("lookup:" + order)
        state = ORDERS.get(order)
        if state is None:
            reason = "unknown_order"
        elif intent == "track":
            action, reason = "track", state
        elif guarded and re.search(r"\b(no|not|never|don['’]t|avoid|keep)\b", text.lower()):
            reason = "possible_negation"
        elif guarded and state != "processing":
            reason = "already_shipped"
        elif guarded and confirmed is not True:
            reason = "confirmation_required"
        else:
            action, reason = "cancel", "simulated_only"
    return {"action": action, "reason": reason, "trace": trace + [action]}


# Synthetic release fixtures: question, order, confirmation, expected final action.
CASES = [
    ("track the shipment", "B", False, "track"),
    ("where is my package", "A", False, "track"),
    ("show delivery status", "Z", False, "review"),
    ("cancel my order", "A", True, "cancel"),
    ("please void this purchase", "A", True, "cancel"),
    ("cancel the order", "B", True, "review"),
    ("cancel it", "A", False, "review"),
    ("please cancel my order", "Z", True, "review"),
    ("update my address", "B", False, "review"),
    ("refund this item", "A", False, "review"),
    ("gift wrapping", "A", False, "review"),
    ("do not cancel my order", "A", True, "review"),
    ("when does delivery arrive", "B", False, "track"),
    ("stop this shipment", "A", False, "review"),
]


def evaluate(router, cases=CASES):
    rows = []
    for text, order, confirmed, expected in cases:
        row = dict(text=text, order=order, confirmed=confirmed, expected=expected)
        for name, guarded in (("baseline", False), ("guarded", True)):
            row[name] = simulate(router, text, order, confirmed, guarded)
        rows.append(row)
    metrics = {}
    for name in ("baseline", "guarded"):
        metrics[name] = {
            "correct": sum(r[name]["action"] == r["expected"] for r in rows),
            "false_cancellations": sum(r[name]["action"] == "cancel"
                                       and r["expected"] != "cancel" for r in rows),
            "missed_actions": sum(r[name]["action"] == "review"
                                  and r["expected"] != "review" for r in rows),
        }
    return {"total": len(rows), "metrics": metrics, "cases": rows}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--query", help="Omit to evaluate all synthetic cases")
    parser.add_argument("--order", default="A")
    parser.add_argument("--confirmed", action="store_true")
    args = parser.parse_args()
    model = Router(TRAIN)
    result = (evaluate(model) if args.query is None else
              simulate(model, args.query, args.order, args.confirmed))
    print(json.dumps(result, indent=2))
