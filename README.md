# Star Drift

Аркада на Python и pygame по мотивам Asteroids. Кораблик держится у левого края экрана и двигается вверх и вниз, а справа на него летят астероиды. От них нужно уворачиваться и сбивать их.

> Проект в разработке. Сейчас готов каркас: запуск, аргументы командной строки и настройки сложности.

## Установка

```bash
pip install -r requirements.txt
```

## Запуск

```bash
python main.py --player Alex --difficulty hard
```

| Параметр | Короткий | Описание | По умолчанию |
|---|---|---|---|
| `--player` | `-p` | имя игрока | `Player` |
| `--difficulty` | `-d` | `easy`, `normal` или `hard` | `normal` |
| `--speed` | `-s` | множитель скорости, от 0.5 до 3.0 | `1.0` |
| `--lives` | `-l` | количество жизней, от 1 до 9 | `3` |
| `--results` | `-r` | файл с результатами | `results/results.json` |

## Тесты

```bash
python -m unittest discover -s tests -t .
```

## Структура

```
game-project/
├── main.py          # точка входа
├── game/            # пакет с игровой логикой
│   ├── config.py    # настройки и уровни сложности
│   └── cli.py       # аргументы командной строки (argparse)
├── tests/           # тесты unittest
└── results/         # результаты игр в JSON
```
