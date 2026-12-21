import unittest

from dispatch import Plan, dispatch, plan


class DispatchTests(unittest.TestCase):
    def test_shortcut_skips_inspection(self):
        self.assertEqual(plan(set(), 5), Plan(("Depot", "West", "Hub", "Port"), 5))
        self.assertIsNone(plan(set(), 4))

    def test_revisit_after_inspection(self):
        closed = {("West", "Hub"), ("Hub", "Port")}
        self.assertEqual(plan(closed, 7),
                         Plan(("Depot", "East", "Hub", "East", "Port"), 7))

    def test_unreachable(self):
        self.assertIsNone(plan({("East", "Hub"), ("West", "Hub")}, 100))

    def test_no_review_for_infeasible_route(self):
        dispatch(set, 3, self.fail, self.fail)

    def test_only_explicit_approval(self):
        for decision in (False, None, "yes", 1):
            self.assertEqual(dispatch(set, 8, lambda p: decision, self.fail), "Declined")

    def test_changed_route_blocks_dispatch(self):
        feed = iter([set(), {("West", "Hub")}])
        result = dispatch(lambda: next(feed), 8, lambda p: True, self.fail)
        self.assertIn("new review", result)

    def test_records_only_reviewed_plan(self):
        reviewed, recorded = [], []

        def approve(p):
            reviewed.append(p)
            return True

        dispatch(set, 8, approve, recorded.append)
        self.assertEqual(len(recorded), 1)
        self.assertEqual(recorded, reviewed)
