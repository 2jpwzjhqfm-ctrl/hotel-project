
import math

# Варианты ремонта: (название, доля затрат от цены номера, доля повышения цены)
REPAIRS = [
    ("косметический", 0.30, 0.10),
    ("стандартный",   0.60, 0.20),
    ("капитальный",   1.00, 0.35),
]


class OptimizationError(Exception):
    """Ошибка входных данных задачи оптимизации."""


def allocate_repair_funds(rooms, budget, step=500):
    """Оптимально распределяет бюджет ремонта между номерами.

    rooms  — список объектов с атрибутами number, category, price_per_night;
    budget — доступные средства, руб.;
    step   — шаг сетки бюджета, руб.

    Возвращает кортеж: (план, суммарный прирост, остаток бюджета),
    план — список словарей с ключами room, category, repair, cost, gain.
    """
    if budget < 0:
        raise OptimizationError("Бюджет не может быть отрицательным")
    if step <= 0:
        raise OptimizationError("Шаг сетки должен быть положительным")

    B = int(budget // step)
    n = len(rooms)

    # Для каждого номера — варианты: (затраты в шагах, прирост, название, затраты в руб.)
    options = []
    for r in rooms:
        opts = [(0, 0.0, "без ремонта", 0)]
        for name, share, up in REPAIRS:
            c_steps = math.ceil(r.price_per_night * share / step)
            opts.append((c_steps, r.price_per_night * up, name, c_steps * step))
        options.append(opts)

    # Таблица Беллмана: F[i][s] — максимум прироста при бюджете s шагов
    # на первые i номеров. Рекуррентность:
    # F[i][s] = max по k ( F[i-1][s - c_ik] + p_ik ),  c_ik <= s
    NEG = -1.0
    F = [[NEG] * (B + 1) for _ in range(n + 1)]
    F[0] = [0.0] * (B + 1)
    choice = [[None] * (B + 1) for _ in range(n + 1)]

    for i in range(1, n + 1):
        for s in range(B + 1):
            best_val, best_k = NEG, None
            for k, (c, gain, _, _) in enumerate(options[i - 1]):
                if c <= s and F[i - 1][s - c] >= 0:
                    val = F[i - 1][s - c] + gain
                    if val > best_val:
                        best_val, best_k = val, k
            F[i][s] = best_val
            choice[i][s] = best_k

    # Восстановление оптимального плана по таблице выбора
    plan = []
    s = B
    for i in range(n, 0, -1):
        k = choice[i][s]
        c, gain, name, cost_rub = options[i - 1][k]
        r = rooms[i - 1]
        if k > 0:
            plan.append({
                "room": r.number,
                "category": r.category,
                "repair": name,
                "cost": cost_rub,
                "gain": round(gain),
            })
        s -= c
    plan.reverse()

    spent = sum(p["cost"] for p in plan)
    return plan, round(F[n][B]), int(budget - spent)