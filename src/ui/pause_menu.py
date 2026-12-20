import pygame

from config import WHITE, YELLOW, DARK, GRAY, RED, GREEN
from src.ui.buttons import Button, ToggleSwitch
from src.ui.font_manager import get_font, get_compatible_font


class PauseMenu:
    """Hộp thoại tạm dừng trận đấu, cho phép Resume, bật/tắt âm thanh nhanh hoặc thoát về Menu."""

    def __init__(self, screen_size, sound_on=True, music_on=True, sound=None, on_audio_change=None):
        sw, sh = screen_size
        self.width = 440
        self.height = 350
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

        self.result = None  # None | "resume" | "exit"

        switch_x = self.rect.right - 132
        self.sound_switch = ToggleSwitch((switch_x, self.rect.top + 108), is_on=sound_on, sound=sound)
        self.music_switch = ToggleSwitch((switch_x, self.rect.top + 174), is_on=music_on, sound=sound)

        btn_w, btn_h = 165, 50
        btn_y = self.rect.bottom - 78
        gap = 24
        left_x = self.rect.centerx - btn_w - gap // 2
        right_x = self.rect.centerx + gap // 2

        self.resume_btn = Button(
            "RESUME",
            btn_w,
            btn_h,
            (left_x, btn_y),
            GREEN,
            font="TimesNewRoman",
            size_text=24,
            sound=sound,
        )
        self.exit_btn = Button(
            "EXIT MATCH",
            btn_w,
            btn_h,
            (right_x, btn_y),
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
        elif self.exit_btn.is_click(event):
            self.result = "exit"

    def draw(self, screen):
        screen.blit(self.overlay, (0, 0))

        pygame.draw.rect(screen, (15, 18, 50), self.shadow_rect, border_radius=16)
        pygame.draw.rect(screen, DARK, self.rect, border_radius=16)
        pygame.draw.rect(screen, GRAY, self.rect, width=2, border_radius=16)

        title_surf = self.title_font.render("PAUSED", True, YELLOW)
        screen.blit(title_surf, title_surf.get_rect(center=(self.rect.centerx, self.rect.top + 48)))

        sfx_lbl = self.label_font.render("Sound Effects", True, WHITE)
        screen.blit(sfx_lbl, sfx_lbl.get_rect(midleft=(self.rect.left + 36, self.rect.top + 130)))

        bgm_lbl = self.label_font.render("Background Music", True, WHITE)
        screen.blit(bgm_lbl, bgm_lbl.get_rect(midleft=(self.rect.left + 36, self.rect.top + 196)))

        self.sound_switch.draw(screen)
        self.music_switch.draw(screen)
        self.resume_btn.draw(screen)
        self.exit_btn.draw(screen)
