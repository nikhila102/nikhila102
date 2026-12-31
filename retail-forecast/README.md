# Retail demand forecasting

How many units of a perishable product should a store prepare each day next week? Compare repeating last week's quantities with Ridge regression, a linear model that penalizes large coefficients.

## Reproduce the experiment

From the repository root using Python 3.12 on macOS or Linux, run

```sh
cd retail-forecast
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest test_forecast
python forecast.py
```

## Results on synthetic demand

| Method | Mean absolute error per day | Average signed error | Unmet units | Surplus units |
| --- | ---: | ---: | ---: | ---: |
| Repeat last week | 11.64 | -0.33 | 1,089 | 1,029 |
| Ridge | 5.09 | -0.31 | 492 | 435 |

Both methods slightly underpredict on average. Signed errors hide days when shortages and excess cancel out. Absolute error counts both.

## How the comparison works

- Generate 364 days with seed 31. Start with 26 weeks of history, then forecast seven days at a time for 26 weeks. Refit each Monday using only previous demand. The [tests](test_forecast.py) change future sales to check that they cannot affect the current forecast.
- Use time, weekend status and scheduled promotions. The [simulator](forecast.py) uses the same factors plus random noise, which favors the model. The baseline has no promotion information.
- Assume each day's stock equals its forecast. Leftovers expire and shortages are lost. The simulation assumes true demand is observable even on sold-out days.

These are illustrative unit counts. Real operations would need observed data, stockout adjustments and cost estimates. To challenge the model, change promotion effects halfway through the simulated year and compare errors before and after the change.
