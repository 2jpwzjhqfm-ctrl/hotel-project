"""Отладочные классы-исключения проекта ИС «Гостиница»."""


class HotelError(Exception):
    """Базовый класс всех ошибок предметной области."""


class InvalidDatesError(HotelError):
    def __init__(self):
        super().__init__("Дата заезда должна быть не раньше сегодняшней и раньше даты выезда")


class RoomNotFoundError(HotelError):
    def __init__(self, number):
        super().__init__(f"Номер {number} не найден")


class GuestNotFoundError(HotelError):
    def __init__(self, guest_id):
        super().__init__(f"Гость с id={guest_id} не найден")


class BookingNotFoundError(HotelError):
    def __init__(self, booking_id):
        super().__init__(f"Бронь №{booking_id} не найдена")


class RoomAlreadyBookedException(HotelError):
    def __init__(self, number, date_from, date_to):
        super().__init__(f"Номер {number} уже занят в период с {date_from} по {date_to}")