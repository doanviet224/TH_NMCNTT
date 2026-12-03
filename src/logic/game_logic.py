from src.logic.win_checker import check_win
from src.logic.draw_checker import DrawChecker


class GameLogic:
    def __init__(self, size, block_both_ends=False, infinite=False):
        self.size = size
        self.board = {}
        self.turn_count = 0
        self.win_status = None  # None: đang đánh, 1: player 1 thắng, 2: player 2 thắng, "draw": hòa
        self.block_both_ends = block_both_ends
        self.draw_checker = DrawChecker(size, infinite=infinite)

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
