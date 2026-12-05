from src.logic.win_checker import check_win
from src.logic.draw_checker import DrawChecker


class GameLogic:
    def __init__(self, config):
        self.config = config
        self.infinite = config.get("infinite", False)
        self.size = 100 if self.infinite else config.get("size", 15)
        self.win_length = config.get("win", 5)
        self.block_both_ends = config.get("block_ends", False)
        self.board = {}
        self.turn_count = 0
        self.win_status = None
        self.turn_time = config.get("turn_time", 5.0)
        self.time_left = self.turn_time
        self.draw_checker = DrawChecker(self.size, infinite=self.infinite)

    def update(self, dt):
        if self.win_status is not None:
            return
        self.time_left = max(0.0, self.time_left - dt)

    def get_turn_info(self):
        current_player = 2 if self.turn_count % 2 == 1 else 1
        return current_player, self.time_left
        
    def notify_cell_clicked(self, row, col):
        print(f"Pressed cell: ({row}, {col})")

        # --DEMO--- will be removeo
        # if (row, col) not in self.board:
        #     self.turn_count += 1
        #     player = 1 if self.turn_count % 2 == 1 else 2
        #     self.board[(row, col)] = player
        # ---------------------------------------------------------

        if self.win_status is not None:
            return

        if not (0 <= row < self.size and 0 <= col < self.size) or (row, col) in self.board:
            return

        self.turn_count += 1
        player = 1 if self.turn_count % 2 == 1 else 2
        self.board[(row, col)] = player
        self.time_left = self.turn_time

        if check_win(
            self.board,
            row,
            col,
            player,
            block_both_ends=self.block_both_ends,
            size=self.size
        ):
            self.win_status = player
            return

        if self.draw_checker.is_draw(self.board):
            self.win_status = "draw"
