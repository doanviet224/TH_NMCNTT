
import pygame

from src.core.states import MENU, PLAYING, PAUSED, GAME_OVER
from config import WIDTH, HEIGHT, FPS, WINDOW_TITLE, BLUE
from src.ui.buttons import Button
from src.ui.menu import Menu
from src.ui.dialogs import ExitGameDialog, ExitMatchDialog
from src.board.board import Board
from src.ui.renderer import Renderer
from src.logic.game_logic import GameLogic
from src.ui.game_over import GameOverDialog

from src.data.save_manager import SaveManager
from src.data.settings_manager import SettingsManager
from src.data.history_manager import HistoryManager
from src.audio.sound_manager import SoundManager
from src.ui.game_hud import GameHUD
from src.ui.pause_menu import PauseMenu
from src.ai.ai_player import AIPlayer


class Game:
    def __init__(self):
        pygame.init()
        
        self.save_manager = SaveManager()
        self.settings_manager = SettingsManager()
        self.settings = self.settings_manager.load_settings()
        self.sound_manager = SoundManager(self.settings)
        self.sound_manager.start_bgm()
        self.history_manager = HistoryManager()

        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption(WINDOW_TITLE)

        self.clock = pygame.time.Clock()
        self.running = True
        self.state = MENU

        self.menu = Menu(
            self.screen,
            can_continue=self.save_manager.has_save(),
            sound_manager=self.sound_manager,
            settings=self.settings,
            on_settings_change=self.on_settings_change,
        )
        self.board = None
        self.match_config = None
        self.game_logic = None
        self.dialog = None
        self.dialog_action = None
        self.game_over_dialog = None
        self.show_game_over_dialog = False
        self.review_result_button = None
        self.pause_menu = None
        self.match_recorded = False
        self.session_scores = [[0, 0, 0], [0, 0, 0]]
        self.ai = None
        self.ai_timer = 0.0
        self.win_anim_active = False
        self.win_anim_timer = 0.0
        self.win_anim_step_duration = 0.16

        self.hud = None
    # ---------------- EVENTS ----------------

    def handle_events(self):
        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                if self.dialog is None:
                    self.open_exit_game_dialog()
                continue

            if self.dialog is not None:
                self.dialog.handle_event(event)
                if self.dialog.result is True:
                    action = self.dialog_action
                    self.dialog = None
                    self.dialog_action = None
                    
                    if self.state in (PLAYING, PAUSED):
                        if (self.game_logic is not None
                                and len(self.game_logic.board) > 0
                                and self.game_logic.get_win_status() == 0):
                            self.save_current_game()
                    if action == "quit":
                        self.running = False
                        return
                    if action == "menu":
                        self.back_to_menu() 
                        
                        break
                elif self.dialog.result is False:
                    self.dialog = None
                    self.dialog_action = None
                continue

            if self.state == MENU:
                self.menu.handle_event(event)
                if getattr(self.menu, "continue_requested", False):
                    data = self.save_manager.load_game()
                    if data is None:
                        self.menu.continue_requested = False
                    else:
                        self.continue_game(data)
                if self.menu.exit_requested:
                    self.menu.exit_requested = False
                    if self.dialog is None:
                        self.open_exit_game_dialog()
                        continue

            elif self.state == PLAYING:
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        self.open_exit_match_dialog()
                        continue
                    if event.key == pygame.K_p and not self.win_anim_active:
                        self.open_pause_menu()
                        continue

                if self.hud is not None and not self.win_anim_active:
                    action = self.hud.handle_event(event)
                    if action == "undo" and self.game_logic is not None:
                        self.game_logic.undo()
                        continue
                    if action == "redo" and self.game_logic is not None:
                        self.game_logic.redo()
                        continue

                if self.board is not None:
                    cell = self.board.handle_event(event)

                    if self.board.pause_requested:
                        self.board.pause_requested = False
                        if not self.win_anim_active:
                            self.open_pause_menu()
                        continue
                    if self.win_anim_active:
                        continue
                    if cell is not None:
                        if self.ai is not None and self.game_logic.get_turn_info()[0] == self.ai.ai_player:
                            continue
                        prev_count = len(self.game_logic.board)
                        self.game_logic.notify_cell_clicked(*cell)
                        if len(self.game_logic.board) > prev_count:
                            self.sound_manager.play("place")
                            self.ai_timer = 0.0
                        if self.game_logic.get_win_status() != 0:
                            self._handle_game_ended()
                            break

                    if self.hud is not None:
                        action = self.hud.handle_event(event)
                        if action == "undo" and self.game_logic is not None:
                            if self.game_logic.undo():
                                self.sound_manager.play("click")
                            continue
                        if action == "redo" and self.game_logic is not None:
                            if self.game_logic.redo():
                                self.sound_manager.play("click")
                            continue

            elif self.state == PAUSED:
                if self.pause_menu is not None:
                    self.pause_menu.handle_event(event)
                    if self.pause_menu.result == "resume":
                        self.close_pause_menu()
                    elif self.pause_menu.result == "menu":
                        self.pause_menu.result = None
                        if self.dialog is None:
                            self.open_exit_match_dialog()
                            continue
                    elif self.pause_menu.result == "exit":
                        self.pause_menu.result = None
                        if self.dialog is None:
                            self.open_exit_game_dialog()
                            continue

            elif self.state == GAME_OVER:
                if self.show_game_over_dialog and self.game_over_dialog is not None:
                    self.game_over_dialog.handle_event(event)
                    if self.game_over_dialog.result == "close":
                        self.game_over_dialog.result = None
                        self.show_game_over_dialog = False
                    elif self.game_over_dialog.result == "replay":
                        self.replay_game()
                        break
                    elif self.game_over_dialog.result == "menu":
                        self.back_to_menu()
                        break
                    elif self.game_over_dialog.result == "exit":
                        self.game_over_dialog.result = None
                        if self.dialog is None:
                            self.open_exit_game_dialog()
                            continue
                else:
                    if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                        self.open_exit_match_dialog()
                        continue
                    if self.review_result_button is not None and self.review_result_button.is_click(event):
                        if self.board is not None:
                            self.board.dragging = False
                        self.show_game_over_dialog = True
                        continue
                    if self.board is not None:
                        self.board.handle_event(event)
                        if self.board.pause_requested:
                            self.board.pause_requested = False

        # Kiểm tra xem người chơi đã nhấn PLAY chưa
        if self.state == MENU:
            config = self.menu.get_config()

            if config is not None:
                self.start_game(config)

    # ---------------- GAME CONTROL ----------------

    def start_game(self, config, reset_scores=True):
        config = dict(config)
        if "turn_time" not in config:
            config["turn_time"] = self.settings.get("turn_time", 30)
        if reset_scores:
            self.session_scores = [[0, 0, 0], [0, 0, 0]]
        self.match_config = config
        self.game_over_dialog = None
        self.show_game_over_dialog = False
        self.review_result_button = None
        self.pause_menu = None
        self.match_recorded = False

        self.board = Board(config)
        self._attach_board_sounds()
        self.game_logic = GameLogic(config)
        self.ai = (
            AIPlayer(ai_player=2, difficulty=config.get("difficulty", "hard"))
            if config.get("opponent") == "PVE"
            else None
        )
        self.ai_timer = 0.0
        self.win_anim_active = False
        self.win_anim_timer = 0.0
        self.hud = GameHUD(config, self.board.board_left, HEIGHT, scores=self.session_scores)

        self.state = PLAYING

    def continue_game(self, data):
        config = dict(data["config"])
        if "turn_time" not in config:
            config["turn_time"] = self.settings.get("turn_time", 30)
        saved_scores = data.get("session_scores")
        if isinstance(saved_scores, list) and len(saved_scores) == 2:
            self.session_scores = [list(saved_scores[0]), list(saved_scores[1])]
        else:
            self.session_scores = [[0, 0, 0], [0, 0, 0]]
        self.match_config = config
        self.game_over_dialog = None
        self.show_game_over_dialog = False
        self.review_result_button = None
        self.pause_menu = None
        self.match_recorded = False

        self.board = Board(config)
        self._attach_board_sounds()
        self.game_logic = GameLogic(config)
        
        self.game_logic.board = data["board"]
        self.game_logic.turn_count = data["turn_count"]
        self.ai = (
            AIPlayer(ai_player=2, difficulty=config.get("difficulty", "hard"))
            if config.get("opponent") == "PVE"
            else None
        )
        self.ai_timer = 0.0
        self.win_anim_active = False
        self.win_anim_timer = 0.0
        self.state = PLAYING
        self.hud = GameHUD(config, self.board.board_left, HEIGHT, scores=self.session_scores)
        self.menu.continue_requested = False

    def _attach_board_sounds(self):
        if self.board is None:
            return
        click_snd = self.sound_manager.get_sound("click")
        self.board.pause_button.sound = click_snd

    def _play_end_sound(self, win_status):
        if win_status == "draw":
            self.sound_manager.play("draw")
        elif self.match_config and self.match_config.get("opponent") == "PVE" and win_status == 2:
            self.sound_manager.play("lose")
        else:
            self.sound_manager.play("win")

    def on_settings_change(self, new_settings):
        self.settings = self.settings_manager.save_settings(new_settings)
        self.sound_manager.apply_settings(self.settings)

    def on_pause_audio_change(self, key, value):
        self.settings[key] = value
        self.settings = self.settings_manager.save_settings(self.settings)
        self.sound_manager.apply_settings(self.settings)
        self.menu.sync_audio_settings(self.settings)

    def open_pause_menu(self):
        if self.board is not None:
            self.board.dragging = False
        if self.game_logic is not None:
            self.game_logic.pause_timer()
        self.pause_menu = PauseMenu(
            self.screen.get_size(),
            sound_on=self.settings["sound_on"],
            music_on=self.settings["music_on"],
            sound=self.sound_manager.get_sound("click"),
            on_audio_change=self.on_pause_audio_change,
        )
        self.state = PAUSED

    def close_pause_menu(self):
        self.pause_menu = None
        if self.game_logic is not None:
            self.game_logic.resume_timer()
        self.state = PLAYING

    def open_exit_match_dialog(self):
        if self.board is not None:
            self.board.dragging = False
        self.dialog = ExitMatchDialog(self.screen.get_size(), sound=self.sound_manager.get_sound("click"))
        self.dialog_action = "menu"
        
    def open_exit_game_dialog(self):
        if self.board is not None:
            self.board.dragging = False
        self.dialog = ExitGameDialog(self.screen.get_size(), sound=self.sound_manager.get_sound("click"))
        self.dialog_action = "quit"

    def back_to_menu(self):
        self.board = None
        self.match_config = None
        self.game_logic = None
        self.dialog = None
        self.dialog_action = None
        self.game_over_dialog = None
        self.show_game_over_dialog = False
        self.review_result_button = None
        self.pause_menu = None
        self.match_recorded = False
        self.session_scores = [[0, 0, 0], [0, 0, 0]]
        self.ai = None
        self.ai_timer = 0.0
        self.win_anim_active = False
        self.win_anim_timer = 0.0

        self.menu.reset()
        self.menu.set_can_continue(self.save_manager.has_save())
        self.state = MENU
        
        self.hud = None

    # ---------------- UPDATE ----------------

    def update(self, dt):
        if self.state == MENU:
            self.menu.update(dt) if hasattr(self.menu, "update") else None

        elif self.state == GAME_OVER:
            if not self.show_game_over_dialog and self.board is not None and self.dialog is None:
                self.board.update(dt)

        elif self.state == PLAYING:
            if self.board is not None and self.dialog is None:
                self.board.update(dt)
            if self.win_anim_active and self.game_logic is not None:
                self.win_anim_timer += dt
                total_duration = (len(self.game_logic.winning_line) - 1) * self.win_anim_step_duration + 0.45
                if self.win_anim_timer >= total_duration:
                    self.win_anim_active = False
                    self.open_game_over_dialog()
                return
            if self.game_logic is not None:
                if self.game_logic.get_win_status() != 0:
                    self._handle_game_ended()
                elif (
                    self.dialog is None
                    and self.ai is not None
                    and self.game_logic.get_turn_info()[0] == self.ai.ai_player
                ):
                    self.ai_timer += dt
                    if self.ai_timer >= 0.3:
                        self.ai_timer = 0.0
                        move = self.ai.choose_move(
                            self.game_logic.board,
                            self.game_logic.size,
                            win_length=self.game_logic.win_length,
                            block_ends=self.game_logic.block_both_ends,
                            infinite=self.game_logic.infinite,
                        )
                        if move is not None:
                            prev_count = len(self.game_logic.board)
                            self.game_logic.notify_cell_clicked(*move)
                            if len(self.game_logic.board) > prev_count:
                                self.sound_manager.play("place")
                            if self.game_logic.get_win_status() != 0:
                                self._handle_game_ended()
    def save_current_game(self):
        if self.game_logic is None:
            print("chua co van dau")
            return
        current_turn = 2 if self.game_logic.turn_count % 2 == 1 else 1
        schema = {
            "config" : self.match_config,
            "board" : self.game_logic.board,
            "current_turn" : current_turn,
            "turn_count": len(self.game_logic.board),
            "session_scores": self.session_scores,
        }
        self.save_manager.save_game(schema)


    
    def _get_winner_name(self):
        if self.game_logic is None or self.match_config is None:
            return None
        win_status = self.game_logic.get_win_status()
        if win_status == 1:
            return self.match_config.get("name1", "Player 1")
        if win_status == 2:
            return self.match_config.get("name2", "Player 2")
        return None

    def _handle_game_ended(self):
        self.save_manager.delete_save()
        winning_line = self.game_logic.winning_line if self.game_logic is not None else []
        if winning_line:
            if self.board is not None:
                self.board.dragging = False
            self.win_anim_active = True
            self.win_anim_timer = 0.0
        else:
            self.open_game_over_dialog()

    def _get_highlighted_winning_cells(self):
        if self.game_logic is None or not self.game_logic.winning_line:
            return None
        if self.win_anim_active:
            count = min(
                len(self.game_logic.winning_line),
                int(self.win_anim_timer / self.win_anim_step_duration) + 1,
            )
            return self.game_logic.winning_line[:count]
        if self.state == GAME_OVER:
            return self.game_logic.winning_line
        return None

    def open_game_over_dialog(self):
        if self.board is not None:
            self.board.dragging = False
        win_status = self.game_logic.get_win_status() if self.game_logic is not None else 0
        if win_status != 0 and not self.match_recorded:
            self.match_recorded = True
            if win_status == "draw":
                self.session_scores[0][2] += 1
                self.session_scores[1][2] += 1
            elif win_status == 1:
                self.session_scores[0][0] += 1
                self.session_scores[1][1] += 1
            elif win_status == 2:
                self.session_scores[1][0] += 1
                self.session_scores[0][1] += 1
            if self.hud is not None:
                self.hud.set_scores(self.session_scores)
            self.history_manager.record_match(
                self.match_config,
                win_status,
                self.game_logic.turn_count,
            )
            self._play_end_sound(win_status)
        winner = self._get_winner_name()
        is_draw = self.game_logic is not None and self.game_logic.is_draw()
        moves = self.game_logic.turn_count if self.game_logic is not None else 0
        self.game_over_dialog = GameOverDialog(
            self.screen.get_size(),
            winner=winner,
            moves=moves,
            sound=self.sound_manager.get_sound("click"),
            is_draw=is_draw,
        )
        self.show_game_over_dialog = True
        btn_x = (
            self.board.board_left + self.board.board_px - 140
            if self.board is not None
            else self.screen.get_width() - 180
        )
        self.review_result_button = Button(
            "Result",
            140,
            44,
            (btn_x, 16),
            BLUE,
            font="TimesNewRoman",
            size_text=22,
            sound=self.sound_manager.get_sound("click"),
        )
        self.state = GAME_OVER

    def replay_game(self):
        if self.match_config is None:
            self.back_to_menu()
            return
        config = dict(self.match_config)
        self.game_over_dialog = None
        self.show_game_over_dialog = False
        self.review_result_button = None
        self.dialog = None
        self.dialog_action = None
        self.start_game(config, reset_scores=False)
    # ---------------- DRAW ----------------

    def draw(self):
        if self.state == MENU:
            self.menu.draw(self.screen)

        elif self.state in (PLAYING, PAUSED, GAME_OVER):
            if self.board is not None:
                board_data = self.game_logic.board if self.game_logic is not None else None
                winning_cells = self._get_highlighted_winning_cells()
                last_move = self.game_logic.get_last_move() if self.game_logic is not None else None
                self.board.draw(
                    self.screen,
                    board_data,
                    winning_cells=winning_cells,
                    last_move=last_move,
                )

            if self.hud is not None:
                turn_info = self.game_logic.get_turn_info() if self.game_logic is not None else None
                self.hud.draw(self.screen, turn_info)

            if self.state == PAUSED and self.pause_menu is not None:
                self.pause_menu.draw(self.screen)

            if self.state == GAME_OVER:
                if self.show_game_over_dialog and self.game_over_dialog is not None:
                    self.game_over_dialog.draw(self.screen)
                elif self.review_result_button is not None:
                    self.review_result_button.draw(self.screen)

        if self.dialog is not None:
            self.dialog.draw(self.screen)

        pygame.display.flip()

    # ---------------- MAIN LOOP ----------------

    def run(self):
        while self.running:
            dt = self.clock.tick(FPS) / 1000

            self.handle_events()
            self.update(dt)
            self.draw()

        pygame.quit()


if __name__ == "__main__":
    game = Game()
    game.run()
