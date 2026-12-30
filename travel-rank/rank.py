"""Offline next-destination recommendations from anonymous sessions."""
from collections import Counter
from itertools import combinations
from math import sqrt
from random import Random

GROUPS = [
    "Seattle Portland Vancouver Victoria".split(),
    "Boston Philadelphia Washington Baltimore".split(),
    "Denver Boulder Aspen Vail".split(),
    "Miami Tampa Orlando Jacksonville".split(),
]
PLACES = sum(GROUPS, [])


def sessions(n, seed):
    rng = Random(seed)
    for _ in range(n):
        group = rng.choice(GROUPS)
        a, b, c = rng.sample(group, 3)
        if rng.random() < 0.25:
            c = rng.choice([x for x in PLACES if x not in group])
        yield a, b, c


class Ranker:
    def __init__(self, history):
        self.views = Counter()
        self.pairs = Counter()
        for session in history:
            unique = sorted(set(session))
            self.views.update(unique)
            self.pairs.update(combinations(unique, 2))

    def similarity(self, a, b):
        product = self.views[a] * self.views[b]
        return self.pairs[tuple(sorted((a, b)))] / sqrt(product) if product else 0

    def recommend(self, seen, personalized=True, k=3):
        seen = set(seen)

        def key(place):
            score = sum(self.similarity(place, x) for x in sorted(seen)) if personalized else 0
            return -score, -self.views[place], place

        return sorted(self.views.keys() - seen, key=key)[:k]


def evaluate(model, cases, personalized):
    hits = Counter()
    for *prefix, target in cases:
        results = model.recommend(prefix, personalized)
        if target in results:
            hits[results.index(target) + 1] += 1
    return {"top1": hits[1], "top3": sum(hits.values()), "sessions": len(cases)}


if __name__ == "__main__":
    model = Ranker(sessions(1000, 42))
    test = list(sessions(500, 43))
    print("After Denver and Boulder:", model.recommend(["Denver", "Boulder"]))
    print("Popularity", evaluate(model, test, False))
    print("Personalized", evaluate(model, test, True))
