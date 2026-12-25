import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.ai.ai_player import AIPlayer
from src.ai.heuristic import analyze_player, evaluate_board
from src.ai.minimax import find_best_move
from src.ai.move_generator import has_winning_potential


def test_immediate_win_and_block_oo_oo():
    # AI (2) có thế OO_OO -> phải đánh ngay vào (7, 7) để thắng
    board = {(7, 5): 2, (7, 6): 2, (7, 8): 2, (7, 9): 2, (0, 0): 1}
    move = find_best_move(board, ai_player=2, size=15, win_length=5, block_ends=False, depth=2)
    assert move == (7, 7), f"Expected winning move (7, 7), got {move}"

    # Đối thủ (1) có thế XX_XX -> AI (2) phải chặn ngay (7, 7)
    board_block = {(7, 5): 1, (7, 6): 1, (7, 8): 1, (7, 9): 1, (6, 6): 2}
    move_b = find_best_move(board_block, ai_player=2, size=15, win_length=5, block_ends=False, depth=2)
    assert move_b == (7, 7), f"Expected blocking move (7, 7), got {move_b}"


def test_no_score_explosion_oo_ooo_vs_oo_oo():
    board_5 = {(7, 5): 2, (7, 6): 2, (7, 8): 2, (7, 9): 2}
    board_6 = {(7, 5): 2, (7, 6): 2, (7, 8): 2, (7, 9): 2, (7, 10): 2}

    info_5 = analyze_player(board_5, player=2, size=15, win_length=5, block_ends=False)
    info_6 = analyze_player(board_6, player=2, size=15, win_length=5, block_ends=False)

    assert info_5["win_cells"] == {(7, 7)}
    assert info_6["win_cells"] == {(7, 7)}
    assert info_5["score"] == info_6["score"], f"Score mismatch: {info_5['score']} vs {info_6['score']}"


def test_gapped_three_oo_o():
    # Đối thủ (1) có OO_O_ trên hàng 7 -> AI (2) phải nhận ra threat mở và không bỏ qua
    board = {(7, 5): 1, (7, 6): 1, (7, 8): 1, (5, 5): 2}
    info = analyze_player(board, player=1, size=15, win_length=5, block_ends=False)
    assert info["open_threes"] >= 1, f"Expected open_threes >= 1 for OO_O_, got {info}"
    assert info["score"] > 0


def test_corner_dead_line_zero_score():
    # Đường chéo / qua (0,3)-(1,2)-(2,1)-(3,0) chỉ dài 4 ô -> không thể nối 5
    board = {(0, 3): 2, (1, 2): 2}
    from src.ai.heuristic import _get_segments_for_direction
    from src.ai.move_generator import _max_contiguous_space

    assert _max_contiguous_space(board, 0, 3, 1, -1, size=15, opponent=1) == 4
    segs = _get_segments_for_direction(board, size=15, player=2, dr=1, dc=-1)
    assert all(len(seg) < 5 for seg in segs), f"Expected dead corner segments < 5, got {segs}"


def test_turn_sensitivity():
    # Thế XXXX_ (4 quân của 1, còn 1 ô trống (7, 9) sát biên hoặc bị chặn đầu (7, 4))
    board = {(7, 4): 2, (7, 5): 1, (7, 6): 1, (7, 7): 1, (7, 8): 1}
    # Khi đang tới lượt phe 1 -> cực bất lợi cho AI (2)
    score_opp_turn = evaluate_board(board, ai_player=2, current_turn=1, size=15, win_length=5, block_ends=False)
    # Khi đang tới lượt AI (2) -> AI còn chặn được ở (7, 9) nên điểm đỡ xấu hơn hẳn
    score_ai_turn = evaluate_board(board, ai_player=2, current_turn=2, size=15, win_length=5, block_ends=False)
    assert score_opp_turn < score_ai_turn, f"Expected {score_opp_turn} < {score_ai_turn}"


def test_block_both_ends_rule():
    # OXXXXXO khi block_ends=True không được tính là thắng
    board = {(7, 4): 2, (7, 5): 1, (7, 6): 1, (7, 7): 1, (7, 8): 1, (7, 9): 1, (7, 10): 2}
    info_block = analyze_player(board, player=1, size=15, win_length=5, block_ends=True)
    info_free = analyze_player(board, player=1, size=15, win_length=5, block_ends=False)
    assert info_block["has_win"] is False
    assert info_free["has_win"] is True


def test_ai_speed_and_validity():
    board = {(7, 7): 1, (7, 8): 2, (8, 7): 1, (6, 8): 2, (6, 6): 1}
    ai = AIPlayer(ai_player=2, difficulty="hard")
    t0 = time.monotonic()
    move = ai.choose_move(board, size=15, win_length=5, block_ends=False, infinite=False)
    elapsed = time.monotonic() - t0
    assert move is not None
    assert 0 <= move[0] < 15 and 0 <= move[1] < 15
    assert move not in board
    assert elapsed < 1.5, f"AI took too long: {elapsed:.2f}s"

    # Infinite empty board -> đánh giữa khung nhìn (45, 45)
    assert ai.choose_move({}, size=100, win_length=5, block_ends=False, infinite=True) == (45, 45)


if __name__ == "__main__":
    test_immediate_win_and_block_oo_oo()
    test_no_score_explosion_oo_ooo_vs_oo_oo()
    test_gapped_three_oo_o()
    test_corner_dead_line_zero_score()
    test_turn_sensitivity()
    test_block_both_ends_rule()
    test_ai_speed_and_validity()
    print("All 7 AI test suites passed!")
