import pygame

from config import BLUE, WHITE, YELLOW, DARK, GRAY, RED, GREEN
from src.ui.buttons import Button, ToggleSwitch
from src.ui.font_manager import get_font, get_compatible_font
from src.ui.panel import draw_pixel_panel, PANEL_BG, PANEL_BORDER


class PauseMenu:
    """Hộp thoại tạm dừng trận đấu, cho phép Resume, bật/tắt âm thanh nhanh hoặc thoát về Menu."""

    def __init__(self, screen_size, sound_on=True, music_on=True, sound=None, on_audio_change=None):
        sw, sh = screen_size
        self.width = 500
        self.height = 350
        self.padding_x = 32
        self.on_audio_change = on_audio_change

        self.rect = pygame.Rect(
            (sw - self.width) // 2,
            (sh - self.height) // 2,
            self.width,
            self.height,
        )
        self.shadow_rect = self.rect.move(0, 6)

        self.overlay = pygame.Surface((sw, sh), pygame.SRCALPHA)
        self.overlay.fill((0, 0, 0, 150))

        self.title_font = get_font(22, role="title")
        self.label_font = get_font(16, role="ui")

        self.result = None  # None | "resume" | "menu" | "exit"

        switch_x = self.rect.right - 132
        self.sound_switch = ToggleSwitch((switch_x, self.rect.top + 108), is_on=sound_on, sound=sound)
        self.music_switch = ToggleSwitch((switch_x, self.rect.top + 174), is_on=music_on, sound=sound)

        gap = 16
        btn_w = (self.width - 2 * self.padding_x - 2 * gap) // 3
        btn_h = 48
        btn_y = self.rect.bottom - 78
        start_x = self.rect.centerx - (3 * btn_w + 2 * gap) // 2

        self.resume_btn = Button(
            "RESUME",
            btn_w,
            btn_h,
            (start_x, btn_y),
            GREEN,
            font="TimesNewRoman",
            size_text=22,
            sound=sound,
        )
        self.menu_btn = Button(
            "MENU",
            btn_w,
            btn_h,
            (start_x + btn_w + gap, btn_y),
            BLUE,
            font="TimesNewRoman",
            size_text=22,
            sound=sound,
        )
        self.exit_btn = Button(
            "EXIT",
            btn_w,
            btn_h,
            (start_x + 2 * (btn_w + gap), btn_y),
            RED,
            font="TimesNewRoman",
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
        elif self.menu_btn.is_click(event):
            self.result = "menu"
        elif self.exit_btn.is_click(event):
            self.result = "exit"

    def draw(self, screen):
        screen.blit(self.overlay, (0, 0))

        draw_pixel_panel(screen, self.rect, bg=PANEL_BG, border=PANEL_BORDER, shadow_offset=8, radius=16)

        title_surf = self.title_font.render("PAUSED", True, YELLOW)
        screen.blit(title_surf, title_surf.get_rect(center=(self.rect.centerx, self.rect.top + 48)))

        sfx_lbl = self.label_font.render("Sound Effects", True, WHITE)
        screen.blit(sfx_lbl, sfx_lbl.get_rect(midleft=(self.rect.left + 36, self.rect.top + 130)))

        bgm_lbl = self.label_font.render("Background Music", True, WHITE)
        screen.blit(bgm_lbl, bgm_lbl.get_rect(midleft=(self.rect.left + 36, self.rect.top + 196)))

        self.sound_switch.draw(screen)
        self.music_switch.draw(screen)
        self.resume_btn.draw(screen)
        self.menu_btn.draw(screen)
        self.exit_btn.draw(screen)
