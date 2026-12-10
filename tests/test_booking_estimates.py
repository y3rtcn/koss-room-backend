from datetime import date, datetime
from unittest import TestCase

from analytics.reservation_estimates import KST, analyze_bookings


class BookingEstimateTests(TestCase):
    def run_analysis(self, rows):
        return analyze_bookings(rows, date(2030, 1, 2), space_id=2, capacity=7,
                                now=datetime(2030, 1, 2, 9, tzinfo=KST))

    def row(self, start, end, count):
        return {"starts_at": datetime.fromisoformat(start),
                "ends_at": datetime.fromisoformat(end), "expected_count": count}

    def test_people_without_accounts_count_and_overbooking_not_clipped(self):
        rows = [self.row("2030-01-02T13:00:00+09:00", "2030-01-02T15:00:00+09:00", 4),
                self.row("2030-01-02T14:00:00+09:00", "2030-01-02T16:00:00+09:00", 5)]
        result = self.run_analysis(rows)
        self.assertEqual(result["recommendations"][14]["estimated_count"], 9)
        self.assertGreater(result["recommendations"][14]["congestion_ratio"], 1)
        self.assertEqual(result["estimate_basis"], "reserved_group_count")

    def test_nonconcurrent_groups_in_one_hour_are_not_added(self):
        rows = [self.row("2030-01-02T14:00:00+09:00", "2030-01-02T14:30:00+09:00", 4),
                self.row("2030-01-02T14:30:00+09:00", "2030-01-02T15:00:00+09:00", 3)]
        self.assertEqual(self.run_analysis(rows)["recommendations"][14]["reservation_count"], 4)

    def test_no_reservations_is_unknown_and_midnight_is_exclusive(self):
        rows = [self.row("2030-01-01T23:00:00+09:00", "2030-01-02T01:00:00+09:00", 3)]
        result = self.run_analysis(rows)
        self.assertEqual(result["recommendations"][0]["estimated_count"], 3)
        self.assertIsNone(result["recommendations"][1]["estimated_count"])
        self.assertEqual(len(result["recommendations"]), 24)
        self.assertFalse(any(slot["recommended"] for slot in result["recommendations"]))
