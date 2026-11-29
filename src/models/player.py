from dataclasses import dataclass

EMPTY, X, O = 0, 1, 2   # cùng giá trị với turn_manager.py và grid


@dataclass
class Player:
    """Một người chơi: tên, quân cờ (X hoặc O) và có phải máy không."""
    name: str
    symbol: int                 # X hoặc O
    is_computer: bool = False

    @property
    def mark(self):
        """Ký tự để hiển thị: "X" hoặc "O"."""
        return "X" if self.symbol == X else "O"
