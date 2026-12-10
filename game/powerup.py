"""Бонусы: щит и лишняя жизнь."""

import random

from game.config import (
    POWERUP_INTERVAL,
    POWERUP_RADIUS,
    POWERUP_SPEED,
    POWERUP_WEIGHTS,
    SCREEN_HEIGHT,
    SCREEN_WIDTH,
)

#: Виды бонусов.
SHIELD = "shield"
LIFE = "life"


class PowerUp:
    """Бонус, который летит справа налево; его нужно подобрать кораблём.

    :param x: координата центра по горизонтали.
    :param y: координата центра по вертикали.
    :param kind: вид бонуса — :data:`SHIELD` или :data:`LIFE`.
    :param speed: скорость (пикс./с).
    """

    def __init__(self, x: float, y: float, kind: str, speed: float = POWERUP_SPEED):
        if kind not in POWERUP_WEIGHTS:
            raise ValueError(f"Неизвестный бонус: {kind}")
        self.x = float(x)
        self.y = float(y)
        self.kind = kind
        self.speed = float(speed)
        self.radius = POWERUP_RADIUS
        #: Время жизни бонуса — нужно для анимации пульсации.
        self.age = 0.0

    def update(self, dt: float) -> None:
        """Сдвигает бонус влево за один кадр."""
        self.x -= self.speed * dt
        self.age += dt

    @property
    def is_off_screen(self) -> bool:
        """``True``, если бонус улетел за левый край."""
        return self.x + self.radius < 0


class PowerUpSpawner:
    """Выпускает бонус каждые ``interval`` секунд.

    :param rng: генератор случайных чисел.
    :param interval: пауза между бонусами (с).
    """

    def __init__(self, rng: random.Random = None, interval: float = POWERUP_INTERVAL):
        self.rng = rng or random.Random()
        self.interval = interval
        self._elapsed = 0.0

    def update(self, dt: float) -> list:
        """Отсчитывает время и возвращает новые бонусы (обычно 0 или 1)."""
        self._elapsed += dt
        spawned = []
        while self._elapsed >= self.interval:
            self._elapsed -= self.interval
            spawned.append(self.make_powerup())
        return spawned

    def make_powerup(self) -> PowerUp:
        """Создаёт бонус случайного вида за правым краем экрана."""
        kinds = list(POWERUP_WEIGHTS)
        kind = self.rng.choices(kinds, weights=[POWERUP_WEIGHTS[k] for k in kinds])[0]
        y = self.rng.uniform(POWERUP_RADIUS * 3, SCREEN_HEIGHT - POWERUP_RADIUS * 3)
        return PowerUp(SCREEN_WIDTH + POWERUP_RADIUS, y, kind)
