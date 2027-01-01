import unittest
from itertools import product

from booking import Calendar, OUTCOMES, grade, run


class BookingTests(unittest.TestCase):
    def test_same_reply_different_state(self):
        unsafe = run(["lost_reply", "ok"], False)
        safe = run(["lost_reply", "ok"])
        self.assertEqual(unsafe["status"], safe["status"])
        self.assertTrue(grade(unsafe)["duplicate"])
        self.assertTrue(grade(safe)["success"])

    def test_all_replies_lost(self):
        result = run(["lost_reply"] * 3)
        self.assertEqual(result["trace"][-1][0], "lookup")
        self.assertTrue(grade(result)["success"])

    def test_no_delivery(self):
        result = run(["lost_request"] * 3)
        self.assertEqual(result["status"], "absent")
        self.assertFalse(grade(result)["success"])

    def test_stop_on_ack(self):
        self.assertEqual(len(run(["ok"] * 3)["trace"]), 1)

    def test_conflicting_request(self):
        calendar = Calendar(["ok", "ok"])
        calendar.reserve("id", "Monday")
        with self.assertRaises(ValueError):
            calendar.reserve("id", "Friday")
        self.assertEqual(calendar.records, {"id": "Monday"})

    def test_all_schedules(self):
        for faults in product(OUTCOMES, repeat=3):
            result = run(faults)
            delivered = any(x != "lost_request" for x in faults)
            self.assertEqual(len(result["records"]), int(delivered))
            self.assertEqual(grade(result)["success"], delivered)
