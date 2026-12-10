"""Игровые механики: столкновения и подсчёт очков."""

from game.config import (
    ASTEROID_POINTS,
    LEVEL_DURATION,
    LEVEL_SPAWN_BONUS,
    LEVEL_SPEED_BONUS,
    MAX_LEVEL,
    SHIP_HITBOX_SCALE,
)


def circles_collide(x1: float, y1: float, r1: float,
                    x2: float, y2: float, r2: float) -> bool:
    """Пересекаются ли два круга."""
    dx, dy = x1 - x2, y1 - y2
    return dx * dx + dy * dy < (r1 + r2) ** 2


def circle_intersects_rect(cx: float, cy: float, radius: float, rect: tuple) -> bool:
    """Пересекается ли круг с прямоугольником.

    Ищем ближайшую к центру круга точку прямоугольника и сравниваем
    расстояние до неё с радиусом.

    :param cx: центр круга по x.
    :param cy: центр круга по y.
    :param radius: радиус круга.
    :param rect: прямоугольник ``(x, y, ширина, высота)``.
    """
    x, y, w, h = rect
    nearest_x = max(x, min(cx, x + w))
    nearest_y = max(y, min(cy, y + h))
    dx, dy = cx - nearest_x, cy - nearest_y
    return dx * dx + dy * dy < radius * radius


def ship_hitbox(ship) -> tuple:
    """Уменьшенный прямоугольник корабля для проверки столкновений."""
    x, y, w, h = ship.rect
    hw, hh = w * SHIP_HITBOX_SCALE, h * SHIP_HITBOX_SCALE
    return (x + (w - hw) / 2, y + (h - hh) / 2, hw, hh)


def ship_hits_asteroid(ship, asteroid) -> bool:
    """Столкнулся ли корабль с астероидом."""
    return circle_intersects_rect(asteroid.x, asteroid.y, asteroid.radius,
                                  ship_hitbox(ship))


def find_collision(ship, asteroids):
    """Возвращает первый астероид, задевший корабль, или ``None``."""
    for asteroid in asteroids:
        if ship_hits_asteroid(ship, asteroid):
            return asteroid
    return None


def bullet_hits_asteroid(bullet, asteroid) -> bool:
    """Попала ли пуля в астероид."""
    return circles_collide(bullet.x, bullet.y, bullet.radius,
                           asteroid.x, asteroid.y, asteroid.radius)


def points_for(size: str, multiplier: float) -> int:
    """Сколько очков дают за сбитый астероид.

    :param size: размер астероида.
    :param multiplier: множитель очков текущей сложности.
    """
    return int(round(ASTEROID_POINTS[size] * multiplier))


def level_for_time(elapsed: float) -> int:
    """Уровень по времени игры: каждые :data:`LEVEL_DURATION` секунд +1.

    :param elapsed: сколько секунд длится игра.
    :return: уровень от 1 до :data:`MAX_LEVEL`.
    """
    return min(MAX_LEVEL, 1 + int(max(0.0, elapsed) // LEVEL_DURATION))


def spawn_factor(level: int) -> float:
    """Во сколько раз чаще появляются астероиды на этом уровне."""
    return 1 + LEVEL_SPAWN_BONUS * (level - 1)


def speed_factor(level: int) -> float:
    """Во сколько раз быстрее летят астероиды на этом уровне."""
    return 1 + LEVEL_SPEED_BONUS * (level - 1)


def ship_touches_powerup(ship, powerup) -> bool:
    """Подобрал ли корабль бонус (берётся полный прямоугольник корабля)."""
    return circle_intersects_rect(powerup.x, powerup.y, powerup.radius, ship.rect)
