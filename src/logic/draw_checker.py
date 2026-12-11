class DrawChecker:

    def __init__(self, size, infinite=False):
        self.size = size
        self.infinite = infinite

    def _occupied_count(self, board):
        if board is None or self.size is None or self.size <= 0:
            return 0

            if isinstance(board, dict):
                return sum (
                    1
                    for pos, val in board.items()
                    if val != 0
                    and isinstance(pos, tuple)
                    and len(pos) == 2
                    and 0 <= pos[0] < self.size
                    and 0 <= pos[1] < self.size
                )
        
        if isinstance(board, (list, tuple)):
            if not board:
                return 0
            if isinstance(board[0], dict):
                occupied = {
                    (cell["row"], cell["col"])
                    for cell in board
                    if cell.get("symbol", 0) != 0
                    and 0 <= cell["row"] < self.size
                    and 0 <= cell["col"] < self.size
                }
                return len(occupied)
            return sum(
                1
                for r in range(min(self.size, len(board)))
                for c in range(min(self.size, len(board[r])))
                if board[r][c] != 0
            )
        return 0

    def is_full(self, board):
        """Trả về True khi toàn bộ size * size ô trên bàn cờ đều đã có quân."""
        if board is None:
            return False
        if hasattr(board, "is_full"):
            return bool(board.is_full())
        if self.size is None or self.size <= 0:
            return False
        return self._occupied_count(board) >= self.size * self.size

    def is_draw(self, board, has_winner=False):
        """Hòa khi: chưa có người thắng, không phải bàn vô hạn, và bàn đã đầy."""
        if has_winner:
            return False
        return self.is_full(board)