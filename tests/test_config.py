import unittest

from game.config import DIFFICULTIES, GameConfig


class TestGameConfig(unittest.TestCase):
    def test_defaults(self):
        config = GameConfig()
        self.assertEqual(config.player, "Player")
        self.assertEqual(config.difficulty, "normal")
        self.assertEqual(config.lives, 3)

    def test_player_name_is_stripped(self):
        self.assertEqual(GameConfig(player="  Alex ").player, "Alex")

    def test_empty_player_raises(self):
        with self.assertRaises(ValueError):
            GameConfig(player="   ")

    def test_unknown_difficulty_raises(self):
        with self.assertRaises(ValueError):
            GameConfig(difficulty="insane")

    def test_speed_out_of_range_raises(self):
        with self.assertRaises(ValueError):
            GameConfig(speed=10)

    def test_lives_out_of_range_raises(self):
        with self.assertRaises(ValueError):
            GameConfig(lives=0)

    def test_speed_affects_spawn_and_asteroids(self):
        slow = GameConfig(difficulty="hard", speed=1.0)
        fast = GameConfig(difficulty="hard", speed=2.0)
        self.assertLess(fast.spawn_interval, slow.spawn_interval)
        self.assertAlmostEqual(fast.asteroid_speed, slow.asteroid_speed * 2)

    def test_harder_means_more_points(self):
        multipliers = [GameConfig(difficulty=d).score_multiplier
                       for d in ("easy", "normal", "hard")]
        self.assertEqual(multipliers, sorted(multipliers))
        self.assertEqual(len(DIFFICULTIES), 3)


if __name__ == "__main__":
    unittest.main()
