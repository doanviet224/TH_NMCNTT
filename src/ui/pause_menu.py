import pygame

from config import GREEN, RED
from src.ui.buttons import Button, ToggleSwitch
from src.ui.theme import (
    GOLD,
    OUTLINE_DARK,
    PANEL_BG,
    PANEL_BORDER,
    PANEL_WELL,
    TEXT_WHITE,
    draw_pixel_badge,
    draw_pixel_panel,
    render_pixel_text,
)


class PauseMenu:
    """Hộp thoại tạm dừng trận đấu, cho phép Resume, bật/tắt âm thanh nhanh hoặc thoát về Menu."""

    def __init__(self, screen_size, sound_on=True, music_on=True, sound=None, on_audio_change=None):
        sw, sh = screen_size
        self.width = 460
        self.height = 350
        self.on_audio_change = on_audio_change

        self.rect = pygame.Rect(
            (sw - self.width) // 2,
            (sh - self.height) // 2,
            self.width,
            self.height,
        )

        self.overlay = pygame.Surface((sw, sh), pygame.SRCALPHA)
        self.overlay.fill((8, 12, 32, 175))

        self.result = None  # None | "resume" | "exit"

        switch_x = self.rect.right - 134
        self.sound_switch = ToggleSwitch((switch_x, self.rect.top + 96), is_on=sound_on, sound=sound)
        self.music_switch = ToggleSwitch((switch_x, self.rect.top + 168), is_on=music_on, sound=sound)

        btn_w, btn_h = 172, 50
        btn_y = self.rect.bottom - 78
        gap = 22
        left_x = self.rect.centerx - btn_w - gap // 2
        right_x = self.rect.centerx + gap // 2

        self.resume_btn = Button(
            "RESUME",
            btn_w,
            btn_h,
            (left_x, btn_y),
            GREEN,
            size_text=24,
            sound=sound,
        )
        self.exit_btn = Button(
            "EXIT MATCH",
            btn_w,
            btn_h,
            (right_x, btn_y),
            RED,
            size_text=22,
            sound=sound,
        )

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN and event.key in (pygame.K_ESCAPE, pygame.K_p):
            self.result = "resume"
            return

        if self.sound_switch.is_click(event):
            if self.on_audio_change is not None:
                self.on_audio_change("sound_on", self.sound_switch.is_on)
            return

        if self.music_switch.is_click(event):
            if self.on_audio_change is not None:
                self.on_audio_change("music_on", self.music_switch.is_on)
            return

        if self.resume_btn.is_click(event):
            self.result = "resume"
        elif self.exit_btn.is_click(event):
            self.result = "exit"

    def draw(self, screen):
        screen.blit(self.overlay, (0, 0))

        draw_pixel_panel(screen, self.rect, bg=PANEL_BG, border=PANEL_BORDER, shadow_offset=8, radius=16)

        header_rect = pygame.Rect(self.rect.centerx - 140, self.rect.top - 24, 280, 48)
        draw_pixel_badge(screen, header_rect, bg=(42, 66, 158), border=GOLD, radius=12)
        title_surf = render_pixel_text("PAUSED", 20, GOLD, role="title", shadow_color=OUTLINE_DARK, shadow_offset=(0, 3))
        screen.blit(title_surf, title_surf.get_rect(center=header_rect.center))

        # Recessed audio toggle rows
        for idx, (label, row_y) in enumerate((("Sound Effects", self.rect.top + 118), ("Background Music", self.rect.top + 190))):
            row_rect = pygame.Rect(self.rect.left + 26, row_y - 28, self.rect.width - 52, 56)
            pygame.draw.rect(screen, PANEL_WELL, row_rect, border_radius=10)
            pygame.draw.rect(screen, (52, 68, 140), row_rect, width=1, border_radius=10)
            lbl = render_pixel_text(label, 16, TEXT_WHITE, role="ui", shadow_color=OUTLINE_DARK, shadow_offset=(0, 2))
            screen.blit(lbl, lbl.get_rect(midleft=(row_rect.left + 16, row_y)))

        self.sound_switch.draw(screen)
        self.music_switch.draw(screen)
        self.resume_btn.draw(screen)
        self.exit_btn.draw(screen)
