import math
import random
import pygame

from config import BLUE, GREEN, RED
from src.ui.buttons import Button
from src.ui.theme import (
    GOLD,
    GOLD_DARK,
    GOLD_LIGHT,
    O_COLOR,
    OUTLINE_DARK,
    PANEL_BG,
    PANEL_BORDER,
    PANEL_WELL,
    TEXT_SOFT,
    TEXT_WHITE,
    X_COLOR,
    draw_pixel_badge,
    draw_pixel_panel,
    draw_pixel_piece,
    render_pixel_text,
)


def _draw_pixel_crown(surface, center, size=44):
    """Draw a chunky pixel-art golden trophy/crown centered at `center`."""
    grid = [
        "##....##....##",
        "###..####..###",
        "##############",
        "##############",
        ".############.",
        ".############.",
        "..##########..",
    ]
    rows = len(grid)
    cols = len(grid[0])
    px = max(2, size // cols)
    ox = center[0] - (cols * px) // 2
    oy = center[1] - (rows * px) // 2

    for r, row in enumerate(grid):
        for c, ch in enumerate(row):
            if ch == "#":
                pygame.draw.rect(surface, OUTLINE_DARK, (ox + c * px - 1, oy + r * px + 2, px + 2, px + 2))
    for r, row in enumerate(grid):
        for c, ch in enumerate(row):
            if ch == "#":
                if r <= 1:
                    col = GOLD_LIGHT
                elif r >= 5:
                    col = GOLD_DARK
                else:
                    col = GOLD
                pygame.draw.rect(surface, col, (ox + c * px, oy + r * px, px, px))
    # Little ruby & cyan jewel pixels on crown band
    pygame.draw.rect(surface, X_COLOR, (ox + 6 * px, oy + 3 * px, px * 2, px))
    pygame.draw.rect(surface, O_COLOR, (ox + 2 * px, oy + 3 * px, px, px))
    pygame.draw.rect(surface, O_COLOR, (ox + 11 * px, oy + 3 * px, px, px))


class GameOverDialog:
    """Hộp thoại kết thúc trận: hiển thị người thắng hoặc hòa, số nước đi và nút chọn."""

    def __init__(self, screen_size, winner=None, moves=0, sound=None, is_draw=False, winner_player=None):
        sw, sh = screen_size
        self.width = min(540, sw - 40)
        self.height = 316
        self.padding_x = 30

        self.rect = pygame.Rect((sw - self.width) // 2, (sh - self.height) // 2, self.width, self.height)
        self.info_rect = pygame.Rect(
            self.rect.left + self.padding_x,
            self.rect.top + 88,
            self.width - 2 * self.padding_x,
            116,
        )

        self.overlay = pygame.Surface((sw, sh), pygame.SRCALPHA)
        self.overlay.fill((8, 12, 32, 180))

        self.is_draw = is_draw or winner is None
        self.winner = None if self.is_draw else winner
        self.winner_player = winner_player  # 1 | 2 | None
        self.moves = moves
        self.winner_text = (
            "DRAW MATCH"
            if self.is_draw
            else self._format_winner_text(self.winner, self.info_rect.width - 36)
        )
        self.moves_text = f"TOTAL MOVES: {moves}"
        self.result = None  # None | "replay" | "menu" | "exit"

        gap = 14
        btn_w = (self.width - 2 * self.padding_x - 2 * gap) // 3
        btn_h = 48
        btn_y = self.rect.bottom - 76
        start_x = self.rect.centerx - (3 * btn_w + 2 * gap) // 2

        self.replay_btn = Button("REPLAY", btn_w, btn_h, (start_x, btn_y), GREEN, size_text=21, sound=sound)
        self.menu_btn = Button("MENU", btn_w, btn_h, (start_x + btn_w + gap, btn_y), BLUE, size_text=21, sound=sound)
        self.exit_btn = Button("EXIT", btn_w, btn_h, (start_x + 2 * (btn_w + gap), btn_y), RED, size_text=21, sound=sound)
        self._buttons = (
            (self.replay_btn, "replay"),
            (self.menu_btn, "menu"),
            (self.exit_btn, "exit"),
        )

        self._confetti = []
        if not self.is_draw:
            rng = random.Random(99)
            cols = (GOLD, X_COLOR, O_COLOR, GREEN)
            for _ in range(28):
                self._confetti.append([
                    rng.uniform(self.rect.left - 40, self.rect.right + 40),
                    rng.uniform(self.rect.top - 80, self.rect.bottom),
                    rng.uniform(-20, 20),
                    rng.uniform(30, 65),
                    rng.choice((4, 5, 6)),
                    rng.choice(cols),
                ])
        self._last_tick = pygame.time.get_ticks()

    @staticmethod
    def _format_winner_text(winner, max_width):
        prefix = "WINNER: "
        name = str(winner)
        if render_pixel_text(prefix + name, 18, TEXT_WHITE, role="ui", shadow_color=None).get_width() <= max_width:
            return prefix + name
        while name:
            cand = f"{prefix}{name}.."
            if render_pixel_text(cand, 18, TEXT_WHITE, role="ui", shadow_color=None).get_width() <= max_width:
                return cand
            name = name[:-1]
        return f"{prefix}.."

    def handle_event(self, event):
        for button, action in self._buttons:
            if button.is_click(event):
                self.result = action
                break

    def draw(self, screen):
        now = pygame.time.get_ticks()
        dt = min(0.1, (now - self._last_tick) / 1000.0)
        self._last_tick = now

        screen.blit(self.overlay, (0, 0))

        # Pixel confetti floating behind/around modal on win
        if self._confetti:
            sh = screen.get_height()
            for c in self._confetti:
                c[0] += c[2] * dt
                c[1] += c[3] * dt
                if c[1] > sh + 12:
                    c[1] = -12
                pygame.draw.rect(screen, c[5], (round(c[0]), round(c[1]), c[4], c[4]))

        draw_pixel_panel(screen, self.rect, bg=PANEL_BG, border=GOLD if not self.is_draw else PANEL_BORDER, shadow_offset=8, radius=16)

        header_rect = pygame.Rect(self.rect.centerx - 170, self.rect.top - 24, 340, 50)
        draw_pixel_badge(screen, header_rect, bg=(42, 66, 158), border=GOLD, radius=12)
        title_text = "DRAW!" if self.is_draw else "VICTORY!"
        title_surf = render_pixel_text(title_text, 22, GOLD, role="title", shadow_color=OUTLINE_DARK, shadow_offset=(0, 3))
        screen.blit(title_surf, title_surf.get_rect(center=header_rect.center))

        # Crown / Draw emblem above info box
        emblem_y = self.rect.top + 56
        if not self.is_draw:
            _draw_pixel_crown(screen, (self.rect.centerx, emblem_y), size=44)
        else:
            draw_pixel_piece(screen, pygame.Rect(self.rect.centerx - 36, emblem_y - 14, 28, 28), 1, show_tile=True)
            draw_pixel_piece(screen, pygame.Rect(self.rect.centerx + 8, emblem_y - 14, 28, 28), 2, show_tile=True)

        # Info well
        pygame.draw.rect(screen, OUTLINE_DARK, self.info_rect.inflate(2, 2), border_radius=12)
        pygame.draw.rect(screen, PANEL_WELL, self.info_rect, border_radius=12)
        pygame.draw.rect(screen, PANEL_BORDER, self.info_rect, width=2, border_radius=12)

        winner_surf = render_pixel_text(self.winner_text, 18, TEXT_WHITE, role="ui", shadow_color=OUTLINE_DARK, shadow_offset=(0, 2))
        if self.winner_player in (1, 2) and not self.is_draw:
            piece_sz = 28
            total_w = piece_sz + 10 + winner_surf.get_width()
            sx = self.info_rect.centerx - total_w // 2
            wy = self.info_rect.top + 38
            draw_pixel_piece(screen, pygame.Rect(sx, wy - piece_sz // 2, piece_sz, piece_sz), self.winner_player, show_tile=True)
            screen.blit(winner_surf, winner_surf.get_rect(midleft=(sx + piece_sz + 10, wy)))
        else:
            screen.blit(winner_surf, winner_surf.get_rect(center=(self.info_rect.centerx, self.info_rect.top + 38)))

        # Moves badge
        moves_pill = pygame.Rect(self.info_rect.centerx - 110, self.info_rect.top + 66, 220, 32)
        draw_pixel_badge(screen, moves_pill, bg=(26, 36, 86), border=PANEL_BORDER, radius=8)
        moves_surf = render_pixel_text(self.moves_text, 13, TEXT_SOFT, role="ui", shadow_color=OUTLINE_DARK, shadow_offset=(0, 1))
        screen.blit(moves_surf, moves_surf.get_rect(center=moves_pill.center))

        for button, _ in self._buttons:
            button.draw(screen)
