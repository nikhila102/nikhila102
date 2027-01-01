"""Offline evaluation of booking retries under ambiguous timeouts."""
import json
from itertools import product

OUTCOMES = ("ok", "lost_request", "lost_reply")


class Calendar:
    def __init__(self, faults):
        self.faults = iter(faults)
        self.records = {}

    def reserve(self, key, slot):
        outcome = next(self.faults)
        if outcome == "lost_request":
            raise TimeoutError
        if key in self.records and self.records[key] != slot:
            raise ValueError("Request key reused for a different slot")
        self.records[key] = slot
        if outcome == "lost_reply":
            raise TimeoutError
        return key


def run(faults, stable=True, request="lesson-42", slot="Tuesday 10am"):
    calendar = Calendar(faults)
    trace = []
    status = "unknown"
    for attempt in range(len(faults)):
        key = request if stable else f"{request}-{attempt}"
        try:
            calendar.reserve(key, slot)
        except TimeoutError:
            trace.append(("reserve", key, "timeout"))
        else:
            trace.append(("reserve", key, "acknowledged"))
            status = "confirmed"
            break
    if stable and status == "unknown":
        # This simulator guarantees an authoritative read after all writes settle.
        status = "confirmed" if calendar.records.get(request) == slot else "absent"
        trace.append(("lookup", request, status))
    return {"status": status, "trace": trace, "records": calendar.records}


def grade(result):
    count = len(result["records"])
    return {"duplicate": count > 1,
            "unknown": result["status"] == "unknown",
            "success": count == 1 and result["status"] == "confirmed"}


def evaluate(stable):
    scores = [grade(run(case, stable)) for case in product(OUTCOMES, repeat=3)]
    return {key: sum(s[key] for s in scores) for key in scores[0]}


if __name__ == "__main__":
    for stable in (False, True):
        print("Stable key" if stable else "Fresh keys", evaluate(stable))
        print(json.dumps(run(["lost_reply", "ok"], stable), indent=2))
