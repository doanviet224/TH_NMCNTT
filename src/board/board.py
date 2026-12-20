
import os
import sys
import pygame

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))

from config import WIDTH, HEIGHT, FPS
from src.board.input_handler import InputHandler
from src.ui.renderer import Renderer
from src.ui.buttons import Button


class Board:
    WIDTH = WIDTH
    HEIGHT = HEIGHT
    FPS = FPS

    BG_COLOR = (62, 78, 150)
    BOARD_COLOR = (30, 32, 80)
    LINE_COLOR = (70, 76, 140)
    TEXT_COLOR = (230, 232, 255)
    RED_COLOR = (255, 80, 80)
    GOLD_COLOR = (230, 180, 40)

    BORDER_PX = 10
    BOARD_MAX_PX = 600
    CAM_SPEED = 400

    def __init__(self, config):
        self.config = config
        self.infinite = config.get("infinite", False)
        self.size = config.get("size", 15)

        if self.infinite:
            self.real_cells = 100
            self.view_cells = 10.5
            self.start_row, self.start_col = 40, 40
        else:
            self.real_cells = self.size
            self.view_cells = self.size
            self.start_row, self.start_col = 0, 0

        self.cell_size = int(self.BOARD_MAX_PX // self.view_cells)
        self.board_px = int(self.cell_size * self.view_cells)

        self.board_left = self.WIDTH - self.board_px - 40
        self.board_top = 20+(self.HEIGHT - self.board_px) // 2

        self.real_left = self.board_left - self.start_col * self.cell_size
        self.real_top = self.board_top - self.start_row * self.cell_size

        self.dragging = False

        self.input_handler = InputHandler(self)
        self.renderer = Renderer(self)

        self.exit_requested = False
        self.exit_button = Button("< BACK", 110, 44, (16, 16), (96, 108, 200), size_text=24)
        self.pause_requested = False
        self.pause_button = Button("PAUSE", 110, 44, (140, 16), (255, 150, 46), size_text=24)

    def pos_to_cell(self, pos):
        mx, my = pos

        if (self.board_left <= mx < self.board_left + self.board_px
                and self.board_top <= my < self.board_top + self.board_px):

            col = (mx - self.real_left) // self.cell_size
            row = (my - self.real_top) // self.cell_size

            return row, col

        return None

    def cell_to_rect(self, row, col):
        top_left     = (self.real_left + col * self.cell_size, self.real_top + row * self.cell_size)
        bottom_right = (top_left[0] + self.cell_size,          top_left[1] + self.cell_size)
        return top_left, bottom_right

    def cell_to_center(self, row, col):
        top_left, bottom_right = self.cell_to_rect(row, col)
        cx = (top_left[0] + bottom_right[0]) // 2
        cy = (top_left[1] + bottom_right[1]) // 2
        return cx, cy

    def handle_event(self, event):
        return self.input_handler.handle_event(event)

    def update(self, dt):
        self.input_handler.update(dt)

    def draw(self, screen, board_data=None, winning_cells=None):
        self.renderer.draw(screen, board_data, winning_cells=winning_cells)

    def run_frame(self, screen, events, dt, board_data=None):
        for event in events:
            self.handle_event(event)

        self.update(dt)
        self.draw(screen, board_data)


def test_board():
    from config import BOARD_SIZE, DEFAULT_WIN
    from src.logic.game_logic import GameLogic
    from src.ui.game_hud import GameHUD

    pygame.init()

    screen = pygame.display.set_mode((Board.WIDTH, Board.HEIGHT))
    pygame.display.set_caption("Caro - Test Board")

    config = {
        "name1": "abcde",
        "name2": "qwerty",
        "infinite": True,
        "size": BOARD_SIZE,
        "win": DEFAULT_WIN,
        "block_ends": False,
    }

    clock = pygame.time.Clock()
    board = Board(config)
    game_logic = GameLogic(config)
    hud = GameHUD(
        config=config,
        board_left=board.board_left,
        screen_height=Board.HEIGHT
    )

    running = True

    while running:
        dt = clock.tick(Board.FPS) / 1000
        events = pygame.event.get()

        for event in events:
            if event.type == pygame.QUIT:
                running = False

            action = hud.handle_event(event)
            if action == "undo":
                game_logic.undo()
                continue
            if action == "redo":
                game_logic.redo()
                continue

            cell = board.handle_event(event)
            if cell is not None:
                game_logic.notify_cell_clicked(*cell)

        board.update(dt)
        board.draw(screen, game_logic.board)
        hud.draw(screen, game_logic.get_turn_info())
        if board.exit_requested:
            running = False

        pygame.display.flip()

    pygame.quit()


if __name__ == "__main__":
    test_board()
