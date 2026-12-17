from src.ui.player_panel import PlayerPanel


class GameHUD:
    def __init__(self, config, board_left, screen_height, scores=None):
        self.player_panel = PlayerPanel(
            name1=config.get("name1", "Player 1"),
            name2=config.get("name2", "Player 2"),
            board_left=board_left,
            screen_height=screen_height,
            turn_time=config.get("turn_time", 10.0),
            scores=scores,
        )

    def set_scores(self, scores):
        self.player_panel.set_scores(scores)

    def handle_event(self, event):
        if self.player_panel.undo_button.handle_event(event):
            return "undo"
        if self.player_panel.redo_button.handle_event(event):
            return "redo"
        return None

    def draw(self, screen, turn_info=None):
        self.player_panel.draw(screen, turn_info)
