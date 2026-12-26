import time

from src.logic.win_checker import get_winning_line
from src.logic.draw_checker import DrawChecker


class GameLogic:
    def __init__(self, config):
        self.config = config
        self.infinite = config.get("infinite", False)
        self.size = 100 if self.infinite else config.get("size", 15)
        self.win_length = config.get("win", 5)
        self.block_both_ends = config.get("block_ends", False)
        self.board = {}
        self.redo_stack = []
        self.turn_count = 0
        first = config.get("first", "black")
        self.first_player = 2 if first in ("white", 2, "p2", "O") else 1
        self.win_status = 0
        self.winning_line = []
        self.turn_time = config.get("turn_time", 30.0)
        self.turn_start_time = time.monotonic()
        self._paused_at = None
        self.draw_checker = DrawChecker(self.size, infinite=self.infinite)

    def pause_timer(self):
        if self._paused_at is None:
            self._paused_at = time.monotonic()

    def resume_timer(self):
        if self._paused_at is not None:
            self.turn_start_time += time.monotonic() - self._paused_at
            self._paused_at = None

    def _current_player(self):
        if self.turn_count % 2 == 0:
            return self.first_player
        return 2 if self.first_player == 1 else 1

    def get_turn_info(self):
        current_player = self._current_player()
        if self.turn_time is None:
            return current_player, None
        if self.win_status != 0:
            return current_player, 0.0
        now = self._paused_at if self._paused_at is not None else time.monotonic()
        elapsed = now - self.turn_start_time
        time_left = max(0.0, self.turn_time - elapsed)
        return current_player, time_left

    def get_win_status(self):
        if self.win_status == 0 and self.turn_time is not None:
            current_player, time_left = self.get_turn_info()
            if time_left is not None and time_left <= 0:
                self.win_status = 2 if current_player == 1 else 1
        return self.win_status

    def notify_cell_clicked(self, row, col):
        print(f"Pressed cell: ({row}, {col})")

        # --DEMO--- will be removeo
        # if (row, col) not in self.board:
        #     self.turn_count += 1
        #     player = 1 if self.turn_count % 2 == 1 else 2
        #     self.board[(row, col)] = player
        # ---------------------------------------------------------

        if self.get_win_status() != 0:
            return

        if not (0 <= row < self.size and 0 <= col < self.size) or (row, col) in self.board:
            return

        player = self._current_player()
        self.turn_count += 1
        # player = 1 if self.turn_count % 2 == 1 else 2
        self.board[(row, col)] = player
        self.redo_stack.clear()
        self.turn_start_time = time.monotonic()

        self._check_game_end(row, col, player)

    def _check_game_end(self, row, col, player):
        winning_line = get_winning_line(
            self.board,
            row,
            col,
            player,
            block_both_ends=self.block_both_ends,
            win_length=self.win_length,
            size=self.size
        )
        if winning_line:
            self.winning_line = winning_line
            self.win_status = player
            return

        if self.draw_checker.is_draw(self.board):
            self.win_status = "draw"
    
    def is_draw(self):
        return self.win_status == "draw"

    def get_last_move(self):
        if not self.board:
            return None
        return next(reversed(self.board))

    def sync_end_state(self):
        """Re-evaluate winning state when continuing from save"""
        if self.win_status != 0:
            return self.win_status

        for (row, col), player in self.board.items():
            if player != 0:
                winning_line = get_winning_line(
                    self.board,
                    row,
                    col,
                    player,
                    block_both_ends=self.block_both_ends,
                    win_length=self.win_length,
                    size=self.size,
                )
                if winning_line:
                    self.winning_line = winning_line
                    self.win_status = player
                    return self.win_status

        if self.draw_checker.is_draw(self.board):
            self.win_status = "draw"

        return self.win_status

    def undo(self):
        if not self.board:
            return False
        (row, col), player = self.board.popitem()
        self.turn_count -= 1
        self.redo_stack.append((row, col, player))
        self.win_status = 0
        self.winning_line = []
        self.turn_start_time = time.monotonic()
        return True

    def redo(self):
        if not self.redo_stack:
            return False
        row, col, player = self.redo_stack.pop()
        self.board[(row, col)] = player
        self.turn_count += 1
        self.win_status = 0
        self.turn_start_time = time.monotonic()
        self._check_game_end(row, col, player)
        return True
