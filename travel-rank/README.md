# Next destination recommender

After someone browses Denver and Boulder, which cities should a travel app suggest? Compare a global popularity list with item-based collaborative filtering, a method that learns which cities people view together.

## Run locally

From the repository root with Python 3.10+ and no external packages, run

```sh
cd travel-rank
python rank.py
python -m unittest test_rank
```

## Experiment

Fit on 1,000 fictional three-city sessions (seed 42). For 500 independently generated sessions (seed 43), show only the first two cities and check whether the hidden third city appears in the recommendations. Both methods exclude seen cities.

| Method | First choice correct | Correct city in top three |
| --- | ---: | ---: |
| Popularity | 55/500 | 96/500 |
| Personalized | 207/500 | 413/500 |

The model counts each pair once per session and divides its count by the geometric mean of both cities' session counts. It sums these similarity scores across viewed cities. Ties use popularity then alphabetical order. Unknown histories fall back to popularity.

## Interpretation

The simulator usually draws all cities from one of four groups. With 25% probability it picks the final city outside the group. The model sees city names and sessions only, but this strong grouping favors similarity ranking. Repeated itineraries can occur across splits. These numbers describe the simulation only.

Try increasing the out-of-group probability in [rank.py](rank.py) and rerun the comparison to see how much the results depend on that assumption.
