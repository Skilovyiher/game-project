"""Главный класс игры: окно pygame и игровой цикл."""

import random

import pygame

from game.config import (
    COLOR_BACKGROUND,
    COLOR_FLAME,
    COLOR_SHIP,
    COLOR_SHIP_CORE,
    COLOR_TEXT,
    FPS,
    SCREEN_HEIGHT,
    SCREEN_WIDTH,
    TITLE,
    GameConfig,
)
from game.player import Ship, direction_from_keys


class Game:
    """Игровая сессия Star Drift.

    :param config: параметры сессии из командной строки.
    """

    def __init__(self, config: GameConfig):
        pygame.init()
        self.config = config
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption(TITLE)
        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font(None, 28)
        self.ship = Ship(bounds_height=SCREEN_HEIGHT)
        self.running = True

    # --- ввод -------------------------------------------------------------

    def handle_events(self) -> None:
        """Обрабатывает закрытие окна и клавишу Esc."""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                self.running = False

    @staticmethod
    def read_direction() -> int:
        """Направление движения по клавишам ↑/↓ или W/S."""
        keys = pygame.key.get_pressed()
        up = keys[pygame.K_UP] or keys[pygame.K_w]
        down = keys[pygame.K_DOWN] or keys[pygame.K_s]
        return direction_from_keys(up, down)

    # --- логика -----------------------------------------------------------

    def update(self, dt: float, direction: int = None) -> None:
        """Обновляет состояние игры за один кадр.

        :param dt: время кадра в секундах.
        :param direction: направление корабля; если ``None``, читается
            с клавиатуры.
        """
        if direction is None:
            direction = self.read_direction()
        self.ship.update(direction, dt)

    # --- отрисовка --------------------------------------------------------

    def draw_ship(self) -> None:
        """Рисует корабль и пламя двигателя."""
        x, y, w, h = self.ship.rect
        if self.ship.is_moving:
            flame = random.uniform(10, 18)
            pygame.draw.polygon(self.screen, COLOR_FLAME, [
                (x + w * 0.25, y + h * 0.35),
                (x + w * 0.25 - flame, y + h / 2),
                (x + w * 0.25, y + h * 0.65),
            ])
        pygame.draw.polygon(self.screen, COLOR_SHIP, self.ship.points())
        pygame.draw.polygon(self.screen, COLOR_SHIP_CORE, self.ship.points(), 2)

    def draw_hud(self) -> None:
        """Выводит имя игрока и сложность."""
        text = f"{self.config.player}  |  {self.config.difficulty.upper()}"
        surface = self.font.render(text, True, COLOR_TEXT)
        self.screen.blit(surface, (16, 12))

    def draw(self) -> None:
        """Рисует кадр целиком."""
        self.screen.fill(COLOR_BACKGROUND)
        self.draw_ship()
        self.draw_hud()
        pygame.display.flip()

    # --- цикл -------------------------------------------------------------

    def run(self) -> None:
        """Запускает игровой цикл до закрытия окна."""
        while self.running:
            dt = self.clock.tick(FPS) / 1000
            self.handle_events()
            self.update(dt)
            self.draw()
        pygame.quit()
