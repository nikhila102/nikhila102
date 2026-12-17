# Inference Batching Lab

How long should a model server wait to group incoming requests? Replay the same synthetic traffic through five policies and inspect every dispatch. This offline Python simulator uses an illustrative timing formula. It runs without a GPU, model weights or API access.

## Reproduce

From the repository root with Python 3.12 and the standard library, run

```sh
cd inference-lab
python -m unittest -v
python simulate.py
python simulate.py --seed 17 --trace
```

The default seed is 42. The trace identifies each batch by the zero-based index of its first request and its size. Start and finish times are simulated milliseconds.

## Example experiment

Python 3.12.16, seed 42, 200 requests, 150 ms response target

| Batch limit | Wait window (ms) | Requests/s | 95th percentile (ms) | Over target |
| ---: | ---: | ---: | ---: | ---: |
| 1 | 0 | 41.33 | 2062 | 162 |
| 4 | 0 | 62.61 | 575 | 155 |
| 4 | 10 | 65.43 | 490.04 | 154 |
| 8 | 10 | 73.31 | 293.32 | 87 |
| 8 | 40 | 72.61 | 304 | 81 |

With eight slots, waiting up to 40 ms led to six fewer missed targets than waiting 10 ms. However, the time by which 95% of requests finished increased by 10.68 ms. Both measures include queueing. Throughput covers the interval from the first arrival through the final completion.

## Assumptions

- Arrival gaps are sampled uniformly from 1, 3, 8 and 40 ms. Output lengths are sampled from 4, 8, 16 and 64 tokens.
- One worker serves requests in arrival order. It starts when the batch fills or the oldest request's window expires, whichever comes first, subject to worker availability.
- Every request in a batch finishes together. Duration in milliseconds is `5 + longest_length * (1 + 0.08 * (batch_size - 1))`. Padded tokens count unused positions when shorter outputs share the longest output's allocation.
- The formula excludes input processing, memory limits and streaming. Results describe this queue model only. Measure actual hardware before using these settings for deployment.
