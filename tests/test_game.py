import os
import unittest

# Окно не открывается: pygame рисует в память.
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

try:
    import pygame
except ImportError:  # pragma: no cover
    pygame = None

from game.config import GameConfig


@unittest.skipIf(pygame is None, "pygame не установлен")
class TestGame(unittest.TestCase):
    def setUp(self):
        from game.game import Game
        self.game = Game(GameConfig(player="Tester"))

    def tearDown(self):
        pygame.quit()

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


if __name__ == "__main__":
    unittest.main()
