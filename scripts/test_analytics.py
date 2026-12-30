import datetime as dt
import unittest

from analytics import range_start, weekly_counts


class RangeTests(unittest.TestCase):
    def test_month_end_and_leap_day(self):
        self.assertEqual(range_start(dt.date(2024, 3, 31), 1), dt.date(2024, 3, 1))
        self.assertEqual(range_start(dt.date(2024, 2, 29), 12), dt.date(2023, 3, 1))
        self.assertEqual(range_start(dt.date(2026, 1, 10), 3), dt.date(2025, 10, 11))

    def test_partial_weeks(self):
        until = dt.date(2026, 12, 30)
        entries = [{"posted": d, "category": "hardware"} for d in
                   ("2026-12-28", "2026-12-29", "2026-12-30", "2026-12-31", None)]
        weeks, counts, earlier, undated = weekly_counts(entries, until, dt.date(2026, 12, 29))
        self.assertEqual(len(weeks), 1)
        self.assertEqual((counts[weeks[0]]["hardware"], earlier, undated), (2, 1, 1))

    def test_all_time_and_default(self):
        until = dt.date(2026, 12, 30)
        self.assertEqual(range_start(until, 6), dt.date(2026, 7, 1))
        weeks, _, _, _ = weekly_counts([], until, range_start(until, 3))
        self.assertEqual(weeks[0], dt.date(2026, 9, 28))
        entries = [{"posted": "2018-10-22", "category": "software"}]
        weeks, counts, earlier, _ = weekly_counts(entries, until, None)
        self.assertEqual((counts[weeks[0]]["software"], earlier), (1, 0))
