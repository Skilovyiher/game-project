import sys
import types
import unittest
from unittest import mock

import main


class TestMain(unittest.TestCase):
    def test_main_creates_and_runs_game(self):
        fake_module = types.ModuleType("game.game")
        fake_module.Game = mock.MagicMock()
        with mock.patch.dict(sys.modules, {"game.game": fake_module}):
            config = main.main(["--player", "Alex", "--difficulty", "hard"])
        fake_module.Game.assert_called_once_with(config)
        fake_module.Game.return_value.run.assert_called_once()
        self.assertEqual((config.player, config.difficulty), ("Alex", "hard"))


if __name__ == "__main__":
    unittest.main()
