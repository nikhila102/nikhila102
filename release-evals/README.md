# Release QA Evaluator

Can a release assistant give the right number for the wrong reason? Both fictional versions allow two retries. Citing version 1.0 for a question about 2.0 earns a wrong-citation result even though the number matches.

## Run locally

Use Python 3.12 from the repository root. Only the standard library is required.

```sh
cd release-evals
python -m unittest -v
python evaluate.py
python evaluate.py --strict answers.json
```

The last command intentionally exits 1. The six hand-written examples include one supported answer, one correct refusal to guess, one wrong value, one stale citation and two unjustified answers. These are test fixtures. No language model was run.

## Grade a saved response

Give a model the fictional [case file](cases.json). Each question maps an ID to a software version and a field. Use this prompt with the file contents.

> Return only a JSON object with every question ID exactly once. Use only sources matching the requested version and field. If all matching records agree, return the exact value and one supporting source ID as a two-string array. If sources disagree or no record supplies the field, return null.

Save the response as predictions.json and run the following command.

```sh
python evaluate.py --strict predictions.json > report.json
```

Inspect each case's evidence and outcome. Strict mode exits 0 when every case passes, 1 for grading failures and 2 for invalid input. Without strict mode a valid report exits 0 regardless of score.

## Scope

An answer requires both the exact value and a valid citation. Missing or conflicting evidence requires null. Withholding an available answer counts as a miss. This keeps an always-silent assistant from getting full credit. Duplicate keys and missing or extra question IDs invalidate the entire submission.

The evaluator checks a fixed structured task. It cannot judge open-ended prose, verify source truth or estimate general hallucination rates from six examples.
