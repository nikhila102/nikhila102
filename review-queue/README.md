# Fraud Review Queue

If analysts can check only 10 of 200 transactions each day, which should they see first?

## Reproduce the experiment

From the repository root with Python 3.10+ and no dependencies or network access required:

```sh
cd review-queue
python queue_lab.py --seed 42 --budget 10
python -m unittest -v
```

Try changing the budget to 20. Compare the share of selected transactions that are fraud (precision) with the share of all fraud selected (recall). A null metric means its denominator was zero.

## Interactive dashboard

From `review-queue`, run `python dashboard.py --seed 42` and open the generated `review.html` in a browser with JavaScript enabled. The page works offline. Use `--output another.html` for a fresh report because existing files are protected.

Choose a daily review limit and switch between original and changed fraud patterns. Each choice uses the same generated transactions for that seed. The colored bars show the fraction of reviews that found fraud.

Try the changed pattern at 10 and 20 reviews per day. In five simulated days the extra 50 reviews find four additional fraud cases (23 to 27) and add 46 false alarms (27 to 73). This illustrates the workload trade-off under a fixed model.

## Design

Generate 6,000 fictional transactions over 30 days. Train a Bernoulli naive Bayes classifier on the first 20 days. It learns how often four yes/no signals appear in each class and combines their evidence to rank transactions. The baseline prioritizes high-value transactions. Both break ties by arrival order and select a separate batch each day.

Freeze the model and test on two consecutive five-day windows. In the second window the chance that a fraudulent transaction is high value drops from 75% to 20%.

| Window | Ranking | Fraud selected / total | False alarms | Precision |
| --- | --- | ---: | ---: | ---: |
| Stable | High value | 12 / 58 | 38 | 24% |
| Stable | Model | 31 / 58 | 19 | 62% |
| Changed | High value | 1 / 54 | 49 | 2% |
| Changed | Model | 23 / 54 | 27 | 46% |

These are results for the command above. The model still missed 31 cases after the change. The generator draws signals independently within each class, which favors this model. Real signals can overlap, labels can arrive late and review costs vary. This simulation measures ranking quality only. It makes no account decisions or estimates of money saved.
