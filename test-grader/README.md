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

## Evaluate a coding assistant

1. Run `python grader.py` to print the exact task. Give only that prompt to your model. Keep the examples and grader out of its context.
2. Save the raw JSON array as `candidate.json`. The grader reads data only and never runs generated code.
3. Run `python grader.py --strict candidate.json`. Keep the model version, generation settings and raw output with each run. Compare equal test budgets and report invalid runs too.

## Read the result

Mutation testing means deliberately changing a rule and checking whether a test notices. For example, a customer who spends exactly $50 qualifies for free standard shipping. A buggy implementation requiring more than $50 passes both $10 and $60 examples. The focused suite checks $49.99 and $50 with express shipping to expose errors on both sides.

The grader checks each expected fee against the reference first. Wrong answers are reported separately and earn no credit. Each bug counts once. `first_detection` identifies the first correct example that exposes it, numbered from one. `missed` lists undetected changes. Strict mode exits 1 for missed bugs or incorrect answers, 2 for invalid input and 0 for a clean pass.

The six changes cover selected rules in one toy problem. A perfect score cannot establish general coding ability or prove that shipping software is correct.
