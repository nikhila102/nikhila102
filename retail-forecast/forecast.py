"""Weekly replenishment experiment. Day zero is Monday."""
from random import Random
from statistics import mean

from sklearn.linear_model import Ridge


def simulate(days=364, seed=31):
    rng = Random(seed)
    promo = [int(rng.random() < .18) for _ in range(days)]
    demand = [max(0, round(35 + .04*d + 14*(d % 7 >= 5)
                           + 22*p + rng.gauss(0, 6))) for d, p in enumerate(promo)]
    return demand, promo


def features(day, promo):
    return [day / 7, int(day % 7 >= 5), promo[day]]


def predict(history, promo):
    start = len(history)
    if start < 7 or len(promo) < start + 7:
        raise ValueError("Need a week of history and promotions through forecast end")
    model = Ridge(alpha=1)
    model.fit([features(d, promo) for d in range(start)], history)
    future = [features(d, promo) for d in range(start, start + 7)]
    return [max(0, round(y)) for y in model.predict(future)]


def backtest(demand, promo, warmup=182):
    if warmup < 7 or len(demand) < warmup + 7 or len(demand) != len(promo):
        raise ValueError("Need aligned inputs and at least one complete test week")
    for start in range(warmup, len(demand) - 6, 7):
        estimates = predict(demand[:start], promo[:start + 7])
        for offset, estimate in enumerate(estimates):
            day = start + offset
            yield day, demand[day], demand[day - 7], estimate


def metrics(errors):
    return dict(mae=round(mean(map(abs, errors)), 2),
                bias=round(mean(errors), 2),
                unmet=sum(max(0, -e) for e in errors),
                surplus=sum(max(0, e) for e in errors))


if __name__ == "__main__":
    rows = list(backtest(*simulate()))
    print(len(rows), "test days")
    for col, name in [(2, "Last week"), (3, "Ridge")]:
        print(name, metrics([row[col] - row[1] for row in rows]))
