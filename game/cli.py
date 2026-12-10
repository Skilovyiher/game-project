"""Разбор аргументов командной строки с помощью :mod:`argparse`."""

import argparse

from game.config import (
    DEFAULT_DIFFICULTY,
    DEFAULT_RESULTS_FILE,
    DIFFICULTIES,
    MAX_LIVES,
    MAX_SPEED,
    MIN_LIVES,
    MIN_SPEED,
    GameConfig,
)


def _speed(value: str) -> float:
    """Проверяет, что скорость — число в допустимом диапазоне."""
    try:
        speed = float(value)
    except ValueError:
        raise argparse.ArgumentTypeError(f"'{value}' не является числом")
    if not MIN_SPEED <= speed <= MAX_SPEED:
        raise argparse.ArgumentTypeError(
            f"скорость должна быть от {MIN_SPEED} до {MAX_SPEED}"
        )
    return speed


def _lives(value: str) -> int:
    """Проверяет, что количество жизней — целое число в допустимом диапазоне."""
    try:
        lives = int(value)
    except ValueError:
        raise argparse.ArgumentTypeError(f"'{value}' не является целым числом")
    if not MIN_LIVES <= lives <= MAX_LIVES:
        raise argparse.ArgumentTypeError(
            f"жизней должно быть от {MIN_LIVES} до {MAX_LIVES}"
        )
    return lives


def build_parser() -> argparse.ArgumentParser:
    """Создаёт парсер аргументов командной строки."""
    parser = argparse.ArgumentParser(
        prog="main.py",
        description="Star Drift — уворачивайся от астероидов и сбивай их.",
    )
    parser.add_argument("-p", "--player", default="Player", help="имя игрока")
    parser.add_argument(
        "-d",
        "--difficulty",
        choices=sorted(DIFFICULTIES),
        default=DEFAULT_DIFFICULTY,
        help="уровень сложности (по умолчанию: %(default)s)",
    )
    parser.add_argument(
        "-s",
        "--speed",
        type=_speed,
        default=1.0,
        help=f"множитель скорости игры от {MIN_SPEED} до {MAX_SPEED}",
    )
    parser.add_argument(
        "-l",
        "--lives",
        type=_lives,
        default=3,
        help=f"количество жизней от {MIN_LIVES} до {MAX_LIVES}",
    )
    parser.add_argument(
        "-r",
        "--results",
        default=DEFAULT_RESULTS_FILE,
        help="файл для сохранения результатов (по умолчанию results/results.json)",
    )
    return parser


def parse_args(argv=None) -> GameConfig:
    """Разбирает аргументы и возвращает :class:`GameConfig`.

    :param argv: список аргументов; если ``None``, берётся ``sys.argv``.
    """
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        return GameConfig(
            player=args.player,
            difficulty=args.difficulty,
            speed=args.speed,
            lives=args.lives,
            results_file=args.results,
        )
    except ValueError as error:
        parser.error(str(error))
