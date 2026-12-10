"""Астероиды и их генератор.

Как и корабль, астероиды не зависят от pygame: здесь только координаты,
движение и форма. Рисует их :class:`game.game.Game`.
"""

import math
import random

from game.config import (
    ASTEROID_MAX_DRIFT,
    ASTEROID_SIZES,
    ASTEROID_SPLITS_INTO,
    SCREEN_HEIGHT,
    SCREEN_WIDTH,
    GameConfig,
)
from game.mechanics import spawn_factor, speed_factor

#: Сколько вершин у многоугольника астероида.
ASTEROID_VERTICES = 10


class Asteroid:
    """Астероид, летящий справа налево.

    :param x: координата центра по горизонтали.
    :param y: координата центра по вертикали.
    :param size: размер — ключ из :data:`~game.config.ASTEROID_SIZES`.
    :param speed: скорость полёта влево (пикс./с).
    :param drift: вертикальная скорость (пикс./с), минус — вверх.
    :param rng: генератор случайных чисел (для формы и вращения).
    """

    def __init__(self, x: float, y: float, size: str, speed: float,
                 drift: float = 0.0, rng: random.Random = None):
        if size not in ASTEROID_SIZES:
            raise ValueError(f"Неизвестный размер астероида: {size}")
        if speed <= 0:
            raise ValueError("Скорость астероида должна быть положительной")
        rng = rng or random.Random()
        self.x = float(x)
        self.y = float(y)
        self.size = size
        self.radius = ASTEROID_SIZES[size]["radius"]
        self.speed = float(speed)
        self.drift = float(drift)
        #: Угол поворота (радианы) и скорость вращения (радиан/с).
        self.angle = 0.0
        self.spin = rng.uniform(-1.5, 1.5)
        #: «Неровность» краёв: множитель радиуса для каждой вершины.
        self._shape = [rng.uniform(0.75, 1.0) for _ in range(ASTEROID_VERTICES)]

    def update(self, dt: float) -> None:
        """Сдвигает и поворачивает астероид за один кадр."""
        self.x -= self.speed * dt
        self.y += self.drift * dt
        self.angle += self.spin * dt
        # Отскок от верхней и нижней границы, чтобы не улетал за экран.
        if self.y - self.radius < 0 and self.drift < 0:
            self.drift = -self.drift
        elif self.y + self.radius > SCREEN_HEIGHT and self.drift > 0:
            self.drift = -self.drift

    def split(self, rng: random.Random = None) -> list:
        """Раскалывает астероид на два меньших.

        Осколки разлетаются вверх и вниз и летят чуть быстрее.

        :param rng: генератор случайных чисел.
        :return: список из двух астероидов или пустой список,
            если астероид уже маленький.
        """
        smaller = ASTEROID_SPLITS_INTO[self.size]
        if smaller is None:
            return []
        rng = rng or random.Random()
        offset = ASTEROID_SIZES[smaller]["radius"] / 2
        pieces = []
        for sign in (-1, 1):
            pieces.append(Asteroid(
                x=self.x,
                y=self.y + sign * offset,
                size=smaller,
                speed=self.speed * 1.1,
                drift=self.drift + sign * rng.uniform(40, 80),
                rng=rng,
            ))
        return pieces

    @property
    def is_off_screen(self) -> bool:
        """``True``, если астероид полностью улетел за левый край."""
        return self.x + self.radius < 0

    def points(self) -> list:
        """Вершины многоугольника для отрисовки."""
        result = []
        for i, factor in enumerate(self._shape):
            a = self.angle + 2 * math.pi * i / len(self._shape)
            r = self.radius * factor
            result.append((self.x + r * math.cos(a), self.y + r * math.sin(a)))
        return result


class AsteroidSpawner:
    """Создаёт новые астероиды через равные промежутки времени.

    :param config: параметры сессии (сложность и скорость).
    :param rng: генератор случайных чисел; в тестах можно передать
        ``random.Random(seed)``, чтобы результат был предсказуемым.
    """

    def __init__(self, config: GameConfig, rng: random.Random = None):
        self.config = config
        self.rng = rng or random.Random()
        self._elapsed_ms = 0.0
        #: Текущий уровень: чем выше, тем чаще и быстрее астероиды.
        self.level = 1

    @property
    def interval_ms(self) -> float:
        """Пауза между астероидами (мс) с учётом уровня."""
        return self.config.spawn_interval / spawn_factor(self.level)

    def update(self, dt: float) -> list:
        """Отсчитывает время и возвращает новые астероиды (обычно 0 или 1).

        :param dt: время кадра в секундах.
        """
        self._elapsed_ms += dt * 1000
        spawned = []
        while self._elapsed_ms >= self.interval_ms:
            self._elapsed_ms -= self.interval_ms
            spawned.append(self.make_asteroid())
        return spawned

    def make_asteroid(self) -> Asteroid:
        """Создаёт астероид случайного размера за правым краем экрана."""
        size = self.rng.choice(list(ASTEROID_SIZES))
        radius = ASTEROID_SIZES[size]["radius"]
        factor = ASTEROID_SIZES[size]["speed_factor"]
        speed = (self.config.asteroid_speed * factor * speed_factor(self.level)
                 * self.rng.uniform(0.85, 1.2))
        return Asteroid(
            x=SCREEN_WIDTH + radius,
            y=self.rng.uniform(radius, SCREEN_HEIGHT - radius),
            size=size,
            speed=speed,
            drift=self.rng.uniform(-ASTEROID_MAX_DRIFT, ASTEROID_MAX_DRIFT),
            rng=self.rng,
        )
