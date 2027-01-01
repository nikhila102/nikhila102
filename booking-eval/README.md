# Booking agent retry evaluation

A tutoring assistant books a Tuesday lesson. The calendar saves it but the reply disappears. The assistant retries and says “confirmed.” How many lessons are on the calendar?

## Run locally

Use Python 3.10+ from the repository root. No packages, accounts or API keys are needed.

```sh
cd booking-eval
python booking.py
python -m unittest test_booking
```

Read the two JSON traces. Both policies see a timeout followed by confirmation. The first creates two reservations. The second sends the same request identifier each time so the calendar recognizes the retry. This property is called idempotency.

## Evaluation

[The simulator](booking.py) enumerates all 27 three-attempt schedules using three outcomes per attempt. A request can disappear before saving, a reply can disappear after saving, or both can arrive. Attempts stop on acknowledgement. After repeated timeouts the stable policy also checks the stored reservation.

| Policy | Exactly one booking and confirmed | Duplicate bookings (cases) | Unknown status |
| --- | ---: | ---: | ---: |
| New identifier per attempt | 13 | 10 | 8 |
| Stable identifier plus lookup | 26 | 0 | 0 |

The grader checks stored records independently of the assistant's answer. Columns can overlap. When every request disappears, the stable policy correctly reports absence and earns no success. To isolate the effect of retries, compare duplicate counts. The final lookup changes only what the assistant can report.

## Limits

This evaluates scripted tool behavior in memory. No language model or real calendar is involved. Schedules share prefixes when attempts stop early, so counts are test coverage, not production probabilities. The calendar assumes unique identifiers per logical booking, atomic writes and immediate visibility after writes settle. With delayed writes, a missing record could still mean pending.
