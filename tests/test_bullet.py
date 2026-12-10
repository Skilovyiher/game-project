import unittest

from game.bullet import Bullet
from game.config import BULLET_SPEED, SCREEN_WIDTH


class TestBullet(unittest.TestCase):
    def test_flies_right(self):
        bullet = Bullet(100, 200)
        bullet.update(0.5)
        self.assertAlmostEqual(bullet.x, 100 + BULLET_SPEED * 0.5)
        self.assertEqual(bullet.y, 200)

    def test_off_screen(self):
        bullet = Bullet(SCREEN_WIDTH - 10, 100)
        self.assertFalse(bullet.is_off_screen)
        bullet.update(1.0)
        self.assertTrue(bullet.is_off_screen)


if __name__ == "__main__":
    unittest.main()
