import math
from pathlib import Path

import pygame

try:
    from .buttons import Button, ToggleSwitch, OptionButton
    from .theme import (
        BLUE,
        GOLD,
        GRAY,
        GREEN,
        ORANGE,
        OUTLINE_DARK,
        PANEL_BG,
        PANEL_BORDER,
        PANEL_DARK,
        PANEL_WELL,
        PINK,
        PURPLE,
        RED,
        TEXT_MUTED,
        TEXT_SOFT,
        TEXT_WHITE,
        X_COLOR,
        O_COLOR,
        draw_caro_background,
        draw_pixel_badge,
        draw_pixel_panel,
        draw_pixel_piece,
        get_compatible_font,
        get_font,
        render_pixel_text,
    )
except ImportError:
    from buttons import Button, ToggleSwitch, OptionButton
    from theme import (
        BLUE,
        GOLD,
        GRAY,
        GREEN,
        ORANGE,
        OUTLINE_DARK,
        PANEL_BG,
        PANEL_BORDER,
        PANEL_DARK,
        PANEL_WELL,
        PINK,
        PURPLE,
        RED,
        TEXT_MUTED,
        TEXT_SOFT,
        TEXT_WHITE,
        X_COLOR,
        O_COLOR,
        draw_caro_background,
        draw_pixel_badge,
        draw_pixel_panel,
        draw_pixel_piece,
        get_compatible_font,
        get_font,
        render_pixel_text,
    )


BG, WHITE, YELLOW = PANEL_DARK, TEXT_WHITE, GOLD

SIZE_MIN, SIZE_MAX, WIN_MIN = 4, 25, 3
TIMER_OPTIONS = (30, 60, 90, 120, None)
BACK = {
    "opponent": "start",
    "names": "opponent",
    "mode": "names",
    "custom": "mode",
    "settings": "start",
}
NAME_MAX = 50
_ROOT_DIR = Path(__file__).resolve().parents[2]
_DEFAULT_CLICK = _ROOT_DIR / "assets" / "sounds" / "click.wav"
CLICK_SOUND = str(
    _DEFAULT_CLICK
    if _DEFAULT_CLICK.is_file()
    else Path(__file__).resolve().parent / "game-start-sound-effect.mp3"
)

PAGE_TITLES = {
    "opponent": "SELECT MODE",
    "names": "PLAYER NAMES",
    "mode": "BOARD RULES",
    "custom": "CUSTOM MATCH",
    "settings": "SETTINGS",
}


class Menu:
    """Chuyển trang, lưu lựa chọn của player, đưa cấu hình cho game.py qua get_config()."""

    def __init__(
        self,
        screen,
        can_continue=False,
        sound_manager=None,
        settings=None,
        on_settings_change=None,
    ):
        self.W = screen.get_width()
        self.H = screen.get_height()
        self.exit_requested = False
        self.continue_requested = False
        self.can_continue = can_continue
        self.sound_manager = sound_manager
        self.on_settings_change = on_settings_change

        settings = settings or {}
        self.sound_on = bool(settings.get("sound_on", True))
        self.sfx_volume = float(settings.get("sfx_volume", 0.5))
        self.music_on = bool(settings.get("music_on", True))
        self.music_volume = float(settings.get("music_volume", 0.3))
        raw_turn_time = settings["turn_time"] if "turn_time" in settings else 30
        self.turn_time = raw_turn_time if raw_turn_time in TIMER_OPTIONS else 30

        self._config = None
        self._fonts = {}
        self.click_sound = (
            sound_manager.get_sound("click")
            if sound_manager is not None
            else self._load_sound(CLICK_SOUND)
        )

        self.opponent, self.size, self.win = "PVE", 10, 5
        self.infinite = self.block_ends = False
        self.first = "black"
        self.names, self.active = ["", ""], 0

        self.go("start")

    # ---------- Layout helpers ----------
    def _panel_rect(self):
        pw = min(680, self.W - 60)
        if self.page == "start":
            pw = min(380, self.W - 60)
            ph = 356
            return pygame.Rect((self.W - pw) // 2, 310, pw, ph)
        if self.page == "settings":
            ph = 470
            return pygame.Rect((self.W - pw) // 2, 130, pw, ph)
        if self.page == "custom":
            ph = 530
            return pygame.Rect((self.W - pw) // 2, 126, pw, ph)
        if self.page == "opponent":
            pw = min(540, self.W - 60)
            ph = 330
            return pygame.Rect((self.W - pw) // 2, 175, pw, ph)
        if self.page == "mode":
            pw = min(540, self.W - 60)
            ph = 400
            return pygame.Rect((self.W - pw) // 2, 160, pw, ph)
        # names
        pw = min(560, self.W - 60)
        ph = 460
        return pygame.Rect((self.W - pw) // 2, 145, pw, ph)

    # ---------- API cho game.py ----------
    def handle_event(self, event):
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            return self.back()
        if self.page == "names" and self._handle_typing(event):
            return
        for widget, action in self.items:
            if widget.is_click(event):
                action()
                break

    def update(self, dt):
        pass

    def draw(self, screen):
        self.W, self.H = screen.get_size()
        draw_caro_background(screen, mode="menu")

        panel = self._panel_rect()

        if self.page == "start":
            self._draw_hero(screen)
            draw_pixel_panel(screen, panel, bg=PANEL_BG, border=PANEL_BORDER, shadow_offset=8, radius=16)
        else:
            # Top header ribbon & main panel
            draw_pixel_panel(screen, panel, bg=PANEL_BG, border=PANEL_BORDER, shadow_offset=8, radius=16)
            header_rect = pygame.Rect(panel.centerx - 190, panel.y - 26, 380, 52)
            draw_pixel_badge(screen, header_rect, bg=(42, 66, 158), border=GOLD, radius=12)
            title_surf = render_pixel_text(
                PAGE_TITLES.get(self.page, self.page.upper()),
                20,
                GOLD,
                role="title",
                shadow_color=OUTLINE_DARK,
                shadow_offset=(0, 3),
            )
            screen.blit(title_surf, title_surf.get_rect(center=header_rect.center))

            # Draw recessed row strips for settings and custom
            if self.page in ("settings", "custom"):
                self._draw_row_strips(screen, panel)

        for text, pos, size, anchor in self._labels():
            role = "ui"
            color = TEXT_WHITE
            if size >= 28:
                color = GOLD
            elif text.startswith("Note:"):
                color = TEXT_SOFT
                role = "ui_reg"
            img = render_pixel_text(
                text,
                max(10, int(size * 0.72)),
                color,
                role=role,
                shadow_color=OUTLINE_DARK,
                shadow_offset=(0, 2),
            )
            screen.blit(img, img.get_rect(**{anchor: pos}))

        if self.page == "names":
            self._draw_names(screen)

        for widget, _ in self.items:
            widget.draw(screen)

    def _draw_hero(self, screen):
        t = pygame.time.get_ticks() / 1000.0
        bob = round(math.sin(t * 2.4) * 4)
        cx = self.W // 2

        # Decorative floating Caro jewel blocks flanking logo
        left_x_rect = pygame.Rect(cx - 246, 108 + bob, 56, 56)
        right_o_rect = pygame.Rect(cx + 190, 108 - bob, 56, 56)
        draw_pixel_piece(screen, left_x_rect, 1, show_tile=True, glow=True)
        draw_pixel_piece(screen, right_o_rect, 2, show_tile=True, glow=True)

        # Chunky 3D pixel title "K-7"
        logo_surf = render_pixel_text(
            "K-7",
            72,
            GOLD,
            role="title",
            shadow_color=(168, 92, 18),
            shadow_offset=(0, 7),
            outline=3,
        )
        screen.blit(logo_surf, logo_surf.get_rect(center=(cx, 126 + bob // 2)))

        # Subtitle badge "CARO ARCADE"
        sub_rect = pygame.Rect(cx - 148, 192, 296, 40)
        draw_pixel_badge(screen, sub_rect, bg=(42, 66, 162), border=O_COLOR, radius=10)
        sub_surf = render_pixel_text(
            "CARO PIXEL EDITION",
            14,
            TEXT_WHITE,
            role="ui",
            shadow_color=OUTLINE_DARK,
            shadow_offset=(0, 2),
        )
        screen.blit(sub_surf, sub_surf.get_rect(center=sub_rect.center))

        # Mini 5-in-a-row pixel showcase strip below subtitle
        mini_y = 250
        mini_sz = 26
        gap = 8
        total_w = 5 * mini_sz + 4 * gap
        start_x = cx - total_w // 2
        seq = (1, 2, 1, 2, 1)
        for idx, p in enumerate(seq):
            r = pygame.Rect(start_x + idx * (mini_sz + gap), mini_y, mini_sz, mini_sz)
            draw_pixel_piece(screen, r, p, show_tile=True, glow=(idx == 2))

    def _draw_row_strips(self, screen, panel):
        ys = [195, 265, 338, 408, 481] if self.page == "settings" else [195, 265, 338, 408, 483]
        for idx, cy in enumerate(ys):
            row_rect = pygame.Rect(panel.left + 24, cy - 28, panel.width - 48, 56)
            bg = PANEL_WELL if idx % 2 == 0 else (20, 28, 70)
            pygame.draw.rect(screen, bg, row_rect, border_radius=10)
            pygame.draw.rect(screen, (52, 68, 140), row_rect, width=1, border_radius=10)

    def get_config(self):
        return self._config

    def reset(self):
        self._config, self.exit_requested, self.continue_requested = None, False, False
        self.go("start")

    # ---------- Chuyển trang / lưu lựa chọn ----------
    def go(self, page):
        self.page = page
        if page == "names":
            pygame.key.start_text_input()
            self.active = 0
        else:
            pygame.key.stop_text_input()
        self._build()

    def back(self):
        if self.page == "start":
            self.exit_requested = True
        else:
            self.go(BACK[self.page])

    def set_can_continue(self, value):
        self.can_continue = value
        if self.page == "start":
            self._build()

    def request_continue(self):
        self.continue_requested = True

    def pick_opponent(self, who):
        self.opponent = who
        self.go("names")

    def finish(self, mode, size, win):
        name1, name2 = self._final_names()
        self._config = {
            "opponent": self.opponent,
            "name1": name1,
            "name2": name2,
            "mode": mode,
            "size": size,
            "win": win,
            "first": self.first,
            "infinite": self.infinite and mode == "custom",
            "block_ends": self.block_ends and mode == "custom",
            "turn_time": self.turn_time,
        }

    def change(self, key, delta):
        if key == "size":
            if self.infinite:
                return
            self.size = max(SIZE_MIN, min(SIZE_MAX, self.size + delta))
        elif key in ("sfx_volume", "music_volume"):
            cur = getattr(self, key)
            new_val = round(max(0.0, min(1.0, cur + delta * 0.1)), 2)
            setattr(self, key, new_val)
            self._notify_settings_change()
            return
        elif key == "turn_time":
            idx = TIMER_OPTIONS.index(self.turn_time) if self.turn_time in TIMER_OPTIONS else 0
            self.turn_time = TIMER_OPTIONS[(idx + delta) % len(TIMER_OPTIONS)]
            self._notify_settings_change()
            return
        else:
            self.win += delta
        self._clamp()

    def set_option(self, key, value):
        setattr(self, key, value)
        if key in ("sound_on", "music_on", "turn_time"):
            self._notify_settings_change()
        self._clamp()
        self._sync()

    def get_audio_settings(self):
        return {
            "sound_on": self.sound_on,
            "sfx_volume": self.sfx_volume,
            "music_on": self.music_on,
            "music_volume": self.music_volume,
        }

    def get_settings(self):
        settings = self.get_audio_settings()
        settings["turn_time"] = self.turn_time
        return settings

    def sync_audio_settings(self, settings):
        self.sound_on = bool(settings.get("sound_on", self.sound_on))
        self.sfx_volume = float(settings.get("sfx_volume", self.sfx_volume))
        self.music_on = bool(settings.get("music_on", self.music_on))
        self.music_volume = float(settings.get("music_volume", self.music_volume))
        if "turn_time" in settings and settings["turn_time"] in TIMER_OPTIONS:
            self.turn_time = settings["turn_time"]
        if self.page == "settings":
            self._build()

    def _notify_settings_change(self):
        settings = self.get_settings()
        if self.sound_manager is not None:
            self.sound_manager.apply_settings(settings)
        elif self.click_sound:
            self.click_sound.set_volume(self.sfx_volume if self.sound_on else 0)
        if self.on_settings_change is not None:
            self.on_settings_change(settings)

    def play_custom(self):
        self.finish("custom", None if self.infinite else self.size, self.win)

    # ---------- Nội bộ ----------
    def _clamp(self):
        self.win = max(WIN_MIN, min(self.win, SIZE_MAX if self.infinite else self.size))

    def _sync(self):
        for b in self.size_btns:
            b.disable = self.infinite
        for name, b in self.first_btns.items():
            b.selected = self.first == name

    @staticmethod
    def _load_sound(path):
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init()
            sound = pygame.mixer.Sound(path)
            sound.set_volume(0.5)
            return sound
        except (pygame.error, FileNotFoundError):
            return None

    @staticmethod
    def _draw_gray(screen, btn):
        btn.draw(screen)

    # ---------- Nhập tên ----------
    def _boxes(self):
        x = self.W // 2 - 190
        ys = [275] if self.opponent == "PVE" else [235, 345]
        return [pygame.Rect(x, y, 380, 52) for y in ys]

    def _final_names(self):
        pve = self.opponent == "PVE"
        name1 = self.names[0].strip() or ("You" if pve else "Player 1")
        name2 = "Computer" if pve else (self.names[1].strip() or "Player 2")
        return name1, name2

    def _name_error(self):
        name1, name2 = self._final_names()
        if name1.casefold() == name2.casefold():
            return "Names must be different"
        return None

    def _next(self):
        if self._name_error() is None:
            self.go("mode")

    def _handle_typing(self, event):
        boxes = self._boxes()
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for i, rect in enumerate(boxes):
                if rect.collidepoint(event.pos):
                    self.active = i
                    return True
        elif event.type == pygame.TEXTINPUT:
            text = "".join(c for c in event.text if c.isprintable())
            self.names[self.active] = (self.names[self.active] + text)[:NAME_MAX]
            return True
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_BACKSPACE:
                self.names[self.active] = self.names[self.active][:-1]
                return True
            if event.key == pygame.K_TAB:
                self.active = (self.active + 1) % len(boxes)
                return True
            if event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                if self.active < len(boxes) - 1:
                    self.active += 1
                else:
                    self._next()
                return True
        return False

    def _draw_names(self, screen):
        hints = self._final_names_hint()
        for i, rect in enumerate(self._boxes()):
            # Piece badge to the left of input box
            badge_rect = pygame.Rect(rect.x - 46, rect.y + 7, 38, 38)
            draw_pixel_piece(screen, badge_rect, i + 1, show_tile=True)

            pygame.draw.rect(screen, OUTLINE_DARK, rect.inflate(4, 4), border_radius=12)
            pygame.draw.rect(screen, PANEL_WELL, rect, border_radius=10)
            border = GOLD if i == self.active else PANEL_BORDER
            pygame.draw.rect(screen, border, rect, width=3, border_radius=10)

            text = self.names[i]
            display_str = text or hints[i]
            font = get_compatible_font(display_str, 20, role="ui")
            img = font.render(display_str, False, TEXT_WHITE if text else TEXT_MUTED)
            shown = min(img.get_width(), rect.width - 28)
            area = pygame.Rect(img.get_width() - shown, 0, shown, img.get_height())
            screen.blit(img, (rect.x + 14, rect.centery - img.get_height() // 2), area)
            if i == self.active and (pygame.time.get_ticks() // 450) % 2 == 0:
                cx = rect.x + 14 + (shown if text else 0) + 3
                pygame.draw.rect(screen, GOLD, (cx, rect.y + 12, 8, rect.height - 24))

        err = self._name_error()
        self.next_btn.disable = err is not None
        if err:
            last = self._boxes()[-1]
            img = render_pixel_text(err, 15, RED, role="ui", shadow_color=OUTLINE_DARK, shadow_offset=(0, 2))
            screen.blit(img, img.get_rect(midtop=(self.W // 2, last.bottom + 46)))

    def _final_names_hint(self):
        return ("You",) if self.opponent == "PVE" else ("Player 1", "Player 2")

    def _font(self, size):
        if size not in self._fonts:
            px_size = max(10, int(size * 0.70))
            self._fonts[size] = get_font(px_size, role="ui")
        return self._fonts[size]

    def _build(self):
        W, items, snd = self.W, [], self.click_sound
        self.size_btns, self.first_btns, self.timer_btns = [], {}, []
        panel = self._panel_rect()

        def big(y, text, color, fn, w=320, h=62, subtitle=None):
            items.append((
                Button(text, w, h, (W // 2 - w // 2, y), color, size_text=30, sound=snd, subtitle=subtitle),
                fn,
            ))

        def step(y, key, left_text="-", right_text="+"):
            minus_x = panel.right - 220
            plus_x = panel.right - 84
            minus = Button(left_text, 48, 46, (minus_x, y), ORANGE, size_text=34, sound=snd, elevate=5)
            plus = Button(right_text, 48, 46, (plus_x, y), GREEN, size_text=34, sound=snd, elevate=5)
            items.extend([(minus, lambda: self.change(key, -1)), (plus, lambda: self.change(key, 1))])
            return [minus, plus]

        def switch(y, key):
            sw = ToggleSwitch((panel.right - 134, y), is_on=getattr(self, key), sound=snd)
            items.append((sw, lambda: self.set_option(key, sw.is_on)))

        if self.page == "start":
            big(336, "NEW GAME", GREEN, lambda: self.go("opponent"), w=310, h=62)
            big(420, "CONTINUE", BLUE if self.can_continue else GRAY, self.request_continue, w=310, h=62)
            items[-1][0].disable = not self.can_continue
            big(504, "SETTINGS", PURPLE, lambda: self.go("settings"), w=310, h=62)
            big(588, "EXIT", RED, lambda: setattr(self, "exit_requested", True), w=310, h=62)

        elif self.page == "settings":
            switch(173, "sound_on")
            step(240, "sfx_volume")
            switch(316, "music_on")
            step(383, "music_volume")
            self.timer_btns = step(456, "turn_time", "<", ">")

        elif self.page == "opponent":
            big(244, "PVE - VS COMPUTER", BLUE, lambda: self.pick_opponent("PVE"), w=380, h=76, subtitle="CHALLENGE THE AI")
            big(354, "PVP - 2 PLAYERS", PINK, lambda: self.pick_opponent("PVP"), w=380, h=76, subtitle="LOCAL 1V1 DUEL")

        elif self.page == "names":
            big(510, "NEXT", GREEN, self._next, w=280, h=62)
            self.next_btn = items[-1][0]

        elif self.page == "mode":
            big(222, "TIC TAC TOE", GREEN, lambda: self.finish("tictactoe", 3, 3), w=360, h=72, subtitle="3x3 GRID  •  3 IN A ROW")
            big(320, "CLASSIC", BLUE, lambda: self.finish("classic", 15, 5), w=360, h=72, subtitle="15x15 GRID  •  5 IN A ROW")
            big(418, "CUSTOM", PURPLE, lambda: self.go("custom"), w=360, h=72, subtitle="CHOOSE SIZE & RULES")

        else:  # custom
            self.size_btns = step(170, "size")
            step(240, "win")
            switch(316, "infinite")
            switch(386, "block_ends")
            for i, (name, color) in enumerate([("black", (24, 28, 44)), ("white", TEXT_WHITE)]):
                opt = OptionButton(
                    name.capitalize(),
                    (panel.right - 280 + i * 134, 460),
                    width=122,
                    height=46,
                    icon_color=color,
                    sound=snd,
                )
                self.first_btns[name] = opt
                items.append((opt, lambda n=name: self.set_option("first", n)))
            big(566, "PLAY", GREEN, self.play_custom, w=300, h=62)

        if self.page != "start":
            items.append((Button("< BACK", 124, 44, (22, 22), GRAY, size_text=22, sound=snd), self.back))

        self.items = items
        self._sync()

    def _labels(self):
        W = self.W
        panel = self._panel_rect()
        if self.page == "start":
            return []
        labels = []
        if self.page == "settings":
            rows = [
                ("Sound Effects", 195),
                ("SFX Volume", 265),
                ("Background Music", 338),
                ("Music Volume", 408),
                ("Turn Timer", 481),
            ]
            timer_text = "None" if self.turn_time is None else f"{self.turn_time}s"
            val_cx = panel.right - 128
            labels += [(name, (panel.left + 40, y), 22, "midleft") for name, y in rows]
            labels += [
                (f"{round(self.sfx_volume * 100)}%", (val_cx, 265), 26, "center"),
                (f"{round(self.music_volume * 100)}%", (val_cx, 408), 26, "center"),
                (timer_text, (val_cx, 481), 26, "center"),
            ]
        elif self.page == "names":
            rows = (
                [("Your name (X)", 245)]
                if self.opponent == "PVE"
                else [("Player 1 (X)", 206), ("Player 2 (O)", 316)]
            )
            labels += [(t, (W // 2 - 190, y), 22, "midleft") for t, y in rows]
            note = (
                'Note: your name must be different from "Computer".'
                if self.opponent == "PVE"
                else "Note: the two names must be different."
            )
            labels.append((note, (W // 2, self._boxes()[-1].bottom + 18), 16, "midtop"))
        elif self.page == "custom":
            rows = [
                ("Board size", 195),
                ("Win in a row", 265),
                ("Infinite", 338),
                ("Block both ends", 408),
                ("First move", 483),
            ]
            val_cx = panel.right - 128
            labels += [(name, (panel.left + 40, y), 22, "midleft") for name, y in rows]
            labels += [
                ("INF" if self.infinite else str(self.size), (val_cx, 195), 26, "center"),
                (str(self.win), (val_cx, 265), 26, "center"),
            ]
        return labels


if __name__ == "__main__":
    pygame.init()
    scr = pygame.display.set_mode((1000, 800))
    clock, running = pygame.time.Clock(), True
    menu = Menu(scr)
    while running:
        clock.tick(60)
        for ev in pygame.event.get():
            running = running and ev.type != pygame.QUIT
            menu.handle_event(ev)
        if menu.exit_requested:
            running = False
        elif menu.get_config():
            print("Cấu hình:", menu.get_config())
            menu.reset()
        menu.draw(scr)
        pygame.display.flip()
    pygame.quit()
