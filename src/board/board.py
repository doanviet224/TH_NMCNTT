import os
import sys
import pygame

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))

from config import WIDTH, HEIGHT, FPS
from src.board.input_handler import InputHandler
from src.ui.renderer import Renderer
from src.ui.buttons import Button
from src.ui.theme import (
    BG_MID,
    BOARD_WELL,
    CELL_LINE,
    GOLD,
    GRAY,
    ORANGE,
    TEXT_WHITE,
    X_COLOR,
)


class Board:
    WIDTH = WIDTH
    HEIGHT = HEIGHT
    FPS = FPS

    BG_COLOR = BG_MID
    BOARD_COLOR = BOARD_WELL
    LINE_COLOR = CELL_LINE
    TEXT_COLOR = TEXT_WHITE
    RED_COLOR = X_COLOR
    GOLD_COLOR = GOLD

    BORDER_PX = 14
    BOARD_MAX_PX = 610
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

        self.board_left = self.WIDTH - self.board_px - 38
        self.board_top = 12 + (self.HEIGHT - self.board_px) // 2

        self.real_left = self.board_left - self.start_col * self.cell_size
        self.real_top = self.board_top - self.start_row * self.cell_size

        self.dragging = False

        self.input_handler = InputHandler(self)
        self.renderer = Renderer(self)

        # Center top action buttons cleanly over the left HUD column
        hud_cx = max(140, (self.board_left - 12) // 2)
        btn_w, btn_h, gap = 120, 44, 14
        left_x = max(16, hud_cx - btn_w - gap // 2)
        right_x = left_x + btn_w + gap

        self.exit_requested = False
        self.exit_button = Button("< BACK", btn_w, btn_h, (left_x, 22), GRAY, size_text=22)
        self.pause_requested = False
        self.pause_button = Button("PAUSE", btn_w, btn_h, (right_x, 22), ORANGE, size_text=22)

    def pos_to_cell(self, pos):
        mx, my = pos

        if (self.board_left <= mx < self.board_left + self.board_px
                and self.board_top <= my < self.board_top + self.board_px):

            col = (mx - self.real_left) // self.cell_size
            row = (my - self.real_top) // self.cell_size

            return row, col

        return None

    def cell_to_rect(self, row, col):
        top_left = (self.real_left + col * self.cell_size, self.real_top + row * self.cell_size)
        bottom_right = (top_left[0] + self.cell_size, top_left[1] + self.cell_size)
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

    def draw(self, screen, board_data=None, current_player=1, win_cells=None):
        self.renderer.draw(screen, board_data, current_player=current_player, win_cells=win_cells)

    def run_frame(self, screen, events, dt, board_data=None):
        for event in events:
            self.handle_event(event)

        self.update(dt)
        self.draw(screen, board_data)
