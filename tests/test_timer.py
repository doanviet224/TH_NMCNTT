import os
import sys
import tempfile
import unittest
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import pygame

from src.data.settings_manager import SettingsManager, VALID_TURN_TIMES as TIMER_OPTIONS
from src.logic.game_logic import GameLogic
from src.ui.game_hud import GameHUD
from src.ui.menu import Menu


class TestTimerSetting(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.init()

    @classmethod
    def tearDownClass(cls):
        pygame.quit()

    def test_settings_manager_supports_all_five_timer_modes(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            path = Path(tmpdir) / "settings.json"
            manager = SettingsManager(path=path)

            defaults = manager.load_settings()
            self.assertEqual(defaults["turn_time"], 30)

            for mode in TIMER_OPTIONS:
                saved = manager.save_settings({"turn_time": mode})
                self.assertEqual(saved["turn_time"], mode)
                loaded = manager.load_settings()
                self.assertEqual(loaded["turn_time"], mode)

            # Missing turn_time falls back to 30, not None
            path.write_text('{"sound_on": false}', encoding="utf-8")
            self.assertEqual(manager.load_settings()["turn_time"], 30)

            # Invalid turn_time falls back to 30
            saved_invalid = manager.save_settings({"turn_time": 45})
            self.assertEqual(saved_invalid["turn_time"], 30)
            saved_bool = manager.save_settings({"turn_time": True})
            self.assertEqual(saved_bool["turn_time"], 30)

    def test_menu_settings_page_selects_and_applies_timer_modes(self):
        screen = pygame.Surface((1000, 800))
        recorded = []
        menu = Menu(
            screen,
            settings={"turn_time": 30},
            on_settings_change=lambda s: recorded.append(dict(s)),
        )
        menu.go("settings")

        self.assertEqual(len(menu.timer_btns), 2)
        prev_btn, next_btn = menu.timer_btns

        def click(btn):
            pos = btn.top_rect.center
            menu.handle_event(pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=pos))
            menu.handle_event(pygame.event.Event(pygame.MOUSEBUTTONUP, button=1, pos=pos))

        # Step forward with right arrow (>): 30 -> 60 -> 90 -> 120 -> None -> 30
        for expected in (60, 90, 120, None, 30):
            click(next_btn)
            self.assertEqual(menu.turn_time, expected)
            self.assertEqual(recorded[-1]["turn_time"], expected)

        # Step backward with left arrow (<): 30 -> None -> 120 -> 90 -> 60 -> 30
        for expected in (None, 120, 90, 60, 30):
            click(prev_btn)
            self.assertEqual(menu.turn_time, expected)
            self.assertEqual(recorded[-1]["turn_time"], expected)

        # Verify label fits between arrows and draw settings page without errors
        for text in ("30s", "60s", "90s", "120s", "None"):
            w = menu._font(28).size(text)[0]
            self.assertLess(w, next_btn.top_rect.left - prev_btn.top_rect.right)
        menu.draw(screen)

        # Config produced for match includes selected turn_time
        click(prev_btn)  # -> None
        menu.finish("classic", 15, 5)
        self.assertIsNone(menu.get_config()["turn_time"])

    def test_game_logic_and_hud_handle_timed_and_none_modes(self):
        screen = pygame.Surface((1000, 800))

        # Timed mode
        logic_timed = GameLogic({"size": 15, "win": 5, "turn_time": 90})
        player, left = logic_timed.get_turn_info()
        self.assertEqual(player, 1)
        self.assertIsNotNone(left)
        self.assertGreater(left, 0)
        self.assertEqual(logic_timed.get_win_status(), 0)

        hud_timed = GameHUD({"name1": "A", "name2": "B", "turn_time": 90}, 360, 800)
        hud_timed.draw(screen, (player, left))

        # None mode (unlimited turn time)
        logic_none = GameLogic({"size": 15, "win": 5, "turn_time": None})
        logic_none.turn_start_time -= 99999  # simulate lots of elapsed time
        player, left = logic_none.get_turn_info()
        self.assertEqual(player, 1)
        self.assertIsNone(left)
        self.assertEqual(logic_none.get_win_status(), 0)

        hud_none = GameHUD({"name1": "A", "name2": "B", "turn_time": None}, 360, 800)
        hud_none.draw(screen, (player, left))


if __name__ == "__main__":
    unittest.main()
