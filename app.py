"""ИС «Гостиница» — веб-интерфейс на Flask (интеграция модулей)."""
from datetime import date
from flask import Flask, request, redirect
from hotel.models import Room, Guest
from hotel.booking_service import BookingService
from hotel.billing_service import BillingService
from hotel.report_service import ReportService
from hotel.exceptions import HotelError
from hotel.optimization import allocate_repair_funds, OptimizationError
from hotel.debug_logger import DebugLogger

bs = BookingService()
bs.add_room(Room(101, "Стандарт", 3500))
bs.add_room(Room(102, "Стандарт", 3500))
bs.add_room(Room(103, "Комфорт", 5000))
bs.add_room(Room(201, "Люкс", 9000))
bs.add_guest(Guest(1, "Иванов Иван Иванович", "+7-900-111-11-11"))
bs.add_guest(Guest(2, "Петров Пётр Петрович", "+7-900-222-22-22"))
logger = DebugLogger("debug.log")
billing = BillingService(bs)
reports = ReportService(bs)
app = Flask(__name__)

STATUS_CLASS = {
    "создана": "st-new",
    "подтверждена": "st-ok",
    "гость заехал": "st-in",
    "закрыта": "st-done",
    "отменена": "st-cancel",
}


def status_badge(status):
    return f'<span class="badge {STATUS_CLASS.get(status, "st-new")}">{status}</span>'


def layout(title, body, message=""):
    msg = ""
    if message:
        cls = "alert alert-error" if message.startswith("Ошибка") else "alert alert-ok"
        msg = f'<div class="{cls}">{message}</div>'
    return f"""<!doctype html><html lang="ru"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title} — ИС Гостиница</title>
<link rel="stylesheet" href="/static/style.css">
</head><body>
<header class="topbar">
  <div class="topbar-inner">
    <div class="brand"><span class="brand-mark">✦</span> ИС «Гостиница»</div>
    <nav class="nav">
      <a href="/">Сводка</a>
      <a href="/rooms">Номерной фонд</a>
      <a href="/booking">Бронирование</a>
      <a href="/billing">Расчёт и услуги</a>
      <a href="/reports">Отчёты</a>
       <a href="/optimization">Оптимизация</a>
    </nav>
  </div>
</header>
<main class="container">
  <h2 class="page-title">{title}</h2>
  {msg}
  {body}
  <footer class="footer">ИС «Гостиница» — учебный проект УП.02.01</footer>
</main>
</body></html>"""


@app.route("/")
def index():
    occ = reports.occupancy()
    body = (f'<p class="subtitle">Показатели на {date.today()}</p>'
            '<div class="cards">'
            f'<div class="card"><div class="card-num">{occ["total"]}</div><div class="card-label">Номеров всего</div></div>'
            f'<div class="card"><div class="card-num">{occ["busy"]}</div><div class="card-label">Занято сегодня</div></div>'
            f'<div class="card"><div class="card-num">{occ["free"]}</div><div class="card-label">Свободно</div></div>'
            f'<div class="card"><div class="card-num">{occ["percent"]}%</div><div class="card-label">Загрузка</div></div>'
            f'<div class="card"><div class="card-num">{reports.revenue():,}</div><div class="card-label">Выручка (план), руб.</div></div>'
            f'<div class="card"><div class="card-num">{len(reports.active_bookings())}</div><div class="card-label">Активных броней</div></div>'
            '</div>')
    return layout("Сводка", body)


@app.route("/rooms")
def rooms():
    today = date.today()
    busy = {b.room.number for b in bs.bookings
            if b.is_active() and b.date_from <= today < b.date_to}
    rows = "".join(
        f"<tr><td><b>{r.number}</b></td><td>{r.category}</td><td>{r.price_per_night:,} ₽</td>"
        f"<td><span class=\"badge {'st-cancel' if r.number in busy else 'st-ok'}\">"
        f"{'занят' if r.number in busy else 'свободен'}</span></td></tr>"
        for r in bs.rooms)
    body = (f'<div class="panel"><table class="table"><thead><tr>'
            '<th>Номер</th><th>Категория</th><th>Цена</th><th>Статус сегодня</th></tr></thead>'
            f"<tbody>{rows}</tbody></table></div>")
    return layout("Номерной фонд", body)


@app.route("/booking", methods=["GET", "POST"])
def booking():
    message = ""
    if request.method == "POST":
        try:
            room_number = int(request.form["room_number"])
            guest_id = int(request.form["guest_id"])
            date_from = date.fromisoformat(request.form["date_from"])
            date_to = date.fromisoformat(request.form["date_to"])
            b = bs.create_booking(room_number, guest_id, date_from, date_to)
            logger.info(f"Создана бронь №{b.id}: номер {b.room.number}, гость {b.guest.full_name}")
            message = f"Бронь №{b.id} создана: номер {b.room.number}, {b.nights} суток."
        except (HotelError, ValueError) as e:
            message = f"Ошибка: {e}"
            logger.error(f"Ошибка бронирования: {e}")
    guests = "".join(f'<option value="{g.id}">{g.full_name}</option>' for g in bs.guests)
    options = "".join(
        f'<option value="{r.number}">№{r.number} — {r.category} ({r.price_per_night:,} ₽)</option>'
        for r in bs.rooms)
    rows = "".join(
        f"<tr><td><b>{b.id}</b></td><td>{b.guest.full_name}</td><td>{b.room.number}</td>"
        f"<td>{b.date_from}</td><td>{b.date_to}</td><td>{status_badge(b.status)}</td>"
        f"<td class='actions'><a class='btn btn-sm' href='/confirm/{b.id}'>Подтвердить</a>"
        f"<a class='btn btn-sm btn-danger' href='/cancel/{b.id}'>Отменить</a></td></tr>"
        for b in bs.bookings)
    rows = rows or "<tr><td colspan='7' class='empty'>Броней пока нет — создайте первую</td></tr>"
    body = ("""<div class="panel">
<h3 class="panel-title">Новая бронь</h3>
<form method="post" class="form">
  <label>Гость<select name="guest_id">""" + guests + """</select></label>
  <label>Номер<select name="room_number">""" + options + """</select></label>
  <label>Дата заезда<input type="date" name="date_from" value='""" + str(date.today()) + """'></label>
  <label>Дата выезда<input type="date" name="date_to"></label>
  <button class="btn btn-primary" type="submit">Забронировать</button>
</form></div>
<div class="panel">
<h3 class="panel-title">Все брони</h3>
<table class="table"><thead><tr><th>№</th><th>Гость</th><th>Номер</th>
<th>Заезд</th><th>Выезд</th><th>Статус</th><th>Действия</th></tr></thead>
<tbody>""" + rows + "</tbody></table></div>")
    return layout("Бронирование", body, message)


@app.route("/confirm/<int:booking_id>")
def confirm(booking_id):
    try:
        bs.confirm(booking_id)
    except HotelError:
        pass
    return redirect("/booking")


@app.route("/cancel/<int:booking_id>")
def cancel(booking_id):
    try:
        bs.cancel(booking_id)
    except HotelError:
        pass
    return redirect("/booking")


@app.route("/billing", methods=["GET", "POST"])
def billing_page():
    message, bill = "", None
    if request.method == "POST":
        try:
            booking_id = int(request.form["booking_id"])
            bill = billing.calculate(booking_id, request.form.getlist("services"))
        except (HotelError, ValueError, KeyError) as e:
            message = f"Ошибка: {e}"
    placeholder = "<option value='0'>— нет активных броней —</option>"
    options = "".join(
        f"<option value='{b.id}'>№{b.id}: {b.guest.full_name}, номер {b.room.number}, "
        f"{b.date_from}—{b.date_to}</option>"
        for b in bs.bookings if b.is_active())
    checks = "".join(
        f"<label class='check'><input type='checkbox' name='services' value='{name}'> "
        f"{name} — {price:,} ₽</label>"
        for name, price in BillingService.SERVICES.items())
    bill_html = ""
    if bill:
        rows = "".join(f"<tr><td>{n}</td><td class='num'>{v:,} ₽</td></tr>" for n, v in bill["lines"])
        discount_row = ""
        if bill["discount"]:
            discount_row = (f"<tr class='discount'><td>Скидка {BillingService.DISCOUNT_PERCENT}%</td>"
                            f"<td class='num'>−{bill['discount']:,} ₽</td></tr>")
        bill_html = (f'<div class="panel bill"><h3 class="panel-title">Счёт ({bill["nights"]} сут.)</h3>'
                     f'<table class="table"><tbody>{rows}{discount_row}'
                     f"<tr class='total'><td><b>Итого к оплате</b></td><td class='num'><b>{bill['total']:,} ₽</b></td></tr>"
                     "</tbody></table></div>")
    body = ("""<div class="panel">
<h3 class="panel-title">Расчёт проживания и услуги</h3>
<form method="post" class="form">
  <label>Бронь<select name="booking_id">""" + (options or placeholder) + """</select></label>
  <div class="fieldset"><span class="fieldset-title">Доп. услуги</span>""" + checks + """</div>
  <button class="btn btn-primary" type="submit">Рассчитать счёт</button>
</form></div>""" + bill_html)
    return layout("Расчёт и услуги", body, message)


@app.route("/reports")
def reports_page():
    occ = reports.occupancy()
    rows = "".join(
        f"<tr><td><b>{b.id}</b></td><td>{b.guest.full_name}</td><td>{b.room.number}</td>"
        f"<td>{b.date_from}</td><td>{b.date_to}</td><td>{status_badge(b.status)}</td></tr>"
        for b in bs.bookings)
    rows = rows or "<tr><td colspan='6' class='empty'>Журнал пуст</td></tr>"
    body = ('<div class="cards">'
            f'<div class="card"><div class="card-num">{occ["percent"]}%</div><div class="card-label">Загрузка гостиницы</div></div>'
            f'<div class="card"><div class="card-num">{occ["total"]}</div><div class="card-label">Номеров всего</div></div>'
            f'<div class="card"><div class="card-num">{occ["busy"]}</div><div class="card-label">Занято</div></div>'
            f'<div class="card"><div class="card-num">{occ["free"]}</div><div class="card-label">Свободно</div></div>'
            f'<div class="card"><div class="card-num">{reports.revenue():,}</div><div class="card-label">Выручка (план), руб.</div></div>'
            '</div>'
            '<div class="panel"><h3 class="panel-title">Журнал броней</h3>'
            '<table class="table"><thead><tr><th>№</th><th>Гость</th><th>Номер</th>'
            '<th>Заезд</th><th>Выезд</th><th>Статус</th></tr></thead><tbody>'
            + rows + "</tbody></table></div>")
    return layout("Отчёты", body)
@app.route("/optimization", methods=["GET", "POST"])
def optimization_page():
    message, result = "", None
    if request.method == "POST":
        try:
            budget = int(request.form["budget"])
            result = allocate_repair_funds(bs.rooms, budget)
            message = f"Оптимальный план найден: суммарный прирост {result[1]:,} руб/сутки."
        except (OptimizationError, ValueError) as e:
            message = f"Ошибка: {e}"
    rows = ""
    total_cost = 0
    if result and result[0]:
        rows = "".join(
            f"<tr><td><b>{p['room']}</b></td><td>{p['category']}</td>"
            f"<td>{p['repair']}</td><td class='num'>{p['cost']:,} ₽</td>"
            f"<td class='num'>+{p['gain']:,} ₽/сутки</td></tr>"
            for p in result[0])
        total_cost = sum(p["cost"] for p in result[0])
    plan_html = ""
    if result:
        plan_html = f"""<div class="panel"><h3 class="panel-title">Оптимальный план ремонта</h3>
<table class="table"><thead><tr><th>Номер</th><th>Категория</th><th>Вид ремонта</th>
<th>Затраты</th><th>Прирост цены</th></tr></thead><tbody>{rows}
<tr class='total'><td><b>Итого</b></td><td colspan="2">Затраты: {total_cost:,} ₽,
остаток бюджета: {result[2]:,} ₽</td>
<td class='num' colspan="2"><b>Прирост: {result[1]:,} ₽/сутки</b></td></tr>
</tbody></table></div>"""
    body = f"""<div class="panel">
<h3 class="panel-title">Распределение средств на ремонт номерного фонда</h3>
<p class="subtitle">Динамическое программирование: максимизация прироста выручки
при заданном бюджете. Варианты ремонта: косметический (30% цены номера, +10%),
стандартный (60%, +20%), капитальный (100%, +35%).</p>
<form method="post" class="form">
  <label>Бюджет ремонта, руб.<input type="number" name="budget" value="30000" min="0" step="500"></label>
  <button class="btn btn-primary" type="submit">Рассчитать оптимальный план</button>
</form></div>""" + plan_html
    return layout("Оптимизация", body, message)


if __name__ == "__main__":
    app.run(debug=True)