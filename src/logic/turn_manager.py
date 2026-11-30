try:
    from .move import make_cell, find_cell     # chạy trong package
except ImportError:
    from move import make_cell, find_cell      # chạy trực tiếp để test

EMPTY, X, O = 0, 1, 2
class TurnManager:
    def __init__(self, first="black", names=None, size=None):
        self.size = size            # số ô mỗi cạnh của bàn; None thì không kiểm tra biên
        # names: {X: "tên người chơi X", O: "tên người chơi O"}; thiếu thì dùng tên mặc định
        self.names = {X: "Player X", O: "Player O"}
        if names:
            self.names.update(names)
        self.reset(first)

    def reset(self, first="black"):
        """Bắt đầu ván mới."""
        self.current = X if first == "black" else O
        self.last_player = None     # người vừa đi xong nước gần nhất
        self.finished = False

    def other(self, player):
        return O if player == X else X

    def is_valid_move(self, board, row, col):
        """Hợp lệ khi ván chưa kết thúc, ô nằm trong bàn và còn trống."""
        if self.finished:
            return False
        if self.size is not None and not (0 <= row < self.size and 0 <= col < self.size):
            return False
        return find_cell(board, row, col) is None

    def play(self, board, row, col):
        """Đặt quân cho người đang tới lượt rồi chuyển lượt.

        Trả về người vừa đi (X hoặc O); trả về None nếu nước đi không hợp lệ
        (khi đó không đặt quân và không đổi lượt).
        """
        if not self.is_valid_move(board, row, col):
            return None
        mover = self.current
        board.append(make_cell(row, col, mover))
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
        """Tên người vừa đi (người thắng nếu nước đó thắng) - none nếu chưa ai đi."""
        return None if self.last_player is None else self.names[self.last_player]

    @property
    def symbol(self):
        """người đang tới lượt, dùng để hiển thị."""
        return "X" if self.current == X else "O"
