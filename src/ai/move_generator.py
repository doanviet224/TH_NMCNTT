DIRECTIONS = (
    (0, 1),   # Ngang
    (1, 0),   # Dọc
    (1, 1),   # Chéo \
    (1, -1),  # Chéo /
)

EMPTY = 0


def get_center_cell(size, infinite=False):
    """Ô khởi đầu hợp lý khi bàn cờ còn trống."""
    if infinite:
        return (45, 45)
    return (size // 2, size // 2)


def get_bounding_box(board, size, margin=2):
    """Tính khung chữ nhật bao quanh các quân đã đánh, mở rộng thêm margin ô."""
    rows = [r for r, _ in board]
    cols = [c for _, c in board]
    r_min = max(0, min(rows) - margin)
    r_max = min(size - 1, max(rows) + margin)
    c_min = max(0, min(cols) - margin)
    c_max = min(size - 1, max(cols) + margin)
    return r_min, r_max, c_min, c_max


def _max_contiguous_space(board, row, col, dr, dc, size, opponent):
    """Đếm số ô liên thông tối đa (không chứa quân địch và không vượt biên) đi qua (row, col)."""
    space = 1
    for sign in (1, -1):
        r, c = row + sign * dr, col + sign * dc
        while 0 <= r < size and 0 <= c < size and board.get((r, c), EMPTY) != opponent:
            space += 1
            r += sign * dr
            c += sign * dc
    return space


def has_winning_potential(board, row, col, player, size, win_length):
    """Kiểm tra (row, col) có ít nhất 1 hướng đủ chỗ tạo thành win_length quân liên tiếp không."""
    opponent = 2 if player == 1 else 1
    for dr, dc in DIRECTIONS:
        if _max_contiguous_space(board, row, col, dr, dc, size, opponent) >= win_length:
            return True
    return False


def get_candidates(board, size, win_length=5, radius=2, infinite=False, filter_dead=True, player=None):
    """Sinh danh sách các ô trống tiềm năng nằm gần các quân đã đánh."""
    if not board:
        return [get_center_cell(size, infinite=infinite)]

    r_min, r_max, c_min, c_max = get_bounding_box(board, size, margin=radius)
    candidate_set = set()

    for (pr, pc) in board:
        for dr in range(-radius, radius + 1):
            nr = pr + dr
            if nr < r_min or nr > r_max:
                continue
            for dc in range(-radius, radius + 1):
                nc = pc + dc
                if nc < c_min or nc > c_max:
                    continue
                if (nr, nc) not in board:
                    candidate_set.add((nr, nc))

    candidates = list(candidate_set)

    if filter_dead and player is not None:
        opponent = 2 if player == 1 else 1
        alive = [
            cell for cell in candidates
            if (
                has_winning_potential(board, cell[0], cell[1], player, size, win_length)
                or has_winning_potential(board, cell[0], cell[1], opponent, size, win_length)
            )
        ]
        if alive:
            candidates = alive

    return candidates
