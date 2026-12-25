from src.logic.win_checker import check_win

DIRECTIONS = (
    (0, 1),   # Ngang
    (1, 0),   # Dọc
    (1, 1),   # Chéo \
    (1, -1),  # Chéo /
)

EMPTY = 0

WIN_SCORE = 1_000_000
FORCED_WIN_SCORE = 800_000
IMMEDIATE_WIN_SCORE = 900_000
DOUBLE_FOUR_THREE_BONUS = 120_000
DOUBLE_THREE_BONUS = 80_000
OPEN_FOUR_SCORE = 200_000
SINGLE_FOUR_SCORE = 10_000
OPEN_THREE_SCORE = 5_000
CONTIGUOUS_THREE_BONUS = 500
CLOSED_THREE_SCORE = 500
OPEN_TWO_SCORE = 100
CLOSED_TWO_SCORE = 20


def _other_player(player):
    return 2 if player == 1 else 1


def _get_segments_for_direction(board, size, player, dr, dc):
    """Tách các đoạn liên thông chỉ chứa {player, EMPTY} theo hướng (dr, dc).

    Chỉ duyệt các đường thực sự có quân của `player` để tối ưu cho bàn cờ lớn (100x100).
    """
    opponent = _other_player(player)
    seen_lines = set()
    segments = []

    for (r, c), val in board.items():
        if val != player:
            continue

        # Tìm điểm đầu đường thẳng (r0, c0) theo hướng (dr, dc)
        steps_back = 0
        if dr > 0:
            steps_back = r // dr
        if dc > 0:
            steps_back = min(steps_back, c // dc) if dr > 0 else c // dc
        elif dc < 0:
            steps_back = min(steps_back, (size - 1 - c) // (-dc)) if dr > 0 else (size - 1 - c) // (-dc)

        r0 = r - steps_back * dr
        c0 = c - steps_back * dc
        if (r0, c0) in seen_lines:
            continue
        seen_lines.add((r0, c0))

        # Quét toàn bộ đường thẳng, ngắt đoạn khi gặp quân địch
        cr, cc = r0, c0
        current = []
        while 0 <= cr < size and 0 <= cc < size:
            cell_val = board.get((cr, cc), EMPTY)
            if cell_val == opponent:
                if current:
                    segments.append(current)
                    current = []
            else:
                current.append(((cr, cc), cell_val))
            cr += dr
            cc += dc
        if current:
            segments.append(current)

    return segments


def _is_contiguous(window, player):
    """Kiểm tra các quân của `player` trong cửa sổ có đứng liền nhau không."""
    indices = [i for i, (_, val) in enumerate(window) if val == player]
    if len(indices) <= 1:
        return True
    return (indices[-1] - indices[0] + 1) == len(indices)


def _can_win_at(board, cell, player, size, win_length, block_ends):
    """Kiểm tra đặt `player` vào ô trống `cell` có thắng thật sự không (tôn trọng block_ends)."""
    if cell in board:
        return False
    board[cell] = player
    won = check_win(
        board,
        cell[0],
        cell[1],
        player,
        block_both_ends=block_ends,
        win_length=win_length,
        size=size,
    )
    del board[cell]
    return won


def analyze_player(board, player, size, win_length=5, block_ends=False):
    """Phân tích toàn bộ thế cờ của `player`.

    Trả về dict:
    - score: tổng điểm heuristic (không bị nổ điểm trên cùng 1 đoạn chồng lấn)
    - win_cells: set các ô trống thắng ngay (1-move win) — OO_OO và OO_OOO đều chỉ thêm 1 ô duy nhất
    - open_threes: số hướng/đoạn có thế win_length - 2 mở 2 đầu
    - has_win: True nếu đã có chuỗi thắng hợp lệ
    """
    total_score = 0
    win_cells = set()
    open_threes = 0
    has_win = False

    for dr, dc in DIRECTIONS:
        segments = _get_segments_for_direction(board, size, player, dr, dc)
        for seg in segments:
            # Fix lỗi góc/mép: đoạn không đủ win_length ô -> đường cụt, 0 điểm
            if len(seg) < win_length:
                continue

            seg_best = 0
            seg_has_open_three = False
            seg_win_cells = set()

            for start in range(len(seg) - win_length + 1):
                window = seg[start:start + win_length]
                count = sum(1 for _, val in window if val == player)
                if count == 0:
                    continue

                if count == win_length:
                    # Đã đủ chuỗi win_length — kiểm tra luật chặn 2 đầu
                    r0, c0 = window[0][0]
                    if check_win(board, r0, c0, player, block_both_ends=block_ends, win_length=win_length, size=size):
                        has_win = True
                        seg_best = WIN_SCORE
                    continue

                if count == win_length - 1:
                    empty_cells = [pos for pos, val in window if val == EMPTY]
                    if len(empty_cells) == 1:
                        e = empty_cells[0]
                        if _can_win_at(board, e, player, size, win_length, block_ends):
                            seg_win_cells.add(e)
                            seg_best = max(seg_best, SINGLE_FOUR_SCORE)
                    continue

                # Kiểm tra 2 đầu của cửa sổ có mở (nằm trong segment và là ô trống)
                left_open = start > 0 and seg[start - 1][1] == EMPTY
                right_open = (start + win_length < len(seg)) and seg[start + win_length][1] == EMPTY
                both_open = left_open and right_open
                one_open = left_open or right_open

                if count == win_length - 2 and win_length >= 3:
                    if both_open:
                        sc = OPEN_THREE_SCORE + (CONTIGUOUS_THREE_BONUS if _is_contiguous(window, player) else 0)
                        seg_has_open_three = True
                    elif one_open:
                        sc = CLOSED_THREE_SCORE
                    else:
                        # Trường hợp OO_O_ nằm gọn trong 5 ô mà 2 đầu cửa sổ sát mép/địch
                        # Vẫn tính nếu có 2 ô trống bên trong để tạo threat
                        sc = CLOSED_THREE_SCORE // 2
                    seg_best = max(seg_best, sc)

                elif count == win_length - 3 and win_length >= 4:
                    sc = OPEN_TWO_SCORE if both_open else (CLOSED_TWO_SCORE if one_open else 0)
                    seg_best = max(seg_best, sc)

            # Nếu cùng 1 đoạn có >= 2 ô thắng khác nhau (vd _OOOO_) -> thế thắng chắc
            if len(seg_win_cells) >= 2:
                seg_best = max(seg_best, OPEN_FOUR_SCORE)

            win_cells.update(seg_win_cells)
            # Một đoạn đã có threat 4 (seg_win_cells) thì không tính thêm open_three
            # để tránh tự ghép giả thành nước đôi 4-3 trên cùng 1 hàng (như OO_OOO)
            if seg_has_open_three and not seg_win_cells:
                open_threes += 1

            # Fix lỗi nổ điểm: chỉ cộng điểm MAX của mỗi đoạn, KHÔNG cộng dồn cửa sổ chồng lấn
            total_score += seg_best

    # Bổ sung điểm nước đôi (Fork / Double Threat)
    if len(win_cells) >= 2:
        total_score += OPEN_FOUR_SCORE
    elif len(win_cells) >= 1 and open_threes >= 1:
        total_score += DOUBLE_FOUR_THREE_BONUS
    elif open_threes >= 2:
        total_score += DOUBLE_THREE_BONUS

    return {
        "score": total_score,
        "win_cells": win_cells,
        "open_threes": open_threes,
        "has_win": has_win,
    }


def evaluate_board(board, ai_player, current_turn, size, win_length=5, block_ends=False):
    """Chấm điểm toàn bàn cờ theo góc nhìn `ai_player` có xét `current_turn`."""
    opponent = _other_player(ai_player)

    ai_info = analyze_player(board, ai_player, size, win_length, block_ends)
    opp_info = analyze_player(board, opponent, size, win_length, block_ends)

    if ai_info["has_win"]:
        return WIN_SCORE
    if opp_info["has_win"]:
        return -WIN_SCORE

    # Fix lỗi không xét lượt đánh: phe cầm lượt có ô thắng ngay sẽ thắng tức thì
    if current_turn == ai_player and len(ai_info["win_cells"]) >= 1:
        return IMMEDIATE_WIN_SCORE
    if current_turn == opponent and len(opp_info["win_cells"]) >= 1:
        return -IMMEDIATE_WIN_SCORE

    # Thế không thể chặn trong 1 nước (>= 2 ô thắng khác nhau)
    if len(opp_info["win_cells"]) >= 2:
        return -FORCED_WIN_SCORE
    if len(ai_info["win_cells"]) >= 2:
        return FORCED_WIN_SCORE

    # Nhân hệ số nhẹ 1.15 cho phe đang cầm lượt vì có quyền ra tay trước
    ai_weight = 1.15 if current_turn == ai_player else 1.0
    opp_weight = 1.15 if current_turn == opponent else 1.0

    return ai_info["score"] * ai_weight - opp_info["score"] * opp_weight


def score_move(board, row, col, player, size, win_length=5, block_ends=False):
    """Chấm điểm nhanh 1 ô ứng viên (tấn công + phòng thủ) để sắp xếp cho Alpha-Beta."""
    if (row, col) in board:
        return -1

    opponent = _other_player(player)
    total = 0

    for target, weight in ((player, 1.1), (opponent, 1.0)):
        board[(row, col)] = target
        if check_win(board, row, col, target, block_both_ends=block_ends, win_length=win_length, size=size):
            del board[(row, col)]
            return WIN_SCORE if target == player else IMMEDIATE_WIN_SCORE

        info = 0
        for dr, dc in DIRECTIONS:
            count = 1
            blocked = 0
            for sign in (1, -1):
                r, c = row + sign * dr, col + sign * dc
                while 0 <= r < size and 0 <= c < size and board.get((r, c), EMPTY) == target:
                    count += 1
                    r += sign * dr
                    c += sign * dc
                if not (0 <= r < size and 0 <= c < size) or board.get((r, c), EMPTY) == _other_player(target):
                    blocked += 1

            if count >= win_length - 1 and blocked < 2:
                info += OPEN_FOUR_SCORE if blocked == 0 else SINGLE_FOUR_SCORE
            elif count == win_length - 2:
                info += OPEN_THREE_SCORE if blocked == 0 else CLOSED_THREE_SCORE
            elif count == win_length - 3 and blocked < 2:
                info += OPEN_TWO_SCORE if blocked == 0 else CLOSED_TWO_SCORE
        del board[(row, col)]
        total += info * weight

    return total
