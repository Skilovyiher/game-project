"""Главный класс игры: окно pygame и игровой цикл."""

import random

import pygame

from game.asteroid import AsteroidSpawner
from game.config import (
    COLOR_ASTEROID,
    COLOR_ASTEROID_FILL,
    COLOR_BACKGROUND,
    COLOR_BULLET,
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
from game.mechanics import bullet_hits_asteroid, find_collision, points_for
from game.player import Ship, direction_from_keys


class Game:
    """Игровая сессия Star Drift.

    :param config: параметры сессии из командной строки.
    :param rng: генератор случайных чисел для астероидов.
    """

    def __init__(self, config: GameConfig, rng: random.Random = None):
        pygame.init()
        self.config = config
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption(TITLE)
        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font(None, 28)
        self.ship = Ship(bounds_height=SCREEN_HEIGHT)
        self.rng = rng or random.Random()
        self.spawner = AsteroidSpawner(config, self.rng)
        self.asteroids = []
        self.bullets = []
        self.lives = config.lives
        self.score = 0
        #: Сколько астероидов сбито за игру.
        self.destroyed = 0
        #: Сколько секунд длится текущая игра.
        self.elapsed = 0.0
        self.running = True
        self.game_over = False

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

    @staticmethod
    def read_fire() -> bool:
        """Зажат ли пробел (стрельба)."""
        return bool(pygame.key.get_pressed()[pygame.K_SPACE])

    # --- логика -----------------------------------------------------------

    def update(self, dt: float, direction: int = None, fire: bool = None) -> None:
        """Обновляет состояние игры за один кадр.

        :param dt: время кадра в секундах.
        :param direction: направление корабля; если ``None``, читается
            с клавиатуры.
        :param fire: стрелять ли; если ``None``, читается с клавиатуры.
        """
        if self.game_over:
            return
        if direction is None:
            direction = self.read_direction()
        if fire is None:
            fire = self.read_fire()
        self.elapsed += dt
        self.ship.update(direction, dt)
        if fire:
            bullet = self.ship.shoot()
            if bullet is not None:
                self.bullets.append(bullet)
        self.update_bullets(dt)
        self.update_asteroids(dt)
        self.check_hits()
        self.check_collisions()

    def update_bullets(self, dt: float) -> None:
        """Двигает пули и убирает улетевшие за экран."""
        for bullet in self.bullets:
            bullet.update(dt)
        self.bullets = [b for b in self.bullets if not b.is_off_screen]

    def check_hits(self) -> None:
        """Проверяет попадания пуль: начисляет очки и раскалывает астероиды."""
        for bullet in list(self.bullets):
            for asteroid in self.asteroids:
                if bullet_hits_asteroid(bullet, asteroid):
                    self.bullets.remove(bullet)
                    self.destroy_asteroid(asteroid)
                    break

    def destroy_asteroid(self, asteroid) -> None:
        """Сбивает астероид: очки, осколки, счётчик."""
        self.asteroids.remove(asteroid)
        self.asteroids.extend(asteroid.split(self.rng))
        self.score += points_for(asteroid.size, self.config.score_multiplier)
        self.destroyed += 1

    def update_asteroids(self, dt: float) -> None:
        """Создаёт новые астероиды, двигает их и убирает улетевшие."""
        self.asteroids.extend(self.spawner.update(dt))
        for asteroid in self.asteroids:
            asteroid.update(dt)
        self.asteroids = [a for a in self.asteroids if not a.is_off_screen]

    def check_collisions(self) -> None:
        """Отнимает жизнь, если астероид задел корабль."""
        asteroid = find_collision(self.ship, self.asteroids)
        if asteroid is None or not self.ship.take_hit():
            return
        self.asteroids.remove(asteroid)
        self.lives -= 1
        if self.lives <= 0:
            self.game_over = True
            self.running = False

    # --- отрисовка --------------------------------------------------------

    def draw_ship(self) -> None:
        """Рисует корабль и пламя двигателя (мигает, пока неуязвим)."""
        if self.ship.is_invulnerable and int(self.ship.invulnerable_time * 10) % 2:
            return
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

    def draw_asteroids(self) -> None:
        """Рисует все астероиды."""
        for asteroid in self.asteroids:
            points = asteroid.points()
            pygame.draw.polygon(self.screen, COLOR_ASTEROID_FILL, points)
            pygame.draw.polygon(self.screen, COLOR_ASTEROID, points, 2)

    def draw_bullets(self) -> None:
        """Рисует пули."""
        for bullet in self.bullets:
            pygame.draw.circle(self.screen, COLOR_BULLET,
                               (int(bullet.x), int(bullet.y)), bullet.radius)

    def draw_hud(self) -> None:
        """Выводит имя игрока, сложность, очки и оставшиеся жизни."""
        text = (f"{self.config.player}  |  {self.config.difficulty.upper()}"
                f"  |  SCORE {self.score}")
        surface = self.font.render(text, True, COLOR_TEXT)
        self.screen.blit(surface, (16, 12))
        # Жизни — маленькие кораблики в правом верхнем углу.
        for i in range(self.lives):
            x = SCREEN_WIDTH - 30 - i * 26
            pygame.draw.polygon(self.screen, COLOR_SHIP,
                                [(x + 18, 22), (x, 12), (x + 4, 22), (x, 32)])

    def draw(self) -> None:
        """Рисует кадр целиком."""
        self.screen.fill(COLOR_BACKGROUND)
        self.draw_asteroids()
        self.draw_bullets()
        self.draw_ship()
        self.draw_hud()
        pygame.display.flip()

    # --- цикл -------------------------------------------------------------

    def run(self) -> None:
        """Запускает игровой цикл до закрытия окна или конца жизней."""
        while self.running:
            dt = self.clock.tick(FPS) / 1000
            self.handle_events()
            self.update(dt)
            self.draw()
        pygame.quit()
