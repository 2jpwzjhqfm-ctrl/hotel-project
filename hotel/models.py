"""Модуль 1 «Номерной фонд»: справочники номеров и гостей, модель брони."""
from datetime import date

STATUS_CREATED = "создана"
STATUS_CONFIRMED = "подтверждена"
STATUS_CHECKED_IN = "гость заехал"
STATUS_CLOSED = "закрыта"
STATUS_CANCELLED = "отменена"


class Room:
    def __init__(self, number, category, price_per_night):
        self.number = number
        self.category = category
        self.price_per_night = price_per_night

    def __repr__(self):
        return f"Room({self.number}, {self.category}, {self.price_per_night} руб/сутки)"


class Guest:
    def __init__(self, guest_id, full_name, phone):
        self.id = guest_id
        self.full_name = full_name
        self.phone = phone

    def __repr__(self):
        return f"Guest({self.id}, {self.full_name})"


class Booking:
    _next_id = 1

    def __init__(self, guest, room, date_from, date_to):
        self.id = Booking._next_id
        Booking._next_id += 1
        self.guest = guest
        self.room = room
        self.date_from = date_from
        self.date_to = date_to
        self.status = STATUS_CREATED

    @property
    def nights(self):
        return (self.date_to - self.date_from).days

    def overlaps(self, other_from, other_to):
        # Полуоткрытый интервал: выезд и заезд в один день конфликтом не считаются
        return self.date_from < other_to and other_from < self.date_to

    def is_active(self):
        return self.status in (STATUS_CREATED, STATUS_CONFIRMED, STATUS_CHECKED_IN)