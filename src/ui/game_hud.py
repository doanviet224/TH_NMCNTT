from src.ui.player_panel import PlayerPanel


def _format_mode_label(config):
    mode = str(config.get("mode", "classic")).upper()
    win = config.get("win", 5)
    if config.get("infinite"):
        return f"INFINITE • WIN {win}"
    size = config.get("size", 15)
    if mode == "TICTACTOE":
        return f"TIC TAC TOE {size}x{size}"
    if mode == "CLASSIC":
        return f"CLASSIC {size}x{size}"
    return f"{size}x{size} • WIN {win}"


class GameHUD:
    def __init__(self, config, board_left, screen_height, scores=None):
        self.player_panel = PlayerPanel(
            name1=config.get("name1", "Player 1"),
            name2=config.get("name2", "Player 2"),
            board_left=board_left,
            screen_height=screen_height,
            turn_time=config.get("turn_time", 10.0),
            scores=scores,
            mode_label=_format_mode_label(config),
        )

    def set_scores(self, scores):
        self.player_panel.set_scores(scores)

    def set_move_count(self, count):
        self.player_panel.set_move_count(count)

    def set_undo_redo_enabled(self, can_undo, can_redo):
        self.player_panel.undo_button.set_enabled(can_undo)
        self.player_panel.redo_button.set_enabled(can_redo)

    def handle_event(self, event):
        if self.player_panel.undo_button.handle_event(event):
            return "undo"
        if self.player_panel.redo_button.handle_event(event):
            return "redo"
        return None

    def draw(self, screen, turn_info=None):
        self.player_panel.draw(screen, turn_info)
