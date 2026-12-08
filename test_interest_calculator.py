import random
import unittest
from datetime import datetime, timedelta

from interest_calculator import (add_months, calculate_months_and_days,
                                 calculate_schedule)
from interest_calculator.main import period_months_for

d = lambda s: datetime.strptime(s, "%d-%m-%Y")


class TestDates(unittest.TestCase):
    def test_known_durations(self):
        cases = [
            ("01-01-2025", "01-02-2025", (1, 0)),
            ("15-01-2025", "20-03-2025", (2, 5)),
            ("01-01-2025", "01-01-2026", (12, 0)),
            ("01-01-2025", "01-01-2025", (0, 0)),
            ("31-01-2025", "01-03-2025", (1, 1)),
            ("30-01-2025", "01-03-2025", (1, 1)),
            ("31-03-2025", "01-05-2025", (1, 1)),
            ("29-01-2024", "01-03-2024", (1, 1)),
        ]
        for s, e, expected in cases:
            with self.subTest(s=s, e=e):
                self.assertEqual(calculate_months_and_days(d(s), d(e)), expected)

    def test_random_dates(self):
        base = datetime(2020, 1, 1)
        for _ in range(20000):
            s = base + timedelta(days=random.randint(0, 3000))
            e = s + timedelta(days=random.randint(0, 3000))
            m, days = calculate_months_and_days(s, e)
            self.assertGreaterEqual(days, 0)
            self.assertEqual(add_months(s, m) + timedelta(days=days), e)


def run(principal, rate, months, days, kind, basis):
    return calculate_schedule(principal, rate, datetime(2025, 1, 1), months,
                              days, kind, basis)


class TestInterest(unittest.TestCase):
    def test_simple_monthly(self):
        r = run(100000, 1, 2, 15, "S", "M")
        self.assertAlmostEqual(r["total_interest"], 2500.0, places=2)
        self.assertAlmostEqual(r["final_amount"], 102500.0, places=2)

    def test_simple_yearly_equals_monthly(self):
        a = run(100000, 1, 14, 15, "S", "M")["total_interest"]
        b = run(100000, 12, 14, 15, "S", "Y")["total_interest"]
        self.assertAlmostEqual(a, b, places=2)

    def test_compound_monthly(self):
        r = run(100000, 1, 12, 0, "C", "M")
        self.assertAlmostEqual(r["total_interest"], 100000 * 1.01 ** 12 - 100000, places=2)

    def test_compound_yearly(self):
        r = run(100000, 12, 24, 0, "C", "Y")
        self.assertAlmostEqual(r["final_amount"], 100000 * 1.12 ** 2, places=2)

    def test_compound_with_leftover(self):
        r = run(100000, 10, 27, 15, "C", "Y")
        self.assertAlmostEqual(r["final_amount"], 100000 * 1.1 ** (2 + 3.5 / 12), places=2)

    def test_zero_cases(self):
        self.assertEqual(run(50000, 0, 6, 10, "C", "M")["total_interest"], 0)
        self.assertEqual(run(50000, 2, 0, 0, "S", "M")["total_interest"], 0)

    def test_table_adds_up(self):
        for kind in ("S", "C"):
            for basis, rate in (("M", 1.5), ("Y", 18)):
                r = run(75000, rate, 30, 12, kind, basis)
                self.assertAlmostEqual(sum(x["interest"] for x in r["rows"]),
                                       r["periods_interest"], places=6)
                self.assertAlmostEqual(75000 + r["total_interest"], r["final_amount"], places=6)

    def test_compound_not_less_than_simple(self):
        s = run(100000, 1, 18, 20, "S", "M")["total_interest"]
        c = run(100000, 1, 18, 20, "C", "M")["total_interest"]
        self.assertGreaterEqual(c, s)


class TestBasisLetter(unittest.TestCase):
    def test_letters_any_case(self):
        self.assertEqual(period_months_for("M"), 1)
        self.assertEqual(period_months_for("m"), 1)
        self.assertEqual(period_months_for("Y"), 12)
        self.assertEqual(period_months_for(" y "), 12)
        self.assertEqual(period_months_for("yearly"), 12)

    def test_invalid_basis_rejected(self):
        for bad in ("X", "", None, 1, 12, "6"):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    period_months_for(bad)
        with self.assertRaises(ValueError):
            run(1000, 1, 3, 0, "S", "Q")


if __name__ == "__main__":
    unittest.main()
