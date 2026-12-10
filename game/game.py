"""Главный класс игры: окно pygame, состояния и игровой цикл."""

import random

import pygame

from game.asteroid import AsteroidSpawner
from game.config import (
    COLOR_ASTEROID,
    COLOR_ASTEROID_FILL,
    COLOR_BACKGROUND,
    COLOR_BULLET,
    COLOR_FLAME,
    COLOR_LIFE,
    COLOR_OVERLAY,
    COLOR_SHIELD,
    COLOR_SHIP,
    COLOR_SHIP_CORE,
    COLOR_STAR,
    COLOR_TEXT,
    COLOR_TITLE,
    FONT_NAMES,
    FPS,
    MAX_LIVES,
    SCREEN_HEIGHT,
    SCREEN_WIDTH,
    TITLE,
    GameConfig,
)
from game.mechanics import (
    bullet_hits_asteroid,
    find_collision,
    level_for_time,
    points_for,
    ship_touches_powerup,
)
from game.player import Ship, direction_from_keys
from game.powerup import LIFE, SHIELD, PowerUpSpawner
from game.starfield import Starfield
from game.results import GameResult, best_score, load_results, save_result

#: Состояния игры.
PLAYING = "playing"
PAUSED = "paused"
GAME_OVER = "game_over"


class Game:
    """Игровая сессия Star Drift.

    Игра может находиться в одном из состояний: :data:`PLAYING`,
    :data:`PAUSED` или :data:`GAME_OVER`. После конца игры её можно
    начать заново клавишей R — это следующая попытка.

    :param config: параметры сессии из командной строки.
    :param rng: генератор случайных чисел для астероидов.
    """

    def __init__(self, config: GameConfig, rng: random.Random = None):
        pygame.init()
        self.config = config
        self.rng = rng or random.Random()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption(TITLE)
        self.clock = pygame.time.Clock()
        self.font = pygame.font.SysFont(FONT_NAMES, 22)
        self.big_font = pygame.font.SysFont(FONT_NAMES, 64, bold=True)
        self.running = True
        self.starfield = Starfield(self.rng)
        #: Номер попытки (игры) с момента запуска программы.
        self.attempt = 0
        self.reset()

    def reset(self) -> None:
        """Начинает новую игру (новую попытку)."""
        self.attempt += 1
        self.ship = Ship(bounds_height=SCREEN_HEIGHT)
        self.spawner = AsteroidSpawner(self.config, self.rng)
        self.asteroids = []
        self.bullets = []
        self.powerup_spawner = PowerUpSpawner(self.rng)
        self.powerups = []
        #: Сколько бонусов подобрано за игру.
        self.bonuses = 0
        self.lives = self.config.lives
        self.score = 0
        #: Сколько астероидов сбито за игру.
        self.destroyed = 0
        #: Сколько секунд длится текущая игра (без пауз).
        self.elapsed = 0.0
        self.level = 1
        self.state = PLAYING
        #: Сохранён ли уже результат этой игры.
        self.result_saved = False
        #: Рекорд игрока (обновляется в конце игры).
        self.best = 0

    @property
    def game_over(self) -> bool:
        """``True``, если игра закончилась (жизни кончились)."""
        return self.state == GAME_OVER

    @property
    def paused(self) -> bool:
        """``True``, если игра на паузе."""
        return self.state == PAUSED

    # --- ввод -------------------------------------------------------------

    def handle_events(self) -> None:
        """Обрабатывает клавиши: Esc — выход, P — пауза, R — новая игра."""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.quit()
            elif event.type == pygame.KEYDOWN:
                self.handle_key(event.key)

    def handle_key(self, key: int) -> None:
        """Реагирует на нажатие одной клавиши."""
        if key == pygame.K_ESCAPE:
            self.quit()
        elif key == pygame.K_p:
            self.toggle_pause()
        elif key == pygame.K_r and self.game_over:
            self.reset()

    def toggle_pause(self) -> None:
        """Ставит игру на паузу или снимает с неё."""
        if self.state == PLAYING:
            self.state = PAUSED
        elif self.state == PAUSED:
            self.state = PLAYING

    def quit(self) -> None:
        """Завершает игровой цикл.

        Если игрок выходит посреди игры, результат тоже сохраняется.
        """
        if self.state != GAME_OVER and self.elapsed >= 1:
            self.save_session()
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
        if self.state == GAME_OVER:
            self.starfield.update(dt)  # фон продолжает лететь за экраном итогов
        if self.state != PLAYING:
            return
        if direction is None:
            direction = self.read_direction()
        if fire is None:
            fire = self.read_fire()
        self.elapsed += dt
        self.starfield.update(dt)
        self.level = level_for_time(self.elapsed)
        self.spawner.level = self.level
        self.ship.update(direction, dt)
        if fire:
            bullet = self.ship.shoot()
            if bullet is not None:
                self.bullets.append(bullet)
        self.update_bullets(dt)
        self.update_asteroids(dt)
        self.update_powerups(dt)
        self.check_hits()
        self.check_powerups()
        self.check_collisions()

    def update_bullets(self, dt: float) -> None:
        """Двигает пули и убирает улетевшие за экран."""
        for bullet in self.bullets:
            bullet.update(dt)
        self.bullets = [b for b in self.bullets if not b.is_off_screen]

    def update_asteroids(self, dt: float) -> None:
        """Создаёт новые астероиды, двигает их и убирает улетевшие."""
        self.asteroids.extend(self.spawner.update(dt))
        for asteroid in self.asteroids:
            asteroid.update(dt)
        self.asteroids = [a for a in self.asteroids if not a.is_off_screen]

    def update_powerups(self, dt: float) -> None:
        """Выпускает новые бонусы, двигает их и убирает улетевшие."""
        self.powerups.extend(self.powerup_spawner.update(dt))
        for powerup in self.powerups:
            powerup.update(dt)
        self.powerups = [p for p in self.powerups if not p.is_off_screen]

    def check_powerups(self) -> None:
        """Подбирает бонусы, которых коснулся корабль."""
        for powerup in list(self.powerups):
            if ship_touches_powerup(self.ship, powerup):
                self.powerups.remove(powerup)
                self.collect(powerup)

    def collect(self, powerup) -> None:
        """Применяет бонус: щит или лишняя жизнь (не больше максимума)."""
        if powerup.kind == SHIELD:
            self.ship.activate_shield()
        elif powerup.kind == LIFE:
            self.lives = min(MAX_LIVES, self.lives + 1)
        self.bonuses += 1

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

    def check_collisions(self) -> None:
        """Отнимает жизнь, если астероид задел корабль."""
        asteroid = find_collision(self.ship, self.asteroids)
        if asteroid is None or not self.ship.take_hit():
            return
        self.asteroids.remove(asteroid)
        self.lives -= 1
        if self.lives <= 0:
            self.end_game()

    def end_game(self) -> None:
        """Переводит игру в состояние «конец игры» и сохраняет результат."""
        self.state = GAME_OVER
        self.save_session()

    # --- результаты -------------------------------------------------------

    def make_result(self) -> GameResult:
        """Собирает результат текущей игры."""
        return GameResult(
            player=self.config.player,
            difficulty=self.config.difficulty,
            speed=self.config.speed,
            score=self.score,
            attempt=self.attempt,
            lives=self.config.lives,
            lives_left=max(0, self.lives),
            level=self.level,
            asteroids_destroyed=self.destroyed,
            duration=self.elapsed,
            bonuses_collected=self.bonuses,
        )

    def save_session(self) -> None:
        """Сохраняет результат в JSON (один раз за игру) и обновляет рекорд."""
        path = self.config.results_file
        if not self.result_saved:
            try:
                save_result(path, self.make_result())
                self.result_saved = True
            except OSError as error:
                print(f"Не удалось сохранить результат: {error}")
        try:
            self.best = best_score(load_results(path), self.config.player)
        except OSError:
            self.best = self.score

    # --- отрисовка --------------------------------------------------------

    def draw_stars(self) -> None:
        """Рисует звёздный фон."""
        for star in self.starfield.stars:
            pygame.draw.rect(self.screen, COLOR_STAR,
                             (int(star.x), int(star.y), star.size, star.size))

    def draw_powerups(self) -> None:
        """Рисует бонусы: пульсирующие кружки с буквой S (щит) или + (жизнь)."""
        for powerup in self.powerups:
            color = COLOR_SHIELD if powerup.kind == SHIELD else COLOR_LIFE
            pulse = 2 if int(powerup.age * 4) % 2 else 0
            center = (int(powerup.x), int(powerup.y))
            pygame.draw.circle(self.screen, color, center, powerup.radius + pulse, 2)
            label = self.font.render("S" if powerup.kind == SHIELD else "+", True, color)
            self.screen.blit(label, label.get_rect(center=center))

    def draw_ship(self) -> None:
        """Рисует щит, корабль и пламя двигателя (мигает, пока неуязвим)."""
        if self.ship.has_shield:
            cx, cy = self.ship.center
            pygame.draw.circle(self.screen, COLOR_SHIELD, (int(cx), int(cy)),
                               self.ship.width // 2 + 10, 2)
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
        """Выводит имя игрока, сложность, уровень, очки и жизни."""
        text = (f"{self.config.player}  |  {self.config.difficulty.upper()}"
                f"  |  LEVEL {self.level}  |  SCORE {self.score}")
        surface = self.font.render(text, True, COLOR_TEXT)
        self.screen.blit(surface, (16, 12))
        # Жизни — маленькие кораблики в правом верхнем углу.
        for i in range(self.lives):
            x = SCREEN_WIDTH - 30 - i * 26
            pygame.draw.polygon(self.screen, COLOR_SHIP,
                                [(x + 18, 22), (x, 12), (x + 4, 22), (x, 32)])

    def draw_centered(self, text: str, font, color, y: int) -> None:
        """Выводит строку по центру экрана на высоте ``y``."""
        surface = font.render(text, True, color)
        self.screen.blit(surface, surface.get_rect(center=(SCREEN_WIDTH // 2, y)))

    def draw_overlay(self, title: str, lines: list) -> None:
        """Затемняет экран и выводит заголовок и строки под ним."""
        shade = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        shade.fill(COLOR_OVERLAY)
        self.screen.blit(shade, (0, 0))
        y = SCREEN_HEIGHT // 2 - 60
        self.draw_centered(title, self.big_font, COLOR_TITLE, y)
        for i, line in enumerate(lines):
            self.draw_centered(line, self.font, COLOR_TEXT, y + 70 + i * 34)

    def game_over_lines(self) -> list:
        """Строки итогов на экране конца игры."""
        lines = [
            f"SCORE {self.score}   |   ASTEROIDS {self.destroyed}   |   LEVEL {self.level}",
            f"BEST {self.best}",
            "R - play again     ESC - exit",
        ]
        if self.score > 0 and self.score >= self.best:
            lines.insert(1, "NEW RECORD!")
        return lines

    def draw(self) -> None:
        """Рисует кадр целиком."""
        self.screen.fill(COLOR_BACKGROUND)
        self.draw_stars()
        self.draw_powerups()
        self.draw_asteroids()
        self.draw_bullets()
        if not self.game_over:
            self.draw_ship()
        self.draw_hud()
        if self.paused:
            self.draw_overlay("PAUSE", ["P - continue     ESC - exit"])
        elif self.game_over:
            self.draw_overlay("GAME OVER", self.game_over_lines())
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
