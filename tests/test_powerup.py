import random
import unittest

from game.config import POWERUP_INTERVAL, SCREEN_WIDTH
from game.powerup import LIFE, SHIELD, PowerUp, PowerUpSpawner


class TestPowerUp(unittest.TestCase):
    def test_bad_kind_raises(self):
        with self.assertRaises(ValueError):
            PowerUp(100, 100, "laser")

    def test_flies_left_and_leaves_screen(self):
        powerup = PowerUp(50, 100, SHIELD, speed=100)
        powerup.update(0.5)
        self.assertAlmostEqual(powerup.x, 0)
        self.assertFalse(powerup.is_off_screen)
        powerup.update(1.0)
        self.assertTrue(powerup.is_off_screen)


class TestPowerUpSpawner(unittest.TestCase):
    def test_spawns_by_interval(self):
        spawner = PowerUpSpawner(random.Random(1))
        self.assertEqual(spawner.update(POWERUP_INTERVAL - 1), [])
        spawned = spawner.update(1)
        self.assertEqual(len(spawned), 1)
        self.assertGreater(spawned[0].x, SCREEN_WIDTH)

    def test_both_kinds_appear(self):
        spawner = PowerUpSpawner(random.Random(3))
        kinds = {spawner.make_powerup().kind for _ in range(100)}
        self.assertEqual(kinds, {SHIELD, LIFE})


if __name__ == "__main__":
    unittest.main()
