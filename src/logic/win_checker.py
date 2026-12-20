
EMPTY = 0

DIRECTIONS = [
    (0, 1),    # Horizontal
    (1, 0),    # Vertical
    (1, 1),    # Diagonal \
    (1, -1)    # Diagonal /
]


def get_cell(board, row, col, size=None):
    """
    Get the value at cell (row, col).

    Returns:
    - None if outside the board.
    - EMPTY (0) if the cell is empty.
    - Player value (e.g. 1 or 2) if occupied.
    """
    if size is not None and not (0 <= row < size and 0 <= col < size):
        return None

    if hasattr(board, "get_cell"):
        return board.get_cell(row, col)

    if isinstance(board, dict):
        return board.get((row, col), EMPTY)

    if isinstance(board, list):
        if not board:
            return EMPTY
        if isinstance(board[0], dict):
            for cell in board:
                if cell["row"] == row and cell["col"] == col:
                    return cell["symbol"]
            return EMPTY
        if 0 <= row < len(board) and 0 <= col < len(board[row]):
            return board[row][col]
        return None

    return None


def count_direction(board, row, col, dr, dc, player, size=None):
    """
    Count consecutive pieces in one direction.
    Does not include the starting cell.
    """
    count = 0

    row += dr
    col += dc

    while get_cell(board, row, col, size) == player:
        count += 1
        row += dr
        col += dc

    return count


def check_blocked_ends(
    board,
    row,
    col,
    dr,
    dc,
    player,
    count_forward=None,
    count_backward=None,
    size=None
):
    """
    Check whether both ends of a consecutive line are blocked.

    An end is blocked if:
    - It is outside the board.
    - It contains the opponent's piece.

    An empty cell is not blocked.
    """
    if count_forward is None:
        count_forward = count_direction(
            board, row, col, dr, dc, player, size
        )

    if count_backward is None:
        count_backward = count_direction(
            board, row, col, -dr, -dc, player, size
        )

    start_row = row - (count_backward + 1) * dr
    start_col = col - (count_backward + 1) * dc

    end_row = row + (count_forward + 1) * dr
    end_col = col + (count_forward + 1) * dc

    before = get_cell(board, start_row, start_col, size)
    after = get_cell(board, end_row, end_col, size)

    blocked_before = (
        before is None or (before != EMPTY and before != player)
    )

    blocked_after = (
        after is None or (after != EMPTY and after != player)
    )

    return blocked_before, blocked_after


def get_winning_line(
    board,
    row,
    col,
    player,
    block_both_ends=False,
    win_length=5,
    size=None
):
    """
    Return the ordered list of winning (row, col) cells if (row, col)
    completes a winning line, otherwise an empty list.
    """
    if get_cell(board, row, col, size) != player:
        return []

    for dr, dc in DIRECTIONS:

        count_forward = count_direction(
            board, row, col, dr, dc, player, size
        )

        count_backward = count_direction(
            board, row, col, -dr, -dc, player, size
        )

        total = 1 + count_forward + count_backward

        if total < win_length:
            continue

        if block_both_ends:
            blocked_before, blocked_after = check_blocked_ends(
                board,
                row,
                col,
                dr,
                dc,
                player,
                count_forward=count_forward,
                count_backward=count_backward,
                size=size
            )

            if blocked_before and blocked_after:
                continue

        return [
            (row + i * dr, col + i * dc)
            for i in range(-count_backward, count_forward + 1)
        ]

    return []


def check_win_conditions(
    board,
    row,
    col,
    player,
    block_both_ends=False,
    win_length=5,
    size=None
):
    """
    Check winning conditions in all four directions.
    """
    return bool(
        get_winning_line(
            board,
            row,
            col,
            player,
            block_both_ends=block_both_ends,
            win_length=win_length,
            size=size,
        )
    )


def check_win(
    board,
    row,
    col,
    player,
    block_both_ends=False,
    win_length=5,
    size=None
):
    """
    Public function used by the game.
    """
    return check_win_conditions(
        board,
        row,
        col,
        player,
        block_both_ends,
        win_length,
        size
    )


def check_draw(board, size=None, infinite=False):
    """
    Check whether the board is full.
    """
    if hasattr(board, "is_full"):
        return board.is_full()
    if infinite or size is None:
        return False
    if isinstance(board, dict):
        return len(board) >= size * size
    if isinstance(board, list):
        if not board or isinstance(board[0], dict):
            return len(board) >= size * size
        return all(cell != EMPTY for r in board for cell in r)
    return False
