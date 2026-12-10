import random
import unittest

from game.config import SCREEN_HEIGHT, SCREEN_WIDTH, STAR_LAYERS
from game.starfield import Starfield


class TestStarfield(unittest.TestCase):
    def setUp(self):
        self.field = Starfield(random.Random(1))

    def test_star_count(self):
        self.assertEqual(len(self.field.stars), sum(layer["count"] for layer in STAR_LAYERS))

    def test_stars_stay_on_screen(self):
        for _ in range(600):
            self.field.update(1 / 60)
        for star in self.field.stars:
            self.assertTrue(0 <= star.x <= SCREEN_WIDTH)
            self.assertTrue(0 <= star.y <= SCREEN_HEIGHT)

    def test_near_stars_are_faster(self):
        small = [s.speed for s in self.field.stars if s.size == 1]
        big = [s.speed for s in self.field.stars if s.size == 3]
        self.assertLess(max(small), min(big))

    def test_star_wraps_to_right(self):
        star = self.field.stars[0]
        star.x = 0.5
        self.field.update(1.0)
        self.assertGreater(star.x, SCREEN_WIDTH / 2)


if __name__ == "__main__":
    unittest.main()
