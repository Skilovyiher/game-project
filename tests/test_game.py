import os
import unittest

# Окно не открывается: pygame рисует в память.
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

try:
    import pygame
except ImportError:  # pragma: no cover
    pygame = None

import random
import tempfile

from game.asteroid import Asteroid
from game.config import MAX_LIVES, GameConfig
from game.powerup import LIFE, SHIELD, PowerUp
from game.results import load_results


@unittest.skipIf(pygame is None, "pygame не установлен")
class TestGame(unittest.TestCase):
    def setUp(self):
        from game.game import Game
        self.tmp = tempfile.TemporaryDirectory()
        self.results = os.path.join(self.tmp.name, "results.json")
        config = GameConfig(player="Tester", lives=2, results_file=self.results)
        self.game = Game(config, random.Random(1))

    def tearDown(self):
        pygame.quit()
        self.tmp.cleanup()

    def test_starts_running(self):
        self.assertTrue(self.game.running)

    def test_escape_stops_game(self):
        pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_ESCAPE))
        self.game.handle_events()
        self.assertFalse(self.game.running)

    def test_quit_event_stops_game(self):
        pygame.event.post(pygame.event.Event(pygame.QUIT))
        self.game.handle_events()
        self.assertFalse(self.game.running)

    def test_update_moves_ship(self):
        start = self.game.ship.y
        self.game.update(1 / 60, direction=-1)
        self.assertLess(self.game.ship.y, start)

    def test_draw_paints_ship(self):
        self.game.update(1 / 60, direction=1)
        self.game.draw()
        cx, cy = self.game.ship.center
        color = self.game.screen.get_at((int(cx), int(cy)))
        self.assertNotEqual(tuple(color)[:3], (8, 6, 24))

    def put_asteroid_on_ship(self):
        cx, cy = self.game.ship.center
        asteroid = Asteroid(cx, cy, "small", 100, rng=random.Random(0))
        self.game.asteroids.append(asteroid)
        return asteroid

    def test_asteroids_appear_over_time(self):
        self.game.update(self.game.config.spawn_interval / 1000, direction=0)
        self.assertEqual(len(self.game.asteroids), 1)

    def test_off_screen_asteroids_removed(self):
        self.game.asteroids.append(Asteroid(-100, 100, "small", 100))
        self.game.update(1 / 60, direction=0)
        self.assertEqual(self.game.asteroids, [])

    def test_collision_takes_life_and_removes_asteroid(self):
        asteroid = self.put_asteroid_on_ship()
        self.game.update(1 / 60, direction=0)
        self.assertEqual(self.game.lives, 1)
        self.assertNotIn(asteroid, self.game.asteroids)

    def test_no_second_hit_while_invulnerable(self):
        self.put_asteroid_on_ship()
        self.game.update(1 / 60, direction=0)
        self.put_asteroid_on_ship()
        self.game.update(1 / 60, direction=0)
        self.assertEqual(self.game.lives, 1)

    def test_last_life_ends_game(self):
        self.game.lives = 1
        self.put_asteroid_on_ship()
        self.game.update(1 / 60, direction=0)
        self.assertTrue(self.game.game_over)
        self.assertTrue(self.game.running)  # окно остаётся: экран Game Over

    def test_fire_creates_bullet(self):
        self.game.update(1 / 60, direction=0, fire=True)
        self.assertEqual(len(self.game.bullets), 1)

    def test_hit_gives_points_and_splits(self):
        cx, cy = self.game.ship.center
        target = Asteroid(cx + 200, cy, "large", 1, rng=random.Random(0))
        self.game.asteroids.append(target)
        for _ in range(30):
            self.game.update(1 / 60, direction=0, fire=True)
            if self.game.score:
                break
        self.assertEqual(self.game.score, 30)  # 20 очков * 1.5 (normal)
        self.assertEqual(self.game.destroyed, 1)
        self.assertEqual(sorted(a.size for a in self.game.asteroids)[:2], ["medium", "medium"])

    def test_pause_freezes_game(self):
        self.game.handle_key(pygame.K_p)
        self.assertTrue(self.game.paused)
        y = self.game.ship.y
        self.game.update(1.0, direction=1)
        self.assertEqual(self.game.ship.y, y)
        self.assertEqual(self.game.elapsed, 0)
        self.game.handle_key(pygame.K_p)
        self.assertFalse(self.game.paused)

    def test_restart_after_game_over(self):
        self.game.score, self.game.lives = 500, 0
        self.game.end_game()
        self.game.handle_key(pygame.K_r)
        self.assertFalse(self.game.game_over)
        self.assertEqual((self.game.score, self.game.lives, self.game.attempt), (0, 2, 2))

    def test_restart_only_after_game_over(self):
        self.game.score = 100
        self.game.handle_key(pygame.K_r)
        self.assertEqual(self.game.score, 100)

    def test_level_grows_with_time(self):
        self.game.update(31.0, direction=0)
        self.assertEqual(self.game.level, 2)
        self.assertEqual(self.game.spawner.level, 2)

    def test_draw_pause_and_game_over_screens(self):
        self.game.toggle_pause()
        self.game.draw()
        self.game.toggle_pause()
        self.game.end_game()
        self.game.draw()

    def test_game_over_saves_result_once(self):
        self.game.score, self.game.elapsed = 120, 15
        self.game.end_game()
        self.game.quit()
        records = load_results(self.results)
        self.assertEqual(len(records), 1)
        self.assertEqual(records[0]["player"], "Tester")
        self.assertEqual(records[0]["score"], 120)
        self.assertEqual(self.game.best, 120)

    def test_quit_mid_game_saves_result(self):
        self.game.elapsed = 5
        self.game.quit()
        self.assertEqual(len(load_results(self.results)), 1)

    def test_instant_quit_saves_nothing(self):
        self.game.quit()
        self.assertEqual(load_results(self.results), [])
        self.assertFalse(self.game.running)

    def test_each_attempt_saved(self):
        self.game.end_game()
        self.game.reset()
        self.game.end_game()
        self.assertEqual([r["attempt"] for r in load_results(self.results)], [1, 2])

    def test_life_bonus(self):
        self.game.powerups.append(PowerUp(*self.game.ship.center, LIFE))
        self.game.update(1 / 60, direction=0)
        self.assertEqual(self.game.lives, 3)
        self.assertEqual(self.game.bonuses, 1)

    def test_lives_capped(self):
        self.game.lives = MAX_LIVES
        self.game.collect(PowerUp(0, 0, LIFE))
        self.assertEqual(self.game.lives, MAX_LIVES)

    def test_shield_bonus_saves_life(self):
        self.game.powerups.append(PowerUp(*self.game.ship.center, SHIELD))
        self.game.update(1 / 60, direction=0)
        self.assertTrue(self.game.ship.has_shield)
        self.put_asteroid_on_ship()
        self.game.update(1 / 60, direction=0)
        self.assertEqual(self.game.lives, 2)
        self.game.draw()

    def test_bonuses_saved_in_result(self):
        self.game.collect(PowerUp(0, 0, SHIELD))
        self.game.end_game()
        self.assertEqual(load_results(self.results)[0]["bonuses_collected"], 1)


if __name__ == "__main__":
    unittest.main()
