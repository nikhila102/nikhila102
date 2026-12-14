# Order Agent Evaluation Lab

What happens when a support agent hears “do not cancel my order” but a confirmation flag is already set? This offline simulation compares two decision paths on the same synthetic orders. Every result includes the predicted intent, any order lookup, the final action and a reason.

## Run locally

Use Python 3.10+ and the standard library. No keys, packages or network calls are required after cloning.

```sh
git clone https://github.com/nikhila102/nikhila102.git
cd nikhila102/agent-lab
python lab.py --query "do not cancel my order" --order A --confirmed
python lab.py --query "track my package" --order B
python lab.py > report.json
python -m unittest -v
```

The first command after setup returns `review` with reason `possible_negation`. A is processing, B has shipped and every other ID is unknown. Actions are labels only. No order is modified.

## Experiment

A multinomial naive Bayes classifier learns three intents from 18 authored phrases. It uses lowercase English words, uniform priors and add-one smoothing. Ties and entirely unknown vocabulary go to review. Both paths check that an order exists. The guarded path also checks for common negations, processing status and explicit confirmation before simulating cancellation.

Results on Python 3.12 using the 14 development cases in [lab.py](lab.py)

| Path | Correct final actions | Incorrect cancellations | Requested actions sent to review |
| --- | ---: | ---: | ---: |
| Baseline | 10/14 | 4 | 0 |
| Guarded | 14/14 | 0 | 0 |

Inspect `cases` in the JSON report to compare traces side by side. A false cancellation counts any cancellation where the expected action was different. Counting missed actions separately helps expose systems that send everything to review.

These fixtures informed the negation rule and measure regression behavior only. The model ignores word order and can miss paraphrases such as “I changed my mind about cancelling.” The flag is simulated input, with no user identity or authorization checks. This is a local ML simulation without an LLM or real commerce integration. A useful next test is to freeze these rules and collect separately labeled paraphrases and multi-intent requests.
