import os
import sys
import unittest
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import pygame

from src.core.game import Game
from src.core.states import GAME_OVER, PLAYING
from src.logic.win_checker import get_winning_line
from src.ui.game_over import GameOverDialog


class TestGameOverCloseReview(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.init()

    @classmethod
    def tearDownClass(cls):
        pygame.quit()

    def test_close_button_and_escape_close_dialog(self):
        dialog = GameOverDialog((1000, 800), winner="Player 1", moves=9)
        center = dialog.close_btn.click_area.center
        dialog.handle_event(pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=center))
        dialog.handle_event(pygame.event.Event(pygame.MOUSEBUTTONUP, button=1, pos=center))
        self.assertEqual(dialog.result, "close")

        dialog2 = GameOverDialog((1000, 800), is_draw=True, moves=9)
        dialog2.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_ESCAPE))
        self.assertEqual(dialog2.result, "close")

    def test_game_review_mode_hides_and_reopens_dialog(self):
        game = Game()
        try:
            game.start_game({"name1": "A", "name2": "B", "size": 15, "win": 5, "infinite": False})
            game.game_logic.win_status = 1
            game.match_recorded = True  # avoid writing to saves/history.json in test
            game.open_game_over_dialog()

            self.assertEqual(game.state, GAME_OVER)
            self.assertTrue(game.show_game_over_dialog)
            self.assertIsNotNone(game.review_result_button)

            # Click X to close the game over dialog and review the board
            close_pos = game.game_over_dialog.close_btn.click_area.center
            pygame.event.post(pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=close_pos))
            pygame.event.post(pygame.event.Event(pygame.MOUSEBUTTONUP, button=1, pos=close_pos))
            game.handle_events()

            self.assertEqual(game.state, GAME_OVER)
            self.assertFalse(game.show_game_over_dialog)

            # Click Result button to reopen the game over dialog
            result_pos = game.review_result_button.click_area.center
            pygame.event.post(pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=result_pos))
            pygame.event.post(pygame.event.Event(pygame.MOUSEBUTTONUP, button=1, pos=result_pos))
            game.handle_events()

            self.assertEqual(game.state, GAME_OVER)
            self.assertTrue(game.show_game_over_dialog)
        finally:
            pygame.quit()
            pygame.init()

    def test_get_winning_line_returns_ordered_cells(self):
        board = {(7, c): 1 for c in range(3, 8)}
        line = get_winning_line(board, 7, 5, 1, win_length=5, size=15)
        self.assertEqual(line, [(7, 3), (7, 4), (7, 5), (7, 6), (7, 7)])

    def test_sequential_win_highlight_before_game_over_dialog(self):
        game = Game()
        try:
            game.start_game({"name1": "A", "name2": "B", "size": 15, "win": 5, "infinite": False})
            game.match_recorded = True  # avoid writing to saves/history.json in test

            # Set up 4 in a row for player 1 and 4 for player 2, then make winning move at (7, 4)
            for c in range(4):
                game.game_logic.board[(7, c)] = 1
                game.game_logic.board[(8, c)] = 2
            game.game_logic.turn_count = 8
            game.game_logic.notify_cell_clicked(7, 4)

            self.assertEqual(game.game_logic.get_win_status(), 1)
            self.assertEqual(game.game_logic.winning_line, [(7, 0), (7, 1), (7, 2), (7, 3), (7, 4)])

            game._handle_game_ended()
            self.assertTrue(game.win_anim_active)
            self.assertEqual(game.state, PLAYING)
            self.assertEqual(len(game._get_highlighted_winning_cells()), 1)

            # Advance step by step
            step = game.win_anim_step_duration
            game.update(step)
            self.assertEqual(len(game._get_highlighted_winning_cells()), 2)
            game.update(step)
            self.assertEqual(len(game._get_highlighted_winning_cells()), 3)
            game.update(step)
            self.assertEqual(len(game._get_highlighted_winning_cells()), 4)
            game.update(step)
            self.assertEqual(len(game._get_highlighted_winning_cells()), 5)
            self.assertEqual(game.state, PLAYING)

            # Finish final pause -> opens GameOverDialog and keeps 5 cells highlighted
            game.update(0.5)
            self.assertFalse(game.win_anim_active)
            self.assertEqual(game.state, GAME_OVER)
            self.assertTrue(game.show_game_over_dialog)
            self.assertEqual(len(game._get_highlighted_winning_cells()), 5)
        finally:
            pygame.quit()
            pygame.init()


if __name__ == "__main__":
    unittest.main()
