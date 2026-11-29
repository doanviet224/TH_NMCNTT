class DrawChecker:
    def __init__(self, size, infinite=False, empty=0):
        self.size = size
        self.infinite = infinite
        self.empty = empty

    def is_full(self, grid):
        return all(cell != self.empty for row in grid for cell in row)

    def is_draw(self, grid, has_winner=False):
        if has_winner or self.infinite:
            return False
        return self.is_full(grid)
