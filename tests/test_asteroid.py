import math
import random
import unittest

from game.asteroid import Asteroid, AsteroidSpawner
from game.config import ASTEROID_SIZES, SCREEN_HEIGHT, SCREEN_WIDTH, GameConfig

FRAME = 1 / 60


class TestAsteroid(unittest.TestCase):
    def make(self, **kwargs):
        params = dict(x=500, y=270, size="medium", speed=240, rng=random.Random(1))
        params.update(kwargs)
        return Asteroid(**params)

    def test_radius_depends_on_size(self):
        for size, info in ASTEROID_SIZES.items():
            self.assertEqual(self.make(size=size).radius, info["radius"])

    def test_bad_size_or_speed_raises(self):
        with self.assertRaises(ValueError):
            self.make(size="huge")
        with self.assertRaises(ValueError):
            self.make(speed=0)

    def test_flies_left(self):
        asteroid = self.make()
        asteroid.update(1.0)
        self.assertAlmostEqual(asteroid.x, 500 - 240)

    def test_drift_moves_vertically(self):
        asteroid = self.make(drift=30)
        asteroid.update(1.0)
        self.assertAlmostEqual(asteroid.y, 300)

    def test_bounces_from_top(self):
        asteroid = self.make(y=30, drift=-40)
        for _ in range(30):
            asteroid.update(FRAME)
        self.assertGreater(asteroid.drift, 0)

    def test_off_screen_only_when_fully_left(self):
        asteroid = self.make(x=10)
        self.assertFalse(asteroid.is_off_screen)
        asteroid.x = -asteroid.radius - 1
        self.assertTrue(asteroid.is_off_screen)

    def test_points_lie_within_radius(self):
        asteroid = self.make()
        points = asteroid.points()
        self.assertEqual(len(points), 10)
        for px, py in points:
            self.assertLessEqual(math.hypot(px - 500, py - 270), asteroid.radius + 1e-9)


class TestAsteroidSpawner(unittest.TestCase):
    def setUp(self):
        self.config = GameConfig(difficulty="normal")
        self.spawner = AsteroidSpawner(self.config, random.Random(42))

    def test_nothing_before_interval(self):
        self.assertEqual(self.spawner.update(0.5), [])

    def test_one_asteroid_after_interval(self):
        self.assertEqual(len(self.spawner.update(self.config.spawn_interval / 1000)), 1)

    def test_long_frame_spawns_several(self):
        self.assertEqual(len(self.spawner.update(3 * self.config.spawn_interval / 1000)), 3)

    def test_spawned_asteroid_starts_off_screen_right(self):
        for _ in range(50):
            asteroid = self.spawner.make_asteroid()
            self.assertGreaterEqual(asteroid.x - asteroid.radius, SCREEN_WIDTH)
            self.assertTrue(asteroid.radius <= asteroid.y <= SCREEN_HEIGHT - asteroid.radius)

    def test_hard_is_faster_than_easy(self):
        def average_speed(difficulty):
            spawner = AsteroidSpawner(GameConfig(difficulty=difficulty), random.Random(7))
            return sum(spawner.make_asteroid().speed for _ in range(200)) / 200
        self.assertGreater(average_speed("hard"), average_speed("easy"))

    def test_same_seed_same_asteroids(self):
        a = AsteroidSpawner(self.config, random.Random(5)).make_asteroid()
        b = AsteroidSpawner(self.config, random.Random(5)).make_asteroid()
        self.assertEqual((a.size, a.y, a.speed), (b.size, b.y, b.speed))

class TestSplit(unittest.TestCase):
    def test_large_splits_into_two_medium(self):
        asteroid = Asteroid(500, 270, "large", 200, rng=random.Random(2))
        pieces = asteroid.split(random.Random(2))
        self.assertEqual([p.size for p in pieces], ["medium", "medium"])

    def test_pieces_fly_apart_and_faster(self):
        asteroid = Asteroid(500, 270, "medium", 200, rng=random.Random(2))
        top, bottom = asteroid.split(random.Random(2))
        self.assertLess(top.drift, 0)
        self.assertGreater(bottom.drift, 0)
        self.assertGreater(top.speed, asteroid.speed)

    def test_small_does_not_split(self):
        self.assertEqual(Asteroid(500, 270, "small", 200).split(), [])

class TestSpawnerLevels(unittest.TestCase):
    def test_higher_level_spawns_more_often(self):
        spawner = AsteroidSpawner(GameConfig(), random.Random(1))
        base = spawner.interval_ms
        spawner.level = 5
        self.assertLess(spawner.interval_ms, base)


if __name__ == "__main__":
    unittest.main()
