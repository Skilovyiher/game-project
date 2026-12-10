"""Пули, которыми стреляет корабль."""

from game.config import BULLET_RADIUS, BULLET_SPEED, SCREEN_WIDTH


class Bullet:
    """Пуля, летящая слева направо.

    :param x: координата центра по горизонтали.
    :param y: координата центра по вертикали.
    :param speed: скорость (пикс./с).
    """

    def __init__(self, x: float, y: float, speed: float = BULLET_SPEED):
        self.x = float(x)
        self.y = float(y)
        self.speed = float(speed)
        self.radius = BULLET_RADIUS

    def update(self, dt: float) -> None:
        """Сдвигает пулю вправо за один кадр."""
        self.x += self.speed * dt

    @property
    def is_off_screen(self) -> bool:
        """``True``, если пуля улетела за правый край экрана."""
        return self.x - self.radius > SCREEN_WIDTH
