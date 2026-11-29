try:
    from .player import Player, EMPTY, X, O      
    from .move import Move
except ImportError:
    from player import Player, EMPTY, X, O       
    from move import Move

PLAYING, WIN, DRAW = "playing", "win", "draw"
INFINITE_CELLS = 100    # bàn "vô hạn" thực chất là 100x100 (khớp Board.real_cells)


class GameData:
    """Dữ liệu của một ván: cấu hình, 2 người chơi, bàn cờ, lịch sử nước đi, trạng thái.

    Chỉ lưu dữ liệu, không có luật chơi. Cách dùng trong game.py:
        self.data = GameData(self.menu.get_config())
        self.turns = TurnManager(self.data.first, names={X: self.data.players[X].name,
                                                         O: self.data.players[O].name})
        mover = self.turns.play(self.data.grid, row, col)   # TurnManager ghi quân vào grid
        if mover is not None:
            self.data.add_move(row, col, mover)             # GameData chỉ ghi vào lịch sử
            if won:
                self.data.finish_win(mover)
            elif draw_checker.is_draw(self.data.grid):
                self.data.finish_draw()
    """

    def __init__(self, config):
        self.opponent = config.get("opponent", "PVP")       # "PVE" | "PVP"
        self.mode = config.get("mode", "classic")           # "tictactoe" | "classic" | "custom"
        self.infinite = bool(config.get("infinite", False))
        self.block_ends = bool(config.get("block_ends", False))
        self.win_length = config.get("win", 5)              # số quân liên tiếp để thắng
        self.first = config.get("first", "black")           # "black" | "white"
        self.size = config.get("size") or 15                # None khi infinite -> 15 như game.py
        self.cells = INFINITE_CELLS if self.infinite else self.size   # số ô mỗi cạnh của grid

        pve = self.opponent == "PVE"
        self.players = {
            X: Player(config.get("name1") or ("You" if pve else "Player 1"), X),
            O: Player(config.get("name2") or ("Computer" if pve else "Player 2"), O, is_computer=pve),
        }
        self.first_symbol = X if self.first == "black" else O
        self.reset()

    def reset(self):
        """Xóa ván cũ, giữ nguyên cấu hình và người chơi."""
        self.grid = [[EMPTY] * self.cells for _ in range(self.cells)]
        self.moves = {}             # dict {số thứ tự: Move}, vd {1: Move(...), 2: Move(...)}
        self.status = PLAYING       # PLAYING | WIN | DRAW
        self.winner = None          # X hoặc O khi status == WIN

    # ---------- Người chơi ----------
    def player_of(self, symbol):
        return self.players[symbol]

    @property
    def winner_player(self):
        """Player thắng cuộc, None nếu chưa có."""
        return None if self.winner is None else self.players[self.winner]

    # ---------- Nước đi ----------
    def add_move(self, row, col, symbol):
        """Ghi một nước đi vào lịch sử (khóa = số thứ tự) và trả về Move. Không ghi vào grid."""
        number = len(self.moves) + 1
        move = Move(row, col, symbol, number)
        self.moves[number] = move
        return move

    @property
    def last_move(self):
        return self.moves[len(self.moves)] if self.moves else None

    @property
    def move_count(self):
        return len(self.moves)

    # ---------- Trạng thái ván ----------
    def finish_win(self, symbol):
        self.status, self.winner = WIN, symbol

    def finish_draw(self):
        self.status, self.winner = DRAW, None

    @property
    def is_over(self):
        return self.status != PLAYING
