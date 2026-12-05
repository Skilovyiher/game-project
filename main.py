"""Точка входа игры Star Drift.

Пример запуска::

    python main.py --player Alex --difficulty hard
"""

from game.cli import parse_args


def main(argv=None):
    """Разбирает аргументы командной строки и запускает игру."""
    config = parse_args(argv)
    # Импорт здесь, чтобы `python main.py --help` работал и без pygame.
    from game.game import Game

    Game(config).run()
    return config


if __name__ == '__main__':
    main()
