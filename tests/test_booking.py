import unittest
from datetime import date, timedelta
from hotel.models import Room, Guest
from hotel.booking_service import BookingService
from hotel.billing_service import BillingService
from hotel.report_service import ReportService
from hotel.exceptions import (InvalidDatesError, RoomNotFoundError,
                              RoomAlreadyBookedException)


def d(offset):
    return date.today() + timedelta(days=offset)


class HotelTests(unittest.TestCase):
    def setUp(self):
        self.bs = BookingService()
        self.bs.add_room(Room(101, "Стандарт", 3500))
        self.bs.add_room(Room(102, "Комфорт", 5000))
        self.bs.add_room(Room(201, "Люкс", 9000))
        self.bs.add_guest(Guest(1, "Иванов Иван", "+7-900-000-00-01"))
        self.bs.add_guest(Guest(2, "Петров Пётр", "+7-900-000-00-02"))
        self.billing = BillingService(self.bs)

    def test_01_create_booking(self):
        b = self.bs.create_booking(101, 1, d(1), d(4))
        self.assertEqual(b.status, "создана")
        self.assertEqual(b.nights, 3)

    def test_02_adjacent_dates_not_conflict(self):
        self.bs.create_booking(101, 1, d(1), d(4))
        b2 = self.bs.create_booking(101, 2, d(4), d(6))
        self.assertEqual(b2.status, "создана")

    def test_03_overlapping_dates_conflict(self):
        self.bs.create_booking(101, 1, d(1), d(4))
        with self.assertRaises(RoomAlreadyBookedException):
            self.bs.create_booking(101, 2, d(2), d(5))

    def test_04_invalid_dates(self):
        with self.assertRaises(InvalidDatesError):
            self.bs.create_booking(101, 1, d(5), d(3))
        with self.assertRaises(InvalidDatesError):
            self.bs.create_booking(101, 1, d(-1), d(2))

    def test_05_room_not_found(self):
        with self.assertRaises(RoomNotFoundError):
            self.bs.create_booking(999, 1, d(1), d(2))

    def test_06_long_stay_discount(self):
        b = self.bs.create_booking(102, 1, d(0), d(10))
        bill = self.billing.calculate(b.id, ["Завтрак"])
        self.assertEqual(bill["nights"], 10)
        self.assertGreater(bill["discount"], 0)

    def test_07_billing_with_services(self):
        b = self.bs.create_booking(201, 2, d(2), d(4))
        bill = self.billing.calculate(b.id, ["Трансфер", "Спа"])
        self.assertEqual(bill["total"], 2 * 9000 + 1200 + 2000)

    def test_08_reports(self):
        b = self.bs.create_booking(101, 1, d(1), d(4))
        self.bs.confirm(b.id)
        rep = ReportService(self.bs)
        self.assertEqual(rep.revenue(), 3 * 3500)
        self.assertEqual(len(rep.active_bookings()), 1)


if __name__ == "__main__":
    unittest.main()