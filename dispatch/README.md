# Freight Dispatch Planner

A one-hour shortcut goes straight to the port. Every shipment needs inspection at the hub. Can the planner meet the deadline without skipping inspection or silently switching an approved route?

## Try it

Use Python 3.10+ from the repository root. No packages, network or keys required.

```sh
cd dispatch
python dispatch.py
python dispatch.py --disruption early
python dispatch.py --disruption late
python dispatch.py --deadline 4
python -m unittest -v
```

Type `APPROVE` when prompted. Any other response declines. Compare these synthetic scenarios with the printed local records.

| Scenario | Expected outcome with approval |
| --- | --- |
| Normal | West to Hub, 5 hours total, one record |
| West to Hub closes before planning | East to Hub, 7 hours total, one record |
| Same closure during review | Original 5-hour plan invalidated, zero records |
| Four-hour deadline | No feasible route, zero records and no prompt |

## How it works

The agent reads lane closures, searches for a route, requests review and checks the latest plan again before recording it. If the plan changes, restart with the updated closures for fresh approval.

Uniform-cost search explores the quickest partial routes first and breaks ties by fewer legs then alphabetical route order. Tracking both location and inspection status lets a truck revisit East after inspection. With positive travel times the first valid arrival is optimal for that snapshot.

This is classical AI planning with scripted closure feeds and an in-memory ledger. It uses no language model and sends no shipments. A real integration would need authenticated reviewers and an atomic check and write to handle changes after the final read.
