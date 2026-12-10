"""Звёздный фон с эффектом параллакса.

Звёзды разбиты на слои: дальние маленькие и медленные, ближние крупные
и быстрые. Из-за разной скорости слоёв кажется, что корабль летит вперёд.
"""

import random

from game.config import SCREEN_HEIGHT, SCREEN_WIDTH, STAR_LAYERS


class Star:
    """Одна звезда.

    :param x: координата по горизонтали.
    :param y: координата по вертикали.
    :param speed: скорость (пикс./с).
    :param size: размер в пикселях.
    """

    def __init__(self, x: float, y: float, speed: float, size: int):
        self.x = float(x)
        self.y = float(y)
        self.speed = float(speed)
        self.size = size


class Starfield:
    """Набор звёзд из нескольких слоёв.

    :param rng: генератор случайных чисел.
    :param layers: описание слоёв (по умолчанию :data:`~game.config.STAR_LAYERS`).
    """

    def __init__(self, rng: random.Random = None, layers: list = None):
        self.rng = rng or random.Random()
        self.stars = []
        for layer in layers or STAR_LAYERS:
            for _ in range(layer["count"]):
                self.stars.append(Star(
                    x=self.rng.uniform(0, SCREEN_WIDTH),
                    y=self.rng.uniform(0, SCREEN_HEIGHT),
                    speed=layer["speed"],
                    size=layer["size"],
                ))

    def update(self, dt: float) -> None:
        """Сдвигает звёзды влево; ушедшие за край появляются справа."""
        for star in self.stars:
            star.x -= star.speed * dt
            if star.x < 0:
                star.x += SCREEN_WIDTH
                star.y = self.rng.uniform(0, SCREEN_HEIGHT)
