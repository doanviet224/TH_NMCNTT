import pygame

from config import BLUE, DARK, GRAY, GREEN, RED, TEXT_COLOR, WHITE, YELLOW
from src.ui.buttons import Button
from src.ui.font_manager import get_font, get_compatible_font
from src.ui.panel import draw_pixel_panel, PANEL_BG, PANEL_BORDER, GOLD


class GameOverDialog:
    """Hộp thoại kết thúc trận: hiển thị người thắng hoặc hòa, số nước đi và nút chọn."""

    def __init__(self, screen_size, winner=None, moves=0, sound=None, is_draw=False):
        sw, sh = screen_size
        self.width = min(520, sw - 40)
        self.height = 280
        self.padding_x = 32

        self.rect = pygame.Rect((sw - self.width) // 2, (sh - self.height) // 2, self.width, self.height)
        self.shadow_rect = self.rect.move(0, 6)
        self.info_rect = pygame.Rect(self.rect.left + self.padding_x, self.rect.top + 86,
                                     self.width - 2 * self.padding_x, 92)

        self.overlay = pygame.Surface((sw, sh), pygame.SRCALPHA)
        self.overlay.fill((0, 0, 0, 150))

        self.is_draw = is_draw or winner is None
        self.winner = None if self.is_draw else winner
        self.moves = moves

        self.title_font = get_font(22, role="title")
        winner_probe = "Result: Draw" if self.is_draw else f"Winner: {self.winner}"
        self.info_font = get_compatible_font(winner_probe, 17, role="ui")
        self.moves_font = get_font(15, role="ui_reg")
        self.winner_text = "Result: Draw" if self.is_draw else self._format_winner_text(
            self.winner, self.info_font, self.info_rect.width - 24
        )
        self.moves_text = f"Moves: {moves}"
        self.result = None  # None | "replay" | "menu" | "exit" | "close"

        self.close_btn = Button(
            "X",
            34,
            34,
            (self.rect.right - 46, self.rect.top + 12),
            GRAY,
            font="TimesNewRoman",
            size_text=20,
            border_radius=10,
            elevate=3,
            sound=sound,
        )

        gap = 16
        btn_w = (self.width - 2 * self.padding_x - 2 * gap) // 3
        btn_h = 48
        btn_y = self.rect.bottom - 76
        start_x = self.rect.centerx - (3 * btn_w + 2 * gap) // 2

        self.replay_btn = Button("Replay", btn_w, btn_h, (start_x, btn_y), GREEN,
                                 font="TimesNewRoman", size_text=22, sound=sound)
        self.menu_btn = Button("Main menu", btn_w, btn_h, (start_x + btn_w + gap, btn_y), BLUE,
                               font="TimesNewRoman", size_text=22, sound=sound)
        self.exit_btn = Button("Exit game", btn_w, btn_h, (start_x + 2 * (btn_w + gap), btn_y), RED,
                               font="TimesNewRoman", size_text=22, sound=sound)
        self._buttons = (
            (self.close_btn, "close"),
            (self.replay_btn, "replay"),
            (self.menu_btn, "menu"),
            (self.exit_btn, "exit"),
        )

    @staticmethod
    def _format_winner_text(winner, font, max_width):
        prefix = "Winner: "
        name = str(winner)
        if font.size(prefix + name)[0] <= max_width:
            return prefix + name
        while name and font.size(f"{prefix}{name}...")[0] > max_width:
            name = name[:-1]
        return f"{prefix}{name}..."

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self.result = "close"
            return
        for button, action in self._buttons:
            if button.is_click(event):
                self.result = action
                break

    def draw(self, screen):
        screen.blit(self.overlay, (0, 0))
        draw_pixel_panel(
            screen,
            self.rect,
            bg=PANEL_BG,
            border=GOLD if not self.is_draw else PANEL_BORDER,
            shadow_offset=8,
            radius=16,
        )

        title_surf = self.title_font.render("GAME OVER", True, YELLOW)
        screen.blit(title_surf, title_surf.get_rect(center=(self.rect.centerx, self.rect.top + 48)))

        pygame.draw.rect(screen, (22, 26, 78), self.info_rect, border_radius=12)
        pygame.draw.rect(screen, GRAY, self.info_rect, width=1, border_radius=12)

        winner_surf = self.info_font.render(self.winner_text, True, WHITE)
        screen.blit(winner_surf, winner_surf.get_rect(center=(self.info_rect.centerx, self.info_rect.top + 30)))

        moves_surf = self.moves_font.render(self.moves_text, True, TEXT_COLOR)
        screen.blit(moves_surf, moves_surf.get_rect(center=(self.info_rect.centerx, self.info_rect.top + 66)))

        for button, _ in self._buttons:
            button.draw(screen)