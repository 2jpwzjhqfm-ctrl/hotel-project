"""Модуль 3 «Расчёт проживания и услуги»: формирование счёта гостя."""


class BillingService:
    DISCOUNT_MIN_NIGHTS = 7   # скидка действует от 7 суток
    DISCOUNT_PERCENT = 10     # величина скидки, %
    SERVICES = {
        "Завтрак": 500,
        "Трансфер": 1200,
        "Спа": 2000,
    }

    def __init__(self, booking_service):
        self.booking_service = booking_service

    def calculate(self, booking_id, services=None):
        booking = self.booking_service.get_booking(booking_id)
        nights = booking.nights
        room_total = nights * booking.room.price_per_night
        lines = [(f"Проживание: {booking.room.category}, {nights} сут. × {booking.room.price_per_night} руб",
                  room_total)]
        for name in services or []:
            price = self.SERVICES[name]
            lines.append((name, price))
        subtotal = sum(v for _, v in lines)
        discount = 0
        if nights >= self.DISCOUNT_MIN_NIGHTS:
            discount = round(subtotal * self.DISCOUNT_PERCENT / 100)
        return {
            "nights": nights,
            "lines": lines,
            "subtotal": subtotal,
            "discount": discount,
            "total": subtotal - discount,
        }
