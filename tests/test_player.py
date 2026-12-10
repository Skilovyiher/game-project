import unittest

from game.config import SHIP_MAX_SPEED
from game.player import Ship, direction_from_keys

FRAME = 1 / 60


class TestDirectionFromKeys(unittest.TestCase):
    def test_directions(self):
        self.assertEqual(direction_from_keys(False, False), 0)
        self.assertEqual(direction_from_keys(True, False), -1)
        self.assertEqual(direction_from_keys(False, True), 1)
        self.assertEqual(direction_from_keys(True, True), 0)


class TestShip(unittest.TestCase):
    def setUp(self):
        self.ship = Ship(x=60, bounds_height=540)

    def test_starts_centered_and_still(self):
        self.assertAlmostEqual(self.ship.center[1], 270)
        self.assertFalse(self.ship.is_moving)

    def test_moves_up_and_down(self):
        start = self.ship.y
        self.ship.update(-1, FRAME)
        self.assertLess(self.ship.y, start)
        ship = Ship(bounds_height=540)
        ship.update(1, FRAME)
        self.assertGreater(ship.y, start)

    def test_x_does_not_change(self):
        for _ in range(30):
            self.ship.update(1, FRAME)
        self.assertEqual(self.ship.x, 60)

    def test_speed_is_limited(self):
        for _ in range(120):
            self.ship.update(1, FRAME)
            self.assertLessEqual(abs(self.ship.velocity), SHIP_MAX_SPEED)

    def test_brakes_without_input(self):
        for _ in range(10):
            self.ship.update(1, FRAME)
        self.assertTrue(self.ship.is_moving)
        for _ in range(60):
            self.ship.update(0, FRAME)
        self.assertFalse(self.ship.is_moving)

    def test_cannot_leave_top(self):
        for _ in range(300):
            self.ship.update(-1, FRAME)
        self.assertEqual(self.ship.y, 0)
        self.assertEqual(self.ship.velocity, 0)

    def test_cannot_leave_bottom(self):
        for _ in range(300):
            self.ship.update(1, FRAME)
        self.assertEqual(self.ship.y, 540 - self.ship.height)

    def test_points_inside_rect_and_nose_right(self):
        x, y, w, h = self.ship.rect
        points = self.ship.points()
        for px, py in points:
            self.assertTrue(x <= px <= x + w and y <= py <= y + h)
        self.assertEqual(max(points)[0], x + w)

    def test_take_hit_gives_invulnerability(self):
        self.assertTrue(self.ship.take_hit())
        self.assertTrue(self.ship.is_invulnerable)
        self.assertFalse(self.ship.take_hit())

    def test_invulnerability_wears_off(self):
        self.ship.take_hit()
        for _ in range(120):
            self.ship.update(0, FRAME)
        self.assertFalse(self.ship.is_invulnerable)
        self.assertTrue(self.ship.take_hit())

    def test_shoot_from_nose(self):
        bullet = self.ship.shoot()
        self.assertIsNotNone(bullet)
        self.assertEqual(bullet.x, self.ship.x + self.ship.width)
        self.assertAlmostEqual(bullet.y, self.ship.center[1])

    def test_shoot_has_cooldown(self):
        self.assertIsNotNone(self.ship.shoot())
        self.assertIsNone(self.ship.shoot())
        for _ in range(30):
            self.ship.update(0, FRAME)
        self.assertIsNotNone(self.ship.shoot())

    def test_shield_absorbs_hit(self):
        self.ship.activate_shield()
        self.assertFalse(self.ship.take_hit())
        self.assertFalse(self.ship.has_shield)

    def test_shield_expires(self):
        self.ship.activate_shield(1.0)
        for _ in range(61):
            self.ship.update(0, FRAME)
        self.assertFalse(self.ship.has_shield)


if __name__ == "__main__":
    unittest.main()
