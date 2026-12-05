"""Модуль 4 «Отчётность»: загрузка гостиницы, выручка, журнал броней."""
from datetime import date
from hotel.models import STATUS_CANCELLED


class ReportService:
    def __init__(self, booking_service):
        self.bs = booking_service

    def occupancy(self, on_date=None):
        on_date = on_date or date.today()
        total = len(self.bs.rooms)
        busy = sum(1 for b in self.bs.bookings
                   if b.is_active() and b.date_from <= on_date < b.date_to)
        percent = round(busy / total * 100) if total else 0
        return {"total": total, "busy": busy, "free": total - busy, "percent": percent}

    def revenue(self):
        return sum(b.nights * b.room.price_per_night
                   for b in self.bs.bookings if b.status != STATUS_CANCELLED)

    def active_bookings(self):
        return [b for b in self.bs.bookings if b.is_active()]
