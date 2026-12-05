"""Демонстрационный сценарий ИС «Гостиница» (консольная версия)."""
from datetime import date, timedelta
from hotel.models import Room, Guest
from hotel.booking_service import BookingService
from hotel.billing_service import BillingService
from hotel.report_service import ReportService
from hotel.exceptions import RoomAlreadyBookedException


def main():
    bs = BookingService()
    bs.add_room(Room(101, "Стандарт", 3500))
    bs.add_room(Room(102, "Комфорт", 5000))
    bs.add_room(Room(201, "Люкс", 9000))
    bs.add_guest(Guest(1, "Иванов Иван", "+7-900-111-11-11"))
    bs.add_guest(Guest(2, "Петров Пётр", "+7-900-222-22-22"))
    billing = BillingService(bs)
    reports = ReportService(bs)

    print("=== Демонстрация ИС «Гостиница» ===")
    b1 = bs.create_booking(101, 1,
                           date.today() + timedelta(days=1),
                           date.today() + timedelta(days=4))
    print(f"Бронь №{b1.id}: номер 101, {b1.nights} суток, статус: {b1.status}")
    bs.confirm(b1.id)
    print("Бронь подтверждена. Счёт:", billing.calculate(b1.id, ["Завтрак"]))
    try:
        bs.create_booking(101, 2,
                          date.today() + timedelta(days=2),
                          date.today() + timedelta(days=5))
    except RoomAlreadyBookedException as e:
        print("Конфликтная бронь перехвачена:", e)
    print("Загрузка:", reports.occupancy())
    print("Выручка:", reports.revenue())


if __name__ == "__main__":
    main()