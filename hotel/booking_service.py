"""Модуль 2 «Бронирование»: создание, подтверждение и отмена броней."""
from datetime import date
from hotel.models import (STATUS_CONFIRMED, STATUS_CHECKED_IN, STATUS_CANCELLED,
                          Room, Guest, Booking)
from hotel.exceptions import (InvalidDatesError, RoomNotFoundError,
                              GuestNotFoundError, RoomAlreadyBookedException,
                              BookingNotFoundError)


class BookingService:
    def __init__(self):
        self._rooms = {}
        self._guests = {}
        self._bookings = []

    @property
    def rooms(self):
        return list(self._rooms.values())

    @property
    def guests(self):
        return list(self._guests.values())

    @property
    def bookings(self):
        return list(self._bookings)

    def add_room(self, room):
        self._rooms[room.number] = room

    def add_guest(self, guest):
        self._guests[guest.id] = guest

    def create_booking(self, room_number, guest_id, date_from, date_to):
        # Ключевая отлаживаемая операция: проверка конфликтных броней
        if date_from < date.today() or date_to <= date_from:
            raise InvalidDatesError()
        room = self._rooms.get(room_number)
        if room is None:
            raise RoomNotFoundError(room_number)
        guest = self._guests.get(guest_id)
        if guest is None:
            raise GuestNotFoundError(guest_id)
        for b in self._bookings:
            if b.room.number == room.number and b.is_active() and b.overlaps(date_from, date_to):
                raise RoomAlreadyBookedException(room.number, date_from, date_to)
        booking = Booking(guest, room, date_from, date_to)
        self._bookings.append(booking)
        return booking

    def get_booking(self, booking_id):
        for b in self._bookings:
            if b.id == booking_id:
                return b
        raise BookingNotFoundError(booking_id)

    def confirm(self, booking_id):
        self.get_booking(booking_id).status = STATUS_CONFIRMED

    def cancel(self, booking_id):
        self.get_booking(booking_id).status = STATUS_CANCELLED

    def check_in(self, booking_id):
        self.get_booking(booking_id).status = STATUS_CHECKED_IN