import unittest

from incidents import report, score, triage


def event(hour, alert=True, incident=True, latency=55):
    return dict(hour=hour, alert=alert, incident=incident, latency_ms=latency, limit_ms=50)


class IncidentTests(unittest.TestCase):
    def test_midnight_and_gap(self):
        tickets = list(triage([event(24), event(23), event(26)]))
        self.assertEqual([(t["start"], t["end"]) for t in tickets], [(23, 24), (26, 26)])

    def test_peak_and_check(self):
        ticket, = triage([event(18), event(19, latency=67)])
        self.assertEqual((ticket["peak_hour"], ticket["max_excess_ms"]), (19, 17))
        self.assertIn("congestion", ticket["suggested_check"])

    def test_late_missed_false(self):
        counts, tickets = score([event(1, False), event(2), event(5, False),
                                 event(9, incident=False), event(10, incident=False)])
        self.assertEqual(counts, dict(alert_hours=3, tickets=2, detected=1,
                                      missed=1, delayed=1, mixed_tickets=0, false_tickets=1))
        self.assertEqual(tickets[0]["start"], 2)

    def test_truth_cannot_change_ticket(self):
        self.assertEqual(score([event(3)])[1], score([event(3, incident=False)])[1])

    def test_one_ticket_can_overlap_two_incidents(self):
        counts, _ = score([event(1), event(2, incident=False), event(3)])
        self.assertEqual(counts["mixed_tickets"], 1)
        self.assertEqual((counts["tickets"], counts["detected"]), (1, 2))

    def test_trials_keep_separate_weeks(self):
        for entry in report(0, 2).values():
            counts = entry["counts"]
            self.assertEqual(counts["detected"] + counts["missed"], 28)
