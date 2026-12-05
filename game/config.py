"""Настройки игры Star Drift.

Модуль хранит константы окна и уровни сложности, а также класс
:class:`GameConfig`, в котором собраны параметры одной игровой сессии.
"""

from dataclasses import dataclass

#: Ширина игрового окна в пикселях.
SCREEN_WIDTH = 960
#: Высота игрового окна в пикселях.
SCREEN_HEIGHT = 540
#: Частота кадров.
FPS = 60
#: Заголовок окна.
TITLE = "Star Drift"

#: Цвета (неоновая палитра).
COLOR_BACKGROUND = (8, 6, 24)
COLOR_SHIP = (0, 240, 255)
COLOR_SHIP_CORE = (255, 255, 255)
COLOR_FLAME = (255, 90, 200)
COLOR_TEXT = (200, 200, 255)

#: Параметры корабля игрока.
SHIP_WIDTH = 48
SHIP_HEIGHT = 32
SHIP_X = 60
#: Ускорение корабля (пикс./с²).
SHIP_ACCELERATION = 2200.0
#: Максимальная скорость корабля (пикс./с).
SHIP_MAX_SPEED = 420.0
#: Торможение, когда клавиши не нажаты (пикс./с²).
SHIP_FRICTION = 1800.0

#: Параметры уровней сложности:
#: ``spawn_interval`` — пауза между появлением астероидов (мс),
#: ``asteroid_speed`` — базовая скорость астероидов (пикс./кадр),
#: ``score_multiplier`` — множитель очков.
DIFFICULTIES = {
    "easy": {"spawn_interval": 1400, "asteroid_speed": 3.0, "score_multiplier": 1.0},
    "normal": {"spawn_interval": 1000, "asteroid_speed": 4.0, "score_multiplier": 1.5},
    "hard": {"spawn_interval": 650, "asteroid_speed": 5.5, "score_multiplier": 2.0},
}

#: Сложность по умолчанию.
DEFAULT_DIFFICULTY = "normal"
#: Допустимый диапазон множителя скорости игры.
MIN_SPEED, MAX_SPEED = 0.5, 3.0
#: Допустимый диапазон количества жизней (попыток).
MIN_LIVES, MAX_LIVES = 1, 9


@dataclass
class GameConfig:
    """Параметры игровой сессии.

    :param player: имя игрока.
    :param difficulty: уровень сложности (ключ из :data:`DIFFICULTIES`).
    :param speed: множитель скорости игры.
    :param lives: количество жизней (попыток).
    :param results_file: путь к JSON-файлу с результатами.
    """

    player: str = "Player"
    difficulty: str = DEFAULT_DIFFICULTY
    speed: float = 1.0
    lives: int = 3
    results_file: str = "results/results.json"

    def __post_init__(self):
        self.player = self.player.strip()
        if not self.player:
            raise ValueError("Имя игрока не может быть пустым")
        if self.difficulty not in DIFFICULTIES:
            raise ValueError(f"Неизвестная сложность: {self.difficulty}")
        if not MIN_SPEED <= self.speed <= MAX_SPEED:
            raise ValueError(f"Скорость должна быть от {MIN_SPEED} до {MAX_SPEED}")
        if not MIN_LIVES <= self.lives <= MAX_LIVES:
            raise ValueError(f"Жизней должно быть от {MIN_LIVES} до {MAX_LIVES}")

    @property
    def spawn_interval(self) -> int:
        """Пауза между астероидами с учётом скорости игры (мс)."""
        base = DIFFICULTIES[self.difficulty]["spawn_interval"]
        return int(base / self.speed)

    @property
    def asteroid_speed(self) -> float:
        """Скорость астероидов с учётом скорости игры."""
        return DIFFICULTIES[self.difficulty]["asteroid_speed"] * self.speed

    @property
    def score_multiplier(self) -> float:
        """Множитель очков для выбранной сложности."""
        return DIFFICULTIES[self.difficulty]["score_multiplier"]
