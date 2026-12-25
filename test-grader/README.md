# Can generated tests catch bugs?

Two suites each contain three correct examples. One finds two of six deliberately introduced shipping fee bugs. The other finds all six. This offline grader measures what an AI coding assistant's proposed tests would catch.

## Run the demo

Python 3.10+, standard library only. From the repository root run

```sh
cd test-grader
python grader.py basic.json
python grader.py --strict focused.json
python -m unittest -v
```

Both files are hand-written synthetic controls. No live model is required or benchmarked.

## Local generation and replay

From `test-grader`, try the fixed three-case evaluation offline first.

```sh
python generate.py --replay focused.json
python generate.py --replay basic.json
```

The focused control finds 6/6 bugs (exit 0). The basic control finds 2/6 (exit 1). Both are hand-written. Exit 1 also flags incorrect expected fees. Invalid responses, duplicate inputs, the wrong number of cases or connection errors exit 2.

For optional generation, start Ollama locally on port 11434 with cloud features disabled. Replace LOCAL_TAG below with an already installed local model from `ollama list` that supports structured output. No model download is performed by the script.

```sh
python generate.py --model LOCAL_TAG --seed 42 --save run42.json
python generate.py --replay run42.json
```

The runner sends the shipping rules and an output schema to the local server. It prints the request settings and saves the raw completed response before grading, even if the model produced invalid JSON. Use a fresh filename each time. Record the model ID and runtime version alongside the settings. A seed alone cannot guarantee identical generations. Replay scores the saved data without contacting Ollama.

The automated tests use a simulated local HTTP server. Neither control score measures live model performance.

## Evaluate a coding assistant

1. Run `python grader.py` to print the exact task. Give only that prompt to your model. Keep the examples and grader out of its context.
2. Save the raw JSON array as `candidate.json`. The grader reads data only and never runs generated code.
3. Run `python grader.py --strict candidate.json`. Keep the model version, generation settings and raw output with each run. Compare equal test budgets and report invalid runs too.

## Read the result

Mutation testing means deliberately changing a rule and checking whether a test notices. For example, a customer who spends exactly $50 qualifies for free standard shipping. A buggy implementation requiring more than $50 passes both $10 and $60 examples. The focused suite checks $49.99 and $50 with express shipping to expose errors on both sides.

The grader checks each expected fee against the reference first. Wrong answers are reported separately and earn no credit. Each bug counts once. `first_detection` identifies the first correct example that exposes it, numbered from one. `missed` lists undetected changes. Strict mode exits 1 for missed bugs or incorrect answers, 2 for invalid input and 0 for a clean pass.

The six changes cover selected rules in one toy problem. A perfect score cannot establish general coding ability or prove that shipping software is correct.
