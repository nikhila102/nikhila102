# Text-to-SQL evaluation lab

Can a coding assistant's SQL pass a sample and still overcount borrowers? Run three hand-written candidate answers against five synthetic library databases. No model, API key or network access required.

## Try it

From the repository root with Python 3.10+ and standard SQLite support, run

```sh
cd sql-eval
python grade.py
python -m unittest
```

## Prompt for a coding assistant

> Given SQLite table loans(member INTEGER NOT NULL, branch TEXT NOT NULL, returned TEXT), return each branch with outstanding loans and its number of unique active borrowers. Each row represents one loan. NULL returned means still outstanding. A member can borrow at multiple branches. Return only a single SELECT with branch and count, in that order.

Review the response and save just the SQL in answer.sql. Run `python grade.py answer.sql`. Exit code 0 means all cases passed. A mismatch or SQL error gives code 1. Only run trusted, reviewed queries. The in-memory database, query-only setting and instruction limit do not provide a security sandbox.

## Reading the results

The example has one open loan per active borrower. All three queries pass it. In the repeat case one East member has two open loans. Counting loans reports two people and scores 4/5. Both distinct-member solutions score 5/5.

The grader computes answers independently using Python sets. It compares rows in any order while preserving duplicates. Results are capped at one more row than the number of loans, enough to detect excess rows. The remaining cases cover a shared borrower across branches, returned loans only and an empty database.

These fixtures test one question. Passing them cannot establish correctness on every dataset or measure a model's general accuracy.
