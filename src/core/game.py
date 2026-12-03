
import pygame

from src.core.states import MENU, PLAYING, PAUSED, GAME_OVER
from config import WIDTH, HEIGHT, FPS, WINDOW_TITLE
from src.ui.menu import Menu
from src.ui.dialogs import ExitGameDialog, ExitMatchDialog
from src.board.board import Board
from src.ui.renderer import Renderer
from src.logic.game_logic import GameLogic
from src.ui.game_hud import GameHUD




class Game:
    def __init__(self):
        pygame.init()

        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption(WINDOW_TITLE)

        self.clock = pygame.time.Clock()
        self.running = True
        self.state = MENU

        self.menu = Menu(self.screen)
        self.board = None
        self.match_config = None
        self.game_logic = None
        self.dialog = None
        self.dialog_action = None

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

                if self.menu.exit_requested:
                    self.running = False
                    return

            elif self.state == PLAYING:
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        self.open_exit_match_dialog()
                        continue

                if self.board is not None:
                    cell = self.board.handle_event(event)

                    if self.board.exit_requested:
                        self.board.exit_requested = False
                        self.open_exit_match_dialog()
                        continue
                    if cell is not None:
                        self.game_logic.notify_cell_clicked(*cell)

            elif self.state == PAUSED:
                pass

            elif self.state == GAME_OVER:
                pass

        # Kiểm tra xem người chơi đã nhấn PLAY chưa
        if self.state == MENU:
            config = self.menu.get_config()

            if config is not None:
                self.start_game(config)

    # ---------------- GAME CONTROL ----------------

    def start_game(self, config):
        self.match_config = config

        self.board = Board(config)
        self.game_logic = GameLogic(config)
        self.hud = GameHUD(config, self.board.board_left, HEIGHT)

        self.state = PLAYING

    def open_exit_match_dialog(self):
        if self.board is not None:
            self.board.dragging = False
        self.dialog = ExitMatchDialog(self.screen.get_size(), sound=self.menu.click_sound)
        self.dialog_action = "menu"

    def open_exit_game_dialog(self):
        if self.board is not None:
            self.board.dragging = False
        self.dialog = ExitGameDialog(self.screen.get_size(), sound=self.menu.click_sound)
        self.dialog_action = "quit"

    def back_to_menu(self):
        self.board = None
        self.match_config = None
        self.game_logic = None
        self.dialog = None
        self.dialog_action = None

        self.menu.reset()
        self.state = MENU

    # ---------------- UPDATE ----------------

    def update(self, dt):
        if self.state == MENU:
            self.menu.update(dt) if hasattr(self.menu, "update") else None

        elif self.state == PLAYING:
            if self.board is not None and self.dialog is None:
                self.board.update(dt)

    # ---------------- DRAW ----------------

    def draw(self):
        if self.state == MENU:
            self.menu.draw(self.screen)

        elif self.state == PLAYING:
            if self.board is not None:
                board_data = self.game_logic.board if self.game_logic is not None else None
                self.board.draw(self.screen, board_data)
            if self.hud is not None:
                self.hud.draw(self.screen)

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
