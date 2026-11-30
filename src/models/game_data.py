try:
    from .player import Player, EMPTY, X, O      # chạy trong package
    from .move import make_move, find_cell
except ImportError:
    from player import Player, EMPTY, X, O       # chạy trực tiếp để test
    from move import make_move, find_cell

PLAYING, WIN, DRAW = "playing", "win", "draw"
INFINITE_CELLS = 100    # bàn "vô hạn" thực chất là 100x100 (khớp Board.real_cells)


class GameData:
    def __init__(self, config):
        self.opponent = config.get("opponent", "PVP")       # "PVE" | "PVP"
        self.mode = config.get("mode", "classic")           # "tictactoe" | "classic" | "custom"
        self.infinite = bool(config.get("infinite", False))
        self.block_ends = bool(config.get("block_ends", False))
        self.win_length = config.get("win", 5)              # số quân liên tiếp để thắng
        self.first = config.get("first", "black")           # "black" "white"
        self.size = config.get("size") or 15                # None khi infinite --> 15 như game.py
