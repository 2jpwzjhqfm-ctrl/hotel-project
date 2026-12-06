-- create_hotel.sql — схема базы данных ИС «Гостиница»
-- СУБД: SQLite 3. Создание и первичное наполнение: python init_db.py

PRAGMA foreign_keys = ON;

DROP TABLE IF EXISTS bookings;
DROP TABLE IF EXISTS guests;
DROP TABLE IF EXISTS services;
DROP TABLE IF EXISTS rooms;

-- Справочник номеров (Модуль «Номерной фонд»)
CREATE TABLE rooms (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    number     TEXT NOT NULL UNIQUE,          -- номер: 101, 202...
    category   TEXT NOT NULL,                 -- стандарт / улучшенный / люкс
    capacity   INTEGER NOT NULL DEFAULT 2,    -- вместимость, чел.
    price      REAL NOT NULL,                 -- тариф за сутки, руб.
    status     TEXT NOT NULL DEFAULT 'свободен' -- свободен/забронирован/занят/уборка
);

-- Гости
CREATE TABLE guests (
    id        INTEGER PRIMARY KEY AUTOINCREMENT,
    name      TEXT NOT NULL,
    passport  TEXT NOT NULL,
    phone     TEXT NOT NULL
);

-- Брони (Модуль «Бронирование»)
CREATE TABLE bookings (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    guest_id   INTEGER NOT NULL REFERENCES guests(id),
    room_id    INTEGER NOT NULL REFERENCES rooms(id),
    check_in   TEXT NOT NULL,                 -- дата заезда, YYYY-MM-DD
    check_out  TEXT NOT NULL,                 -- дата выезда, YYYY-MM-DD
    status     TEXT NOT NULL DEFAULT 'создана' -- создана/подтверждена/заселён/закрыта/отменена
);

-- Дополнительные услуги (Модуль «Расчёт проживания и услуги»)
CREATE TABLE services (
    id    INTEGER PRIMARY KEY AUTOINCREMENT,
    name  TEXT NOT NULL,
    price REAL NOT NULL
);

-- Демонстрационные данные
INSERT INTO rooms (number, category, capacity, price, status) VALUES
 ('101','стандарт',2,3500,'свободен'), ('102','стандарт',2,3500,'свободен'),
 ('103','стандарт',2,3500,'занят'),    ('201','стандарт',3,4500,'свободен'),
 ('202','улучшенный',2,6000,'свободен'),('203','улучшенный',2,6000,'забронирован'),
 ('301','улучшенный',3,7500,'свободен'),('302','люкс',2,12000,'свободен'),
 ('303','люкс',4,15000,'свободен'),    ('304','люкс',4,15000,'свободен');

INSERT INTO guests (name, passport, phone) VALUES
 ('Иванов Иван Иванович','7802 123456','+7 911 111-22-33'),
 ('Петрова Мария Сергеевна','7804 654321','+7 921 444-55-66'),
 ('Сидоров Пётр Алексеевич','7810 112233','+7 903 777-88-99');

INSERT INTO bookings (guest_id, room_id, check_in, check_out, status) VALUES
 (1, 3, '2026-12-01', '2026-12-05', 'заселён'),
 (2, 6, '2026-12-10', '2026-12-14', 'подтверждена');

INSERT INTO services (name, price) VALUES
 ('Завтрак', 800), ('Уборка доп.', 1000),
 ('Трансфер', 2000), ('SPA-доступ', 3500);
