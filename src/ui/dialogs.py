import pygame

from config import WHITE, YELLOW, DARK, GRAY, RED, BLUE
from src.ui.buttons import Button
from src.ui.font_manager import get_font, get_compatible_font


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
        self.width = 460
        self.padding_x = 32

        self.title_font = get_font(20, role="ui")
        self.msg_font = get_compatible_font(message, 15, role="ui_reg")

        self.title = title
        self.lines = self._wrap_text(message, self.msg_font, self.width - 2 * self.padding_x)

        line_height = self.msg_font.get_linesize()
        content_height = len(self.lines) * line_height
        self.height = max(230, 160 + content_height)

        self.rect = pygame.Rect(
            (sw - self.width) // 2,
            (sh - self.height) // 2,
            self.width,
            self.height,
        )
        self.shadow_rect = self.rect.move(0, 6)

        self.overlay = pygame.Surface((sw, sh), pygame.SRCALPHA)
        self.overlay.fill((0, 0, 0, 150))

        self.result = None  # None: pending, True: confirmed, False: cancelled

        btn_w, btn_h = 150, 48
        btn_y = self.rect.bottom - 72
        gap = 24
        left_x = self.rect.centerx - btn_w - gap // 2
        right_x = self.rect.centerx + gap // 2

        self.confirm_btn = Button(
            confirm_text,
            btn_w,
            btn_h,
            (left_x, btn_y),
            confirm_color,
            font="TimesNewRoman",
            size_text=24,
            sound=sound,
        )
        self.cancel_btn = Button(
            cancel_text,
            btn_w,
            btn_h,
            (right_x, btn_y),
            cancel_color,
            font="TimesNewRoman",
            size_text=24,
            sound=sound,
        )

    @staticmethod
    def _wrap_text(text, font, max_width):
        """Split text into lines that fit within max_width pixels."""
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
        """Process input events for the dialog and update self.result."""
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self.result = False
            return
        if self.confirm_btn.is_click(event):
            self.result = True
        elif self.cancel_btn.is_click(event):
            self.result = False

    def draw(self, screen):
        """Draw dimmed backdrop, dialog panel, text, and action buttons."""
        screen.blit(self.overlay, (0, 0))

        pygame.draw.rect(screen, (15, 18, 50), self.shadow_rect, border_radius=16)
        pygame.draw.rect(screen, DARK, self.rect, border_radius=16)
        pygame.draw.rect(screen, GRAY, self.rect, width=2, border_radius=16)

        title_surf = self.title_font.render(self.title, True, YELLOW)
        screen.blit(title_surf, title_surf.get_rect(center=(self.rect.centerx, self.rect.top + 44)))

        line_height = self.msg_font.get_linesize()
        start_y = self.rect.top + 88
        for idx, line in enumerate(self.lines):
            msg_surf = self.msg_font.render(line, True, WHITE)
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
