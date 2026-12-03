from src.ui.player_panel import PlayerPanel


class GameHUD:
    def __init__(self, config, board_left, screen_height):
        self.player_panel = PlayerPanel(
            name1=config.get("name1", "Player 1"),
            name2=config.get("name2", "Player 2"),
            board_left=board_left,
            screen_height=screen_height
        )

    def draw(self, screen):
        self.player_panel.draw(screen)