import random

from src.ai.heuristic import score_move
from src.ai.minimax import find_best_move
from src.ai.move_generator import get_candidates, get_center_cell


class AIPlayer:
    """Lớp giao tiếp duy nhất giữa Game và thuật toán AI."""

    def __init__(self, ai_player=2, difficulty="hard"):
        self.ai_player = ai_player
        self.difficulty = difficulty

    def choose_move(self, board, size, win_length=5, block_ends=False, infinite=False):
        if not board:
            return get_center_cell(size, infinite=infinite)

        if self.difficulty == "easy":
            candidates = get_candidates(
                board, size, win_length=win_length, radius=1, infinite=infinite, filter_dead=True, player=self.ai_player
            )
            return random.choice(candidates) if candidates else None

        if self.difficulty == "medium":
            candidates = get_candidates(
                board, size, win_length=win_length, radius=2, infinite=infinite, filter_dead=True, player=self.ai_player
            )
            if not candidates:
                return None
            return max(
                candidates,
                key=lambda pos: score_move(board, pos[0], pos[1], self.ai_player, size, win_length, block_ends),
            )

        # Hard: Minimax + Alpha-Beta
        if size <= 3:
            depth = 6
            max_candidates = None
        else:
            depth = 2
            max_candidates = 12

        return find_best_move(
            board,
            self.ai_player,
            size,
            win_length=win_length,
            block_ends=block_ends,
            infinite=infinite,
            depth=depth,
            max_candidates=max_candidates,
            time_limit=0.8,
        )
