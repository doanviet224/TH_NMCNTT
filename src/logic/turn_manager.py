EMPTY, X, O = 0, 1, 2
class TurnManager:
    def __init__(self, first="black", names=None):
        # names: {X: "tên người chơi X", O: "tên người chơi O"}; thiếu thì dùng tên mặc định
        self.names = {X: "Player X", O: "Player O"}
        if names:
            self.names.update(names)
        self.reset(first)

    def reset(self, first="black"):
        """Bắt đầu ván mới"""
        self.current = X if first == "black" else O
        self.last_player = None     # người vừa đi xong nước gần nhất
        self.finished = False

    def other(self, player):
        return O if player == X else X

    def is_valid_move(self, grid, row, col):
        """Hợp lệ khi ván chưa kết thúc, ô nằm trong bàn và còn trống"""
        if self.finished:
            return False
        if not (0 <= row < len(grid) and 0 <= col < len(grid[0])):
            return False
        return grid[row][col] == EMPTY

    def play(self, grid, row, col):
        """Đặt quân cho người đang tới lượt rồi chuyển lượt.
        Trả về người vừa đi (X hoặc O); trả về None nếu nước đi không hợp lệ
        """
        if not self.is_valid_move(grid, row, col):
            return None
        mover = self.current
        grid[row][col] = mover
        self.last_player = mover
        self.current = self.other(mover)
        return mover

    def end(self):
        """Gọi khi có người thắng hoặc hòa: không cho đi thêm."""
        self.finished = True

    def name_of(self, player):
        """Tên của người chơi X hoặc O."""
        return self.names[player]

    def set_name(self, player, name):
        """Đổi tên một người chơi; tên rỗng thì giữ tên cũ."""
        if name and name.strip():
            self.names[player] = name.strip()

    @property
    def current_name(self):
        """Tên người đang tới lượt."""
        return self.names[self.current]

    @property
    def last_name(self):
        """Tên người vừa đi (người thắng nếu nước đó thắng); None nếu chưa ai đi."""
        return None if self.last_player is None else self.names[self.last_player]

    @property
    def symbol(self):
        """Ký tự của người đang tới lượt, dùng để hiển thị."""
        return "X" if self.current == X else "O"
