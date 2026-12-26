from pathlib import Path

import pygame
from src.ui.font_manager import get_font, get_compatible_font

try:
    from .buttons import Button, ToggleSwitch, OptionButton   # chạy trong package
    from src.utils.background import load_background
    from src.ui.panel import draw_pixel_panel, draw_pixel_badge, PANEL_BG, PANEL_WELL, PANEL_BORDER, GOLD
except ImportError:
    from buttons import Button, ToggleSwitch, OptionButton    # tui chạy trực tiếp để test
    load_background = lambda *args, **kwargs: None
    from panel import draw_pixel_panel, draw_pixel_badge, PANEL_BG, PANEL_WELL, PANEL_BORDER, GOLD

BG, WHITE, YELLOW = (30, 36, 100), (255, 255, 255), (255, 212, 62)
GREEN, BLUE, PINK, PURPLE = (84, 205, 92), (72, 122, 246), (246, 106, 180), (160, 98, 242)
RED, GRAY, ORANGE = (240, 74, 86), (96, 108, 200), (255, 150, 46)

SIZE_MIN, SIZE_MAX, WIN_MIN = 4, 25, 3
TIMER_OPTIONS = (30, 60, 90, 120, None)
BACK = {"opponent": "start", "difficulty": "opponent", "names": "opponent",
        "mode": "names", "custom": "mode", "settings": "start"}
NAME_MAX = 50   # số ký tự tối đa của tên
_ROOT_DIR = Path(__file__).resolve().parents[2]
_DEFAULT_CLICK = _ROOT_DIR / "assets" / "sounds" / "click.wav"
CLICK_SOUND = str(_DEFAULT_CLICK if _DEFAULT_CLICK.is_file()
                  else Path(__file__).resolve().parent / "game-start-sound-effect.mp3")


class Menu:
    """Chuyển trang, lưu lựa chọn của player, đưa cấu hình cho game.py qua get_config()."""

    def __init__(self, screen, can_continue=False, sound_manager=None, settings=None, on_settings_change=None):
        self.W = screen.get_width()
        self.bg_image = load_background(screen.get_size())
        self.exit_requested = False
        self.continue_requested = False     # True khi người chơi bấm CONTINUE
        self.can_continue = can_continue    # có trận đang dở để chơi tiếp không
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
        self.click_sound = (sound_manager.get_sound("click") if sound_manager is not None
                            else self._load_sound(CLICK_SOUND))

        # lựa chọn của player
        self.opponent, self.size, self.win = "PVE", 10, 5
        self.difficulty = "medium"   #"easy" "medium" "hard"
        self.infinite = self.block_ends = False
        self.first = "black"
        self.names, self.active = ["", ""], 0   # tên đang gõ và ô đang chọn

        self.go("start")

    # ---------- API cho game.py ----------
    def handle_event(self, event):
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            return self.back()
        if self.page == "names" and self._handle_typing(event):
            return
        for widget, action in self.items:
            if widget.is_click(event):
                action()
                break  # trang có thể đã đổi

    def _panel_rect(self):
        W = self.W
        if self.page == "start":
            pw = min(400, W - 40)
            return pygame.Rect((W - pw) // 2, 305, pw, 400)
        if self.page == "settings":
            return pygame.Rect(20, 145, W - 40, 395)
        if self.page == "custom":
            return pygame.Rect(20, 145, W - 40, 515)
        if self.page == "opponent":
            pw = min(440, W - 40)
            return pygame.Rect((W - pw) // 2, 240, pw, 235)
        if self.page in ("mode", "difficulty"):
            pw = min(440, W - 40)
            return pygame.Rect((W - pw) // 2, 205, pw, 315)
        pw = min(540, W - 40)
        return pygame.Rect((W - pw) // 2, 165, pw, 450)

    def _draw_row_strips(self, screen, panel):
        row_ys = [195, 265, 338, 408, 481] if self.page == "settings" else [195, 265, 338, 408, 483]
        for y in row_ys:
            strip = pygame.Rect(panel.x + 12, y - 28, panel.width - 24, 56)
            pygame.draw.rect(screen, PANEL_WELL, strip, border_radius=10)
            pygame.draw.rect(screen, (36, 48, 104), strip, width=1, border_radius=10)

    def draw(self, screen):
        if self.bg_image is not None:
            screen.blit(self.bg_image, (0, 0))
        else:
            screen.fill(BG)

        panel = self._panel_rect()
        draw_pixel_panel(screen, panel, bg=PANEL_BG, border=PANEL_BORDER, shadow_offset=8, radius=16)

        if self.page != "start":
            header_rect = pygame.Rect(self.W // 2 - 190, 56, 380, 68)
            draw_pixel_badge(screen, header_rect, bg=(42, 66, 158), border=GOLD, radius=12)
            if self.page in ("settings", "custom"):
                self._draw_row_strips(screen, panel)

        for text, pos, size, anchor in self._labels():
            color = YELLOW if (size > 100 or (self.page != "start" and size == 56)) else WHITE
            img = self._font(size).render(text, True, color)
            screen.blit(img, img.get_rect(**{anchor: pos}))
        if self.page == "names":
            self._draw_names(screen)
        for widget, _ in self.items:
            widget.draw(screen)
        if self.page == "start" and not self.can_continue:
            self._draw_gray(screen, self.items[1][0])   # CONTINUE: xám khi không có trận dở

    def get_config(self):
        return self._config

    def reset(self):
        self._config, self.exit_requested, self.continue_requested = None, False, False
        self.go("start")

    # ---------- Chuyển trang / lưu lựa chọn ----------
    def go(self, page):
        self.page = page
        if page == "names":
            pygame.key.start_text_input()   # cho phép gõ chữ (kể cả có dấu)
            self.active = 0
        else:
            pygame.key.stop_text_input()
        self._build()

    def back(self):
        if self.page == "start":
            self.exit_requested = True
        elif self.page == "names" and self.opponent == "PVE":
            self.go("difficulty")
        else:
            self.go(BACK[self.page])

    def set_can_continue(self, value):
        """game.py gọi khi có / hết trận đang dở: bật hoặc tắt nút CONTINUE."""
        self.can_continue = value
        if self.page == "start":
            self._build()

    def request_continue(self):
        self.continue_requested = True

    def pick_opponent(self, who):
        self.opponent = who
        self.go("difficulty" if who == "PVE" else "names")

    def pick_difficulty(self, level):
        self.difficulty = level
        self.go("names")

    def finish(self, mode, size, win):
        name1, name2 = self._final_names()
        self._config = {"opponent": self.opponent, "name1": name1, "name2": name2, "mode": mode, "size": size, "win": win,
                        "difficulty": self.difficulty,
                        "first": self.first, "infinite": self.infinite and mode == "custom",
                        "block_ends": self.block_ends and mode == "custom",
                        "turn_time": self.turn_time}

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
        """Đồng bộ lại UI settings khi thay đổi từ PauseMenu."""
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
        """Nạp âm thanh click"""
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
        """Vẽ đè màu xám lên một nút bị khóa (Button mặc định khóa ra màu xanh đậm)."""
        pygame.draw.rect(screen, (58, 60, 76), btn.bottom_rect, border_radius=btn.border_radius)
        pygame.draw.rect(screen, (78, 81, 98), btn.top_rect, border_radius=btn.border_radius)
        screen.blit(btn.text_surf_disable, btn.text_surf_disable.get_rect(center=btn.top_rect.center))

    # ---------- Nhập tên ----------
    def _boxes(self):
        """Các ô nhập tên của trang names: PVE 1 ô, PVP 2 ô."""
        x = self.W // 2 - 170
        ys = [270] if self.opponent == "PVE" else [230, 350]
        return [pygame.Rect(x, y, 340, 52) for y in ys]

    def _final_names(self):
        """(tên người chơi 1, tên người chơi 2); để trống thì dùng tên mặc định."""
        pve = self.opponent == "PVE"
        name1 = self.names[0].strip() or ("You" if pve else "Player 1")
        name2 = "Computer" if pve else (self.names[1].strip() or "Player 2")
        return name1, name2

    def _name_error(self):
        """Thông báo lỗi nếu hai tên trùng nhau (không phân biệt hoa thường), ngược lại None."""
        name1, name2 = self._final_names()
        if name1.casefold() == name2.casefold():
            return "Names must be different"
        return None

    def _next(self):
        """Sang trang MODE, chỉ khi tên hợp lệ."""
        if self._name_error() is None:
            self.go("mode")

    def _handle_typing(self, event):
        """Xử lý gõ chữ / chọn ô ở trang names. Trả về True nếu event đã được dùng."""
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
            pygame.draw.rect(screen, (20, 24, 70), rect, border_radius=12)
            border = YELLOW if i == self.active else GRAY
            pygame.draw.rect(screen, border, rect, width=3, border_radius=12)
            text = self.names[i]
            label = text or hints[i]
            img = get_compatible_font(label, 18, role="ui").render(label, False, WHITE if text else GRAY)
            shown = min(img.get_width(), rect.width - 28)       # tên dài hơn ô thì chỉ hiện phần cuối
            area = pygame.Rect(img.get_width() - shown, 0, shown, img.get_height())
            screen.blit(img, (rect.x + 14, rect.centery - img.get_height() // 2), area)
            if i == self.active and (pygame.time.get_ticks() // 500) % 2 == 0:
                cx = rect.x + 14 + (shown if text else 0) + 2
                pygame.draw.line(screen, WHITE, (cx, rect.y + 12), (cx, rect.bottom - 12), 2)
        err = self._name_error()
        self.next_btn.disable = err is not None     # trùng tên thì khóa nút NEXT
        if err:
            last = self._boxes()[-1]
            img = get_compatible_font(err, 14, role="ui").render(err, False, RED)
            screen.blit(img, img.get_rect(midtop=(self.W // 2, last.bottom + 46)))

    def _final_names_hint(self):
        """Chữ gợi ý (tên mặc định) hiện mờ trong ô còn trống."""
        return ("You",) if self.opponent == "PVE" else ("Player 1", "Player 2")

    def _font(self, size):
        if size not in self._fonts:
            px_size = max(11, int(size * 0.66))
            self._fonts[size] = get_font(px_size, role = "ui")
        return self._fonts[size]

    def _build(self):
        W, items, snd = self.W, [], self.click_sound
        self.size_btns, self.first_btns, self.timer_btns = [], {}, []

        def big(y, text, color, fn):
            items.append((Button(text, 300, 64, (W // 2 - 150, y), color, size_text=32, sound=snd), fn))

        def step(y, key, left_text="-", right_text="+"):
            minus = Button(left_text, 50, 50, (W - 210, y), ORANGE, size_text=36, sound=snd)
            plus = Button(right_text, 50, 50, (W - 80, y), GREEN, size_text=36, sound=snd)
            items.extend([(minus, lambda: self.change(key, -1)), (plus, lambda: self.change(key, 1))])
            return [minus, plus]

        def switch(y, key):
            sw = ToggleSwitch((W - 140, y), is_on=getattr(self, key), sound=snd)
            items.append((sw, lambda: self.set_option(key, sw.is_on)))

        if self.page == "start":
            big(340, "NEW GAME", GREEN, lambda: self.go("opponent"))
            big(430, "CONTINUE", BLUE if self.can_continue else GRAY, self.request_continue)
            items[-1][0].disable = not self.can_continue    # xám, không bấm được khi không có trận dở
            big(520, "SETTINGS", PURPLE, lambda: self.go("settings"))
            big(610, "EXIT", RED, lambda: setattr(self, "exit_requested", True))

        elif self.page == "settings":
            switch(173, "sound_on")
            step(240, "sfx_volume")
            switch(316, "music_on")
            step(383, "music_volume")
            self.timer_btns = step(456, "turn_time", "<", ">")

        elif self.page == "opponent":
            big(280, "PVE - vs Computer", BLUE, lambda: self.pick_opponent("PVE"))
            big(370, "PVP - 2 Players", PINK, lambda: self.pick_opponent("PVP"))

        elif self.page == "names":
            big(520, "NEXT", GREEN, self._next)
            self.next_btn = items[-1][0]
        
        elif self.page == "difficulty":
            big(240, "EASY", GREEN, lambda: self.pick_difficulty("easy"))
            big(330, "MEDIUM", ORANGE, lambda: self.pick_difficulty("medium"))
            big(420, "HARD", RED, lambda: self.pick_difficulty("hard"))
       
        elif self.page == "mode":
            big(240, "TIC TAC TOE", GREEN, lambda: self.finish("tictactoe", 3, 3))
            big(330, "CLASSIC", BLUE, lambda: self.finish("classic", 15, 5))
            big(420, "CUSTOM", PURPLE, lambda: self.go("custom"))

        else:  # custom
            self.size_btns = step(170, "size")
            step(240, "win")
            switch(316, "infinite")
            switch(386, "block_ends")
            first_options = [
                ("black", "Player 1 (X)", RED),
                ("white", "Player 2 (O)", YELLOW),
            ]
            for i, (key, label, color) in enumerate(first_options):
                opt = OptionButton(
                    label,
                    (W - 390 + i * 185, 460),
                    width = 175,
                    size_text = 18,
                    icon_color = color,
                    sound = snd,
                )
                self.first_btns[key] = opt
                items.append((opt, lambda n = key: self.set_option("first", n)))
            big(570, "PLAY", GREEN, self.play_custom)

        if self.page != "start":
            items.append((Button("< BACK", 110, 44, (16, 16), GRAY, size_text=24, sound=snd), self.back))

        self.items = items
        self._sync()

    def _labels(self):
        W = self.W
        if self.page == "start":
            return [("K-7", (W // 2, 200), 150, "center")]
        labels = [(self.page.upper(), (W // 2, 90), 56, "center")]
        if self.page == "settings":
            rows = [("Sound Effects", 195), ("SFX Volume", 265),
                    ("Background Music", 338), ("Music Volume", 408),
                    ("Turn Timer", 481)]
            timer_text = "None" if self.turn_time is None else f"{self.turn_time}s"
            labels += [(name, (40, y), 24, "midleft") for name, y in rows]
            labels += [(f"{round(self.sfx_volume * 100)}%", (W - 120, 265), 28, "center"),
                       (f"{round(self.music_volume * 100)}%", (W - 120, 408), 28, "center"),
                       (timer_text, (W - 120, 481), 28, "center")]
        if self.page == "names":
            rows = [("Your name (X)", 242)] if self.opponent == "PVE" else \
                   [("Player 1 (X)", 202), ("Player 2 (O)", 322)]
            labels += [(t, (W // 2 - 170, y), 24, "midleft") for t, y in rows]
            note = ("Note: your name must be different from \"Computer\"." if self.opponent == "PVE"
                    else "Note: the two names must be different.")
            labels.append((note, (W // 2, self._boxes()[-1].bottom + 16), 20, "midtop"))
        if self.page == "custom":
            rows = [("Board size", 195), ("Win in a row", 265), ("Infinite", 338),
                    ("Block both ends", 408), ("First move", 483)]
            labels += [(name, (40, y), 24, "midleft") for name, y in rows]
            labels += [("INF" if self.infinite else str(self.size), (W - 120, 195), 28, "center"),
                       (str(self.win), (W - 120, 265), 28, "center")]
        return labels


if __name__ == "__main__":
    pygame.init()
    scr = pygame.display.set_mode((540, 720))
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
