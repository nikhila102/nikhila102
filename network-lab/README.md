# Broadband latency monitor

Is a 48 ms response time unusual? At 3 a.m. it might signal a slowdown. During the evening rush it could be routine. This offline anomaly detection experiment compares one alert threshold with 24 hour-specific thresholds.

## Run locally

Python 3.10+ with the standard library only. From the repository root run

```sh
cd network-lab
python monitor.py --seed 42
python monitor.py --seed 42 --details
python -m unittest -v
```

The detailed report includes every alert and every injected slowdown, including misses. Hour 0 is midnight at the start of the test week. At hour 3 the hourly detector flags 47.51 ms against a 38.76 ms limit.

## Evaluation

Each simulation creates 28 days of hourly measurements. Evening latency rises by 24 ms from 17:00 through 21:00. Both methods fit only the first 21 days and freeze their limits. Each limit is the median plus three times the scaled median absolute deviation, a measure of typical variation that resists isolated spikes. A 1 ms minimum scale handles flat histories.

The final week includes four affected hours per day across quiet and busy periods. Scores count individual hours, so consecutive alerts can belong to one incident. To check sensitivity to random noise, aggregate seeds 0 through 99.

```sh
python -c 'from monitor import benchmark
runs = [benchmark(i) for i in range(100)]
for name in runs[0]:
    print(name, {k: sum(r[name][k] for r in runs) for k in runs[0][name]})'
```

| Simulation | Method | Affected hours detected | Missed | False alarms |
| --- | --- | ---: | ---: | ---: |
| Seed 42 | Global | 22 | 6 | 21 |
| Seed 42 | Hourly | 26 | 2 | 0 |
| 100 seeds | Global | 2,295 | 505 | 2,097 |
| 100 seeds | Hourly | 2,503 | 297 | 129 |

The hourly approach learns the evening rise and can flag smaller overnight changes. Its zero false alarms on seed 42 did not hold across runs. The simulation favors a predictable daily pattern and varies only noise across seeds. Real data may contain missing hours, changing schedules and incidents during training. This is a statistical baseline with no live network access.
