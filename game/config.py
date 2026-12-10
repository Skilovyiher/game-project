"""Настройки игры Star Drift.

Модуль хранит константы окна и уровни сложности, а также класс
:class:`GameConfig`, в котором собраны параметры одной игровой сессии.
"""

import os
from dataclasses import dataclass

#: Корневая папка проекта (где лежит main.py).
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
#: Файл результатов по умолчанию — results/results.json в корне проекта,
#: из какой бы папки ни запускали игру.
DEFAULT_RESULTS_FILE = os.path.join(PROJECT_ROOT, "results", "results.json")

#: Ширина игрового окна в пикселях.
SCREEN_WIDTH = 960
#: Высота игрового окна в пикселях.
SCREEN_HEIGHT = 540
#: Частота кадров.
FPS = 60
#: Заголовок окна.
TITLE = "Star Drift"
#: Шрифты по порядку предпочтения (нужна поддержка кириллицы для имён).
FONT_NAMES = "arial,segoeui,dejavusans,liberationsans"

#: Цвета (неоновая палитра).
COLOR_BACKGROUND = (8, 6, 24)
COLOR_SHIP = (0, 240, 255)
COLOR_SHIP_CORE = (255, 255, 255)
COLOR_FLAME = (255, 90, 200)
COLOR_TEXT = (200, 200, 255)
COLOR_ASTEROID = (255, 150, 60)
COLOR_ASTEROID_FILL = (40, 22, 30)
COLOR_BULLET = (255, 255, 120)
COLOR_TITLE = (255, 90, 200)
COLOR_OVERLAY = (0, 0, 0, 160)
COLOR_SHIELD = (90, 160, 255)
COLOR_LIFE = (120, 255, 140)
COLOR_STAR = (230, 230, 255)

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

#: Сколько секунд корабль неуязвим после столкновения.
SHIP_INVULNERABILITY = 1.5
#: Доля размера корабля, которая считается при столкновении
#: (хитбокс чуть меньше картинки, чтобы игра была честнее).
SHIP_HITBOX_SCALE = 0.7

#: Пауза между выстрелами (с).
SHOOT_COOLDOWN = 0.22
#: Скорость пули (пикс./с) и её радиус.
BULLET_SPEED = 720.0
BULLET_RADIUS = 3

#: Размеры астероидов: радиус в пикселях и множитель скорости
#: (маленькие летят быстрее).
ASTEROID_SIZES = {
    "large": {"radius": 40, "speed_factor": 0.8},
    "medium": {"radius": 26, "speed_factor": 1.0},
    "small": {"radius": 16, "speed_factor": 1.3},
}
#: На какие астероиды раскалывается сбитый астероид
#: (``None`` — маленький просто разрушается).
ASTEROID_SPLITS_INTO = {"large": "medium", "medium": "small", "small": None}
#: Очки за сбитый астероид (до умножения на множитель сложности).
#: Маленькие труднее попасть, поэтому они дороже.
ASTEROID_POINTS = {"large": 20, "medium": 50, "small": 100}
#: Максимальная вертикальная скорость дрейфа астероида (пикс./с).
ASTEROID_MAX_DRIFT = 40.0

#: Бонусы: как часто появляются (с), скорость (пикс./с), радиус.
POWERUP_INTERVAL = 12.0
POWERUP_SPEED = 150.0
POWERUP_RADIUS = 12
#: Виды бонусов и их вероятность: щит и лишняя жизнь.
POWERUP_WEIGHTS = {"shield": 0.65, "life": 0.35}
#: Сколько секунд держится щит.
SHIELD_DURATION = 6.0

#: Звёздный фон: слои (скорость в пикс./с, количество звёзд, размер).
STAR_LAYERS = [
    {"speed": 20.0, "count": 60, "size": 1},
    {"speed": 60.0, "count": 35, "size": 2},
    {"speed": 140.0, "count": 15, "size": 3},
]

#: Через сколько секунд игры повышается уровень.
LEVEL_DURATION = 30.0
#: Максимальный уровень.
MAX_LEVEL = 10
#: Насколько с каждым уровнем чаще появляются астероиды (доля).
LEVEL_SPAWN_BONUS = 0.12
#: Насколько с каждым уровнем быстрее летят астероиды (доля).
LEVEL_SPEED_BONUS = 0.06

#: Параметры уровней сложности:
#: ``spawn_interval`` — пауза между появлением астероидов (мс),
#: ``asteroid_speed`` — базовая скорость астероидов (пикс./с),
#: ``score_multiplier`` — множитель очков.
DIFFICULTIES = {
    "easy": {"spawn_interval": 1400, "asteroid_speed": 180.0, "score_multiplier": 1.0},
    "normal": {"spawn_interval": 1000, "asteroid_speed": 240.0, "score_multiplier": 1.5},
    "hard": {"spawn_interval": 650, "asteroid_speed": 330.0, "score_multiplier": 2.0},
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
    results_file: str = DEFAULT_RESULTS_FILE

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
