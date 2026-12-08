"""Игровые механики: проверка столкновений."""

from game.config import SHIP_HITBOX_SCALE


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
