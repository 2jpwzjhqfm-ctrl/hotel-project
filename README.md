# ИС «Гостиница» — учебная практика УП.02.01 (задание 4)

## Запуск веб-версии
    pip install flask              # на macOS: python3 -m pip install flask
    python app.py                  # на macOS: python3 app.py
Открыть в браузере: http://127.0.0.1:5000

## Запуск тестов
    python -m unittest discover tests -v    # на macOS: python3 -m unittest discover tests -v

## Структура проекта
- hotel/models.py — модуль «Номерной фонд» (номера, гости, брони)
- hotel/booking_service.py — модуль «Бронирование» (проверка конфликтных броней)
- hotel/billing_service.py — модуль «Расчёт проживания и услуги»
- hotel/report_service.py — модуль «Отчётность»
- hotel/exceptions.py — классы исключений
- app.py — веб-интерфейс (Flask)
- main.py — консольная демо-версия
- tests/ — тестовые сценарии (unittest)