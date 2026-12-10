import random
import unittest

from game.asteroid import Asteroid
from game.bullet import Bullet
from game.mechanics import (
    bullet_hits_asteroid,
    circle_intersects_rect,
    circles_collide,
    find_collision,
    level_for_time,
    points_for,
    ship_hitbox,
    ship_hits_asteroid,
    ship_touches_powerup,
    spawn_factor,
    speed_factor,
)
from game.config import MAX_LEVEL
from game.powerup import PowerUp
from game.player import Ship


class TestCircleIntersectsRect(unittest.TestCase):
    RECT = (100, 100, 50, 30)

    def test_center_inside(self):
        self.assertTrue(circle_intersects_rect(120, 110, 5, self.RECT))

    def test_touching_side(self):
        self.assertTrue(circle_intersects_rect(95, 115, 6, self.RECT))

    def test_far_away(self):
        self.assertFalse(circle_intersects_rect(300, 300, 10, self.RECT))

    def test_near_corner_but_not_touching(self):
        # До угла (100, 100) расстояние ~14.1 > 10.
        self.assertFalse(circle_intersects_rect(90, 90, 10, self.RECT))


class TestShipCollisions(unittest.TestCase):
    def setUp(self):
        self.ship = Ship(x=60, y=250, bounds_height=540)

    def asteroid_at(self, x, y, size="small"):
        return Asteroid(x=x, y=y, size=size, speed=100, rng=random.Random(0))

    def test_hitbox_is_smaller_and_inside(self):
        x, y, w, h = self.ship.rect
        hx, hy, hw, hh = ship_hitbox(self.ship)
        self.assertLess(hw, w)
        self.assertTrue(x < hx and y < hy and hx + hw < x + w and hy + hh < y + h)

    def test_asteroid_on_ship_hits(self):
        cx, cy = self.ship.center
        self.assertTrue(ship_hits_asteroid(self.ship, self.asteroid_at(cx, cy)))

    def test_distant_asteroid_misses(self):
        self.assertFalse(ship_hits_asteroid(self.ship, self.asteroid_at(600, 100)))

    def test_find_collision(self):
        far = self.asteroid_at(800, 100)
        near = self.asteroid_at(*self.ship.center)
        self.assertIs(find_collision(self.ship, [far, near]), near)
        self.assertIsNone(find_collision(self.ship, [far]))

class TestBulletsAndPoints(unittest.TestCase):
    def test_circles_collide(self):
        self.assertTrue(circles_collide(0, 0, 5, 8, 0, 5))
        self.assertFalse(circles_collide(0, 0, 5, 11, 0, 5))

    def test_bullet_hits_asteroid(self):
        asteroid = Asteroid(300, 200, "medium", 100, rng=random.Random(0))
        self.assertTrue(bullet_hits_asteroid(Bullet(280, 200), asteroid))
        self.assertFalse(bullet_hits_asteroid(Bullet(200, 200), asteroid))

    def test_points(self):
        self.assertEqual(points_for("large", 1.0), 20)
        self.assertEqual(points_for("small", 1.5), 150)
        self.assertGreater(points_for("small", 1.0), points_for("large", 1.0))

class TestLevels(unittest.TestCase):
    def test_level_for_time(self):
        self.assertEqual(level_for_time(0), 1)
        self.assertEqual(level_for_time(29.9), 1)
        self.assertEqual(level_for_time(30), 2)
        self.assertEqual(level_for_time(10_000), MAX_LEVEL)

    def test_factors_grow(self):
        self.assertEqual(spawn_factor(1), 1)
        self.assertEqual(speed_factor(1), 1)
        self.assertGreater(spawn_factor(5), spawn_factor(2))
        self.assertGreater(speed_factor(5), speed_factor(2))

class TestPowerUpPickup(unittest.TestCase):
    def test_pickup(self):
        ship = Ship(x=60, y=250, bounds_height=540)
        self.assertTrue(ship_touches_powerup(ship, PowerUp(*ship.center, "life")))
        self.assertFalse(ship_touches_powerup(ship, PowerUp(500, 50, "life")))


if __name__ == "__main__":
    unittest.main()
