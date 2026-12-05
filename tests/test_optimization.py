"""Тесты модуля оптимизации распределения средств на ремонт."""
import unittest
from hotel.optimization import allocate_repair_funds, OptimizationError


class Room:
    def __init__(self, number, category, price):
        self.number, self.category, self.price_per_night = number, category, price


ROOMS = [Room(101, "Стандарт", 3500), Room(102, "Стандарт", 3500),
         Room(103, "Комфорт", 5000), Room(201, "Люкс", 9000)]


class TestOptimization(unittest.TestCase):
    def test_budget_not_exceeded(self):
        plan, gain, rest = allocate_repair_funds(ROOMS, 30000)
        self.assertLessEqual(sum(p["cost"] for p in plan), 30000)

    def test_gain_nonnegative(self):
        for b in range(0, 60001, 5000):
            self.assertGreaterEqual(allocate_repair_funds(ROOMS, b)[1], 0)

    def test_monotonicity(self):
        prev = -1
        for b in range(0, 100001, 5000):
            g = allocate_repair_funds(ROOMS, b)[1]
            self.assertGreaterEqual(g, prev)
            prev = g

    def test_zero_budget(self):
        plan, gain, rest = allocate_repair_funds(ROOMS, 0)
        self.assertEqual((plan, gain, rest), ([], 0, 0))

    def test_empty_rooms(self):
        plan, gain, rest = allocate_repair_funds([], 50000)
        self.assertEqual((plan, gain, 50000), ([], 0, 50000))

    def test_negative_budget_raises(self):
        with self.assertRaises(OptimizationError):
            allocate_repair_funds(ROOMS, -100)


if __name__ == "__main__":
    unittest.main(verbosity=2)