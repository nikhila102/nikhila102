"""Offline freight planning with a human decision before simulated dispatch."""
import argparse
from dataclasses import dataclass
from heapq import heappop, heappush

# Directed lanes and fictional hours
LANES = {
    "Depot": {"West": 2, "East": 3, "Port": 1},
    "West": {"Hub": 1, "East": 2},
    "East": {"Hub": 2, "Port": 1},
    "Hub": {"East": 1, "Port": 2},
    "Port": {},
}


@dataclass(frozen=True)
class Plan:
    route: tuple[str, ...]
    hours: int


def plan(closed, deadline):
    """Uniform-cost search over (location, inspected) states."""
    queue = [(0, 0, ("Depot",), False)]
    visited = set()
    while queue:
        hours, hops, route, inspected = heappop(queue)
        node = route[-1]
        state = node, inspected
        if state in visited or hours > deadline:
            continue
        visited.add(state)
        if node == "Port":
            if inspected:
                return Plan(route, hours)
            continue
        for dest, duration in LANES[node].items():
            if (node, dest) not in closed:
                heappush(queue, (hours + duration, hops + 1, route + (dest,),
                                 inspected or dest == "Hub"))
    return None


def dispatch(read_closures, deadline, review, record):
    proposal = plan(read_closures(), deadline)
    if proposal is None:
        return "Escalated: no inspected route within deadline"
    if review(proposal) is not True:
        return "Declined"
    if plan(read_closures(), deadline) != proposal:
        return "Escalated: route changed, new review required"
    record(proposal)
    return "Simulated dispatch"


def confirm(proposal):
    print(" -> ".join(proposal.route), f"({proposal.hours} hours)")
    try:
        return input("Type APPROVE to simulate dispatch: ") == "APPROVE"
    except EOFError:
        return False


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--deadline", type=int, default=8, help="hours")
    parser.add_argument("--disruption", choices=["none", "early", "late"],
                        default="none", help="close West to Hub before or during review")
    args = parser.parse_args()
    blocked = {("West", "Hub")}
    snapshots = iter([blocked if args.disruption == "early" else set(),
                      blocked if args.disruption != "none" else set()])
    ledger = []
    print(dispatch(lambda: next(snapshots), args.deadline, confirm, ledger.append))
    print("Local records:", ledger)
