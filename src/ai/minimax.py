import math
import time

from src.ai.heuristic import WIN_SCORE, evaluate_board, score_move
from src.ai.move_generator import get_candidates, get_center_cell
from src.logic.win_checker import check_win


def _other_player(player):
    return 2 if player == 1 else 1


def _find_immediate_win(board, candidates, player, size, win_length, block_ends):
    """Tìm ô trống mà `player` đánh vào sẽ thắng ngay lập tức (nếu có)."""
    for r, c in candidates:
        board[(r, c)] = player
        won = check_win(
            board, r, c, player,
            block_both_ends=block_ends,
            win_length=win_length,
            size=size,
        )
        del board[(r, c)]
        if won:
            return (r, c)
    return None


def _ordered_candidates(board, current_turn, size, win_length, block_ends, infinite, max_candidates):
    candidates = get_candidates(
        board, size,
        win_length=win_length,
        radius=2,
        infinite=infinite,
        filter_dead=True,
        player=current_turn,
    )
    if len(candidates) <= 1:
        return candidates

    scored = [
        (score_move(board, r, c, current_turn, size, win_length, block_ends), (r, c))
        for r, c in candidates
    ]
    scored.sort(key=lambda item: item[0], reverse=True)
    if max_candidates is not None:
        scored = scored[:max_candidates]
    return [pos for _, pos in scored]


def minimax(
    board,
    depth,
    alpha,
    beta,
    current_turn,
    ai_player,
    size,
    win_length=5,
    block_ends=False,
    infinite=False,
    last_move=None,
    max_candidates=12,
    deadline=None,
):
    """Minimax kèm cắt tỉa Alpha-Beta."""
    if last_move is not None:
        lr, lc, lp = last_move
        if check_win(
            board, lr, lc, lp,
            block_both_ends=block_ends,
            win_length=win_length,
            size=size,
        ):
            # Cộng/trừ depth để ưu tiên thắng nhanh nhất và thua chậm nhất
            return (WIN_SCORE + depth) if lp == ai_player else (-WIN_SCORE - depth)

    if not infinite and len(board) >= size * size:
        return 0

    if depth == 0 or (deadline is not None and time.monotonic() >= deadline):
        return evaluate_board(board, ai_player, current_turn, size, win_length, block_ends)

    candidates = _ordered_candidates(
        board, current_turn, size, win_length, block_ends, infinite, max_candidates
    )
    if not candidates:
        return evaluate_board(board, ai_player, current_turn, size, win_length, block_ends)

    next_turn = _other_player(current_turn)
    is_max = (current_turn == ai_player)

    if is_max:
        best_val = -math.inf
        for r, c in candidates:
            board[(r, c)] = current_turn
            val = minimax(
                board, depth - 1, alpha, beta, next_turn, ai_player,
                size, win_length, block_ends, infinite,
                last_move=(r, c, current_turn),
                max_candidates=max_candidates,
                deadline=deadline,
            )
            del board[(r, c)]
            if val > best_val:
                best_val = val
            if val > alpha:
                alpha = val
            if beta <= alpha:
                break
        return best_val

    best_val = math.inf
    for r, c in candidates:
        board[(r, c)] = current_turn
        val = minimax(
            board, depth - 1, alpha, beta, next_turn, ai_player,
            size, win_length, block_ends, infinite,
            last_move=(r, c, current_turn),
            max_candidates=max_candidates,
            deadline=deadline,
        )
        del board[(r, c)]
        if val < best_val:
            best_val = val
        if val < beta:
            beta = val
        if beta <= alpha:
            break
    return best_val


def find_best_move(
    board,
    ai_player,
    size,
    win_length=5,
    block_ends=False,
    infinite=False,
    depth=2,
    max_candidates=12,
    time_limit=0.8,
):
    """Chọn nước đi tốt nhất cho AI kết hợp tầng chiến thuật nhanh và Minimax + Alpha-Beta."""
    if not board:
        return get_center_cell(size, infinite=infinite)

    all_candidates = get_candidates(
        board, size,
        win_length=win_length,
        radius=2,
        infinite=infinite,
        filter_dead=True,
        player=ai_player,
    )
    if not all_candidates:
        return None
    if len(all_candidates) == 1:
        return all_candidates[0]

    # Tầng chiến thuật 0ms: thắng ngay hoặc chặn đối thủ thắng ngay
    win_now = _find_immediate_win(board, all_candidates, ai_player, size, win_length, block_ends)
    if win_now is not None:
        return win_now

    opponent = _other_player(ai_player)
    block_now = _find_immediate_win(board, all_candidates, opponent, size, win_length, block_ends)
    if block_now is not None:
        return block_now

    # Sắp xếp ứng viên và cắt top K
    ordered = _ordered_candidates(
        board, ai_player, size, win_length, block_ends, infinite, max_candidates
    )

    deadline = (time.monotonic() + time_limit) if time_limit is not None else None
    best_move = ordered[0]
    best_val = -math.inf
    alpha = -math.inf
    beta = math.inf

    for r, c in ordered:
        board[(r, c)] = ai_player
        val = minimax(
            board, depth - 1, alpha, beta, opponent, ai_player,
            size, win_length, block_ends, infinite,
            last_move=(r, c, ai_player),
            max_candidates=max_candidates,
            deadline=deadline,
        )
        del board[(r, c)]
        if val > best_val:
            best_val = val
            best_move = (r, c)
        if val > alpha:
            alpha = val
        if deadline is not None and time.monotonic() >= deadline:
            break

    return best_move
