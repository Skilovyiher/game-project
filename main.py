"""Точка входа игры Star Drift.

Пример запуска::

    python main.py --player Alex --difficulty hard
"""

from game.cli import parse_args


def main(argv=None):
    """Разбирает аргументы командной строки и запускает игру."""
    config = parse_args(argv)
    print(
        f"Игрок: {config.player} | сложность: {config.difficulty} | "
        f"скорость: x{config.speed} | жизней: {config.lives}"
    )
    # Игровое окно на pygame появится на следующем этапе.
    return config


if __name__ == '__main__':
    main()
