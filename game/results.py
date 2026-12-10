"""Сохранение результатов игровых сессий в JSON.

Все результаты хранятся в одном файле в виде списка словарей.
Каждая законченная игра добавляет в конец списка одну запись.
"""

import json
import os
from dataclasses import asdict, dataclass, field
from datetime import datetime

#: Формат даты и времени в файле результатов.
DATE_FORMAT = "%Y-%m-%d %H:%M:%S"


def _now() -> str:
    """Текущие дата и время строкой."""
    return datetime.now().strftime(DATE_FORMAT)


@dataclass
class GameResult:
    """Результат одной игры.

    :param player: имя игрока.
    :param difficulty: уровень сложности.
    :param speed: множитель скорости игры.
    :param score: набранные очки.
    :param attempt: номер попытки с момента запуска программы.
    :param lives: сколько жизней (попыток) давалось на игру.
    :param lives_left: сколько жизней осталось в конце.
    :param level: до какого уровня дошёл игрок.
    :param asteroids_destroyed: сколько астероидов сбито.
    :param duration: длительность игры в секундах.
    :param bonuses_collected: сколько бонусов подобрано.
    :param date: дата и время окончания игры.
    """

    player: str
    difficulty: str
    speed: float
    score: int
    attempt: int
    lives: int
    lives_left: int
    level: int
    asteroids_destroyed: int
    duration: float
    bonuses_collected: int = 0
    date: str = field(default_factory=_now)

    def to_dict(self) -> dict:
        """Словарь для записи в JSON."""
        data = asdict(self)
        data["duration"] = round(self.duration, 1)
        return data

    @classmethod
    def from_dict(cls, data: dict) -> "GameResult":
        """Создаёт результат из словаря, прочитанного из JSON."""
        names = cls.__dataclass_fields__
        return cls(**{key: value for key, value in data.items() if key in names})


def load_results(path: str) -> list:
    """Читает все результаты из файла.

    Если файла нет, он пустой или повреждён, возвращается пустой список.
    Повреждённый файл переименовывается в ``*.bak``, чтобы не потерять данные.

    :param path: путь к JSON-файлу.
    :return: список словарей с результатами.
    """
    if not os.path.exists(path):
        return []
    try:
        with open(path, encoding="utf-8") as file:
            data = json.load(file)
    except (json.JSONDecodeError, UnicodeDecodeError):
        os.replace(path, path + ".bak")
        return []
    return data if isinstance(data, list) else []


def save_result(path: str, result: GameResult) -> None:
    """Добавляет результат в конец файла (создаёт файл и папку при необходимости).

    :param path: путь к JSON-файлу.
    :param result: результат игры.
    """
    results = load_results(path)
    results.append(result.to_dict())
    folder = os.path.dirname(path)
    if folder:
        os.makedirs(folder, exist_ok=True)
    with open(path, "w", encoding="utf-8") as file:
        json.dump(results, file, ensure_ascii=False, indent=2)


def best_score(results: list, player: str = None) -> int:
    """Лучший результат среди всех игр или игр одного игрока.

    :param results: список словарей из :func:`load_results`.
    :param player: имя игрока; если ``None``, ищем среди всех.
    :return: рекорд или ``0``, если подходящих игр нет.
    """
    scores = [r.get("score", 0) for r in results
              if player is None or r.get("player") == player]
    return max(scores, default=0)


def top_results(results: list, count: int = 5) -> list:
    """Лучшие ``count`` результатов по очкам (по убыванию)."""
    return sorted(results, key=lambda r: r.get("score", 0), reverse=True)[:count]
