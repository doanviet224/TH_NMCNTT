import pygame

from config import WHITE, YELLOW, DARK, GRAY, RED, BLUE
from src.ui.buttons import Button
from src.ui.theme import (
    GOLD,
    OUTLINE_DARK,
    PANEL_BG,
    PANEL_BORDER,
    PANEL_WELL,
    TEXT_SOFT,
    TEXT_WHITE,
    draw_pixel_badge,
    draw_pixel_panel,
    get_compatible_font,
    render_pixel_text,
)


class ConfirmDialog:
    """Modal confirmation dialog rendered centered over the current screen."""

    def __init__(
        self,
        screen_size,
        title,
        message,
        confirm_text="Confirm",
        cancel_text="Cancel",
        confirm_color=RED,
        cancel_color=BLUE,
        sound=None,
    ):
        sw, sh = screen_size
        self.width = 470
        self.padding_x = 34

        self.title = title
        self.msg_font = get_compatible_font(message, 15, role="ui_reg")
        self.lines = self._wrap_text(message, self.msg_font, self.width - 2 * self.padding_x)

        line_height = self.msg_font.get_linesize() + 4
        content_height = len(self.lines) * line_height
        self.height = max(250, 175 + content_height)

        self.rect = pygame.Rect(
            (sw - self.width) // 2,
            (sh - self.height) // 2,
            self.width,
            self.height,
        )

        self.overlay = pygame.Surface((sw, sh), pygame.SRCALPHA)
        self.overlay.fill((8, 12, 32, 175))

        self.result = None  # None: pending, True: confirmed, False: cancelled

        btn_w, btn_h = 156, 48
        btn_y = self.rect.bottom - 74
        gap = 24
        left_x = self.rect.centerx - btn_w - gap // 2
        right_x = self.rect.centerx + gap // 2

        self.confirm_btn = Button(
            confirm_text.upper(),
            btn_w,
            btn_h,
            (left_x, btn_y),
            confirm_color,
            size_text=24,
            sound=sound,
        )
        self.cancel_btn = Button(
            cancel_text.upper(),
            btn_w,
            btn_h,
            (right_x, btn_y),
            cancel_color,
            size_text=24,
            sound=sound,
        )

    @staticmethod
    def _wrap_text(text, font, max_width):
        wrapped = []
        for paragraph in text.splitlines() or [""]:
            words = paragraph.split(" ")
            current = ""
            for word in words:
                candidate = f"{current} {word}".strip() if current else word
                if font.size(candidate)[0] <= max_width:
                    current = candidate
                else:
                    if current:
                        wrapped.append(current)
                    current = word
            wrapped.append(current)
        return wrapped

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self.result = False
            return
        if self.confirm_btn.is_click(event):
            self.result = True
        elif self.cancel_btn.is_click(event):
            self.result = False

    def draw(self, screen):
        screen.blit(self.overlay, (0, 0))

        draw_pixel_panel(screen, self.rect, bg=PANEL_BG, border=PANEL_BORDER, shadow_offset=8, radius=16)

        # Header ribbon
        header_rect = pygame.Rect(self.rect.centerx - 165, self.rect.top - 22, 330, 46)
        draw_pixel_badge(screen, header_rect, bg=(42, 66, 158), border=GOLD, radius=12)
        title_surf = render_pixel_text(
            self.title.upper(),
            17,
            GOLD,
            role="title",
            shadow_color=OUTLINE_DARK,
            shadow_offset=(0, 3),
        )
        screen.blit(title_surf, title_surf.get_rect(center=header_rect.center))

        # Recessed message well
        msg_well = pygame.Rect(
            self.rect.left + 24,
            self.rect.top + 44,
            self.rect.width - 48,
            self.rect.height - 140,
        )
        pygame.draw.rect(screen, PANEL_WELL, msg_well, border_radius=12)
        pygame.draw.rect(screen, (52, 68, 140), msg_well, width=2, border_radius=12)

        line_height = self.msg_font.get_linesize() + 4
        total_h = len(self.lines) * line_height
        start_y = msg_well.centery - total_h // 2
        for idx, line in enumerate(self.lines):
            msg_surf = render_pixel_text(
                line,
                15,
                TEXT_SOFT,
                role="ui_reg",
                shadow_color=OUTLINE_DARK,
                shadow_offset=(0, 1),
            )
            screen.blit(
                msg_surf,
                msg_surf.get_rect(midtop=(self.rect.centerx, start_y + idx * line_height)),
            )

        self.confirm_btn.draw(screen)
        self.cancel_btn.draw(screen)


class ExitMatchDialog(ConfirmDialog):
    """Confirmation dialog shown before returning to the menu from an active match."""

    def __init__(self, screen_size, sound=None):
        super().__init__(
            screen_size=screen_size,
            title="Exit Match?",
            message="Are you sure you want to leave the current match and return to the menu?",
            confirm_text="Exit",
            cancel_text="Cancel",
            confirm_color=RED,
            cancel_color=GRAY,
            sound=sound,
        )


class ExitGameDialog(ConfirmDialog):
    """Confirmation dialog shown when closing the game window."""

    def __init__(self, screen_size, sound=None):
        super().__init__(
            screen_size=screen_size,
            title="Exit Game?",
            message="Are you sure you want to close the game?",
            confirm_text="Exit",
            cancel_text="Cancel",
            confirm_color=RED,
            cancel_color=GRAY,
            sound=sound,
        )
