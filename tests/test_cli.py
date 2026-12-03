import contextlib
import io
import unittest

from game.cli import parse_args


class TestParseArgs(unittest.TestCase):
    def test_no_args_gives_defaults(self):
        config = parse_args([])
        self.assertEqual(config.player, "Player")
        self.assertEqual(config.difficulty, "normal")
        self.assertEqual(config.speed, 1.0)

    def test_example_from_task(self):
        config = parse_args(["--player", "Alex", "--difficulty", "hard"])
        self.assertEqual(config.player, "Alex")
        self.assertEqual(config.difficulty, "hard")

    def test_short_options(self):
        config = parse_args(["-p", "Max", "-d", "easy", "-s", "1.5", "-l", "5"])
        self.assertEqual((config.player, config.difficulty, config.speed, config.lives),
                         ("Max", "easy", 1.5, 5))

    def assert_rejected(self, argv):
        with contextlib.redirect_stderr(io.StringIO()):
            with self.assertRaises(SystemExit):
                parse_args(argv)

    def test_bad_difficulty_rejected(self):
        self.assert_rejected(["--difficulty", "insane"])

    def test_bad_speed_rejected(self):
        self.assert_rejected(["--speed", "fast"])
        self.assert_rejected(["--speed", "5"])

    def test_bad_lives_rejected(self):
        self.assert_rejected(["--lives", "0"])
        self.assert_rejected(["--lives", "2.5"])

    def test_empty_player_rejected(self):
        self.assert_rejected(["--player", "  "])


if __name__ == "__main__":
    unittest.main()
