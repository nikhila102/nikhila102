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

## Compare two runs in a browser

From `release-evals`, generate a standalone HTML dashboard using only Python. Open the resulting file locally.

```sh
python compare.py --output demo.html
```

The scripted demo scores 2/6 on both sides. Example B fixes the timeout for version 2.0 but stops answering the version 1.0 question. The table shows both changes, each answer and its version-specific evidence. These examples illustrate how an unchanged total can hide a regression.

For two saved outputs from `run_local.py` (see below), put the baseline first.

```sh
python compare.py baseline.json candidate.json --output comparison.html
```

Use a new output filename each time. The comparison checks each prompt fingerprint against the current questions, sources and instructions, then grades the predictions again. It ignores saved scores. A change counts as an improvement or regression only when the pass status changes. Compare individual cells for changes between error types.

The dashboard includes predictions and source values. Keep it local. A matching fingerprint does not authenticate the run or guarantee identical model settings. Use the original JSON files to check settings. Six synthetic questions cannot establish general model reliability.

## Generate and grade with Ollama

Optional path for a machine with [Ollama](https://docs.ollama.com/api/generate) and a local instruction model already installed. Start Ollama locally with cloud features disabled. From the release-evals directory, choose an installed model tag from the list. Replace the example tag if necessary.

```sh
ollama list
python run_local.py qwen2.5:3b > run.json
```

The runner sends the fictional questions and source records to 127.0.0.1 on port 11434. It requests JSON and grades the returned predictions with the same rules as the saved-file workflow. No answer file is included in the prompt. The client never pulls models. Use a trusted local server because the server controls where inference happens.

Exit 0 means all cases passed. Exit 1 means a valid report contains grading failures. Exit 2 means the request or response failed validation or the service was unavailable. Check stderr before reading the redirected file in that case.

The output includes the requested model tag, generation settings, prompt fingerprint, predictions and case-level report. Keep the model ID from `ollama list` with your results because tags can change. A fixed seed cannot guarantee identical output across hardware or versions.

The automated integration tests send real HTTP requests to a temporary local server with scripted replies. They verify the workflow without measuring a language model's accuracy.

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
