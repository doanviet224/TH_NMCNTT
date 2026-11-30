class DrawChecker:

    def __init__(self, size, infinite=False):
        self.size = size
        self.infinite = infinite

    def is_full(self, board):
        return len(board) >= self.size * self.size

    def is_draw(self, board, has_winner=False):
        if has_winner or self.infinite:
            return False
        return self.is_full(board)
