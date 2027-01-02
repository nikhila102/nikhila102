# Voice support transcript audit

Would you ship a transcription update that makes fewer word errors but swaps a parcel quantity and a unit number? This offline evaluator reports both overall word error rate and the calls that need numeric review.

## Run

From the repository root with Python 3.10+ and no external dependencies, run

```sh
cd transcript-audit
python audit.py
python -m unittest test_audit
```

## Reproduce the tradeoff

Both hand-written variants use the same six fictional calls with 25 reference words.

| Variant | Word edits | Word error rate | Calls with changed digits |
| --- | ---: | ---: | ---: |
| [Concise](concise.json) | 4 | 16% | 3 of 6 |
| [Verbose](verbose.json) | 9 | 36% | 0 of 6 |

Inspect call-3. The reference says “send 2 boxes to unit 7.” The concise transcript says “send 7 boxes to unit 2.” Checking the order of numbers catches this swap even though both digits are present.

## Evaluate another batch

Copy a sample JSON file, supply a unique string id, reference and transcript for each row, then run `python audit.py my_batch.json`. Use identical references across variants and synthetic examples only. The report lists affected IDs so you can review each error.

The scorer lowercases via case folding, splits on punctuation and whitespace except underscores, and computes the minimum number of word insertions, deletions and substitutions. It divides total edits by total reference words. A separate check compares digit groups in order, preserving leading zeros.

This is a constructed failure example. No audio or speech model was evaluated. Spelled-out numbers and formatting changes can trigger false alarms. Matching digits cannot guarantee the meaning is correct, especially when words like “cancel” are missing.
