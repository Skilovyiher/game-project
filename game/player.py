"""Корабль игрока.

Логика корабля не зависит от pygame: класс хранит координаты и скорость,
а отрисовкой занимается :class:`game.game.Game`. Благодаря этому корабль
легко проверять тестами.
"""

from game.bullet import Bullet
from game.config import (
    SCREEN_HEIGHT,
    SHOOT_COOLDOWN,
    SHIP_ACCELERATION,
    SHIP_FRICTION,
    SHIP_HEIGHT,
    SHIP_INVULNERABILITY,
    SHIP_MAX_SPEED,
    SHIP_WIDTH,
    SHIP_X,
    SHIELD_DURATION,
)


def direction_from_keys(up: bool, down: bool) -> int:
    """Переводит нажатые клавиши в направление движения.

    :param up: нажата клавиша «вверх».
    :param down: нажата клавиша «вниз».
    :return: ``-1`` — вверх, ``1`` — вниз, ``0`` — стоим
        (ничего не нажато или нажаты обе клавиши).
    """
    return int(bool(down)) - int(bool(up))


class Ship:
    """Корабль, который двигается по вертикали у левого края экрана.

    Движение плавное: при нажатой клавише корабль разгоняется,
    а когда клавиши отпущены — тормозит.

    :param x: координата левого края.
    :param y: координата верхнего края.
    :param bounds_height: высота поля, за которое нельзя вылетать.
    """

    def __init__(self, x: float = SHIP_X, y: float = None,
                 bounds_height: int = SCREEN_HEIGHT):
        self.width = SHIP_WIDTH
        self.height = SHIP_HEIGHT
        self.bounds_height = bounds_height
        self.x = float(x)
        if y is None:
            y = (bounds_height - self.height) / 2
        self.y = float(y)
        #: Текущая вертикальная скорость (пикс./с), минус — вверх.
        self.velocity = 0.0
        #: Сколько секунд ещё длится неуязвимость после удара.
        self.invulnerable_time = 0.0
        #: Сколько секунд осталось до следующего выстрела.
        self.shoot_cooldown = 0.0
        #: Сколько секунд ещё действует щит.
        self.shield_time = 0.0

    @property
    def has_shield(self) -> bool:
        """``True``, пока действует щит."""
        return self.shield_time > 0

    def activate_shield(self, duration: float = SHIELD_DURATION) -> None:
        """Включает щит (или продлевает его до ``duration`` секунд)."""
        self.shield_time = max(self.shield_time, duration)

    @property
    def can_shoot(self) -> bool:
        """``True``, если оружие перезарядилось."""
        return self.shoot_cooldown <= 0

    def shoot(self):
        """Стреляет из носа корабля.

        :return: новая :class:`~game.bullet.Bullet` или ``None``,
            если оружие ещё перезаряжается.
        """
        if not self.can_shoot:
            return None
        self.shoot_cooldown = SHOOT_COOLDOWN
        return Bullet(self.x + self.width, self.y + self.height / 2)

    @property
    def is_invulnerable(self) -> bool:
        """``True``, пока корабль неуязвим после столкновения."""
        return self.invulnerable_time > 0

    def take_hit(self) -> bool:
        """Обрабатывает удар астероида.

        Щит поглощает удар и исчезает, жизнь при этом не теряется.

        :return: ``True``, если удар засчитан (нужно отнять жизнь);
            ``False``, если корабль был неуязвим или его спас щит.
        """
        if self.is_invulnerable:
            return False
        self.invulnerable_time = SHIP_INVULNERABILITY
        if self.has_shield:
            self.shield_time = 0.0
            return False
        return True

    @property
    def rect(self) -> tuple:
        """Прямоугольник корабля ``(x, y, ширина, высота)``."""
        return (self.x, self.y, self.width, self.height)

    @property
    def center(self) -> tuple:
        """Центр корабля ``(x, y)``."""
        return (self.x + self.width / 2, self.y + self.height / 2)

    @property
    def is_moving(self) -> bool:
        """``True``, если корабль сейчас движется."""
        return self.velocity != 0

    def update(self, direction: int, dt: float) -> None:
        """Обновляет скорость и положение корабля за один кадр.

        :param direction: направление: ``-1`` вверх, ``1`` вниз, ``0`` нет ввода.
        :param dt: время кадра в секундах.
        """
        if self.invulnerable_time > 0:
            self.invulnerable_time = max(0.0, self.invulnerable_time - dt)
        if self.shield_time > 0:
            self.shield_time = max(0.0, self.shield_time - dt)
        if self.shoot_cooldown > 0:
            self.shoot_cooldown = max(0.0, self.shoot_cooldown - dt)
        if direction:
            self.velocity += direction * SHIP_ACCELERATION * dt
        else:
            self._brake(dt)
        self.velocity = max(-SHIP_MAX_SPEED, min(SHIP_MAX_SPEED, self.velocity))
        self.y += self.velocity * dt
        self._keep_in_bounds()

    def _brake(self, dt: float) -> None:
        """Плавно гасит скорость до нуля."""
        step = SHIP_FRICTION * dt
        if abs(self.velocity) <= step:
            self.velocity = 0.0
        elif self.velocity > 0:
            self.velocity -= step
        else:
            self.velocity += step

    def _keep_in_bounds(self) -> None:
        """Не даёт кораблю вылететь за верх и низ поля."""
        top, bottom = 0.0, float(self.bounds_height - self.height)
        if self.y < top:
            self.y, self.velocity = top, 0.0
        elif self.y > bottom:
            self.y, self.velocity = bottom, 0.0

    def points(self) -> list:
        """Вершины корпуса для отрисовки (нос смотрит вправо)."""
        x, y, w, h = self.rect
        return [
            (x + w, y + h / 2),       # нос
            (x, y),                   # верхнее крыло
            (x + w * 0.25, y + h / 2),  # выемка у двигателя
            (x, y + h),               # нижнее крыло
        ]
