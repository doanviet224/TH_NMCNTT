import math
import random

import pygame
from src.ui.font_manager import get_font, get_compatible_font

# Class Button (nút ảnh) của Gia Khanh trong buttons.py
try:
<<<<<<< HEAD
    from .buttons import Button as ImageButton  # khi chạy như package
except ImportError:
    from buttons import Button as ImageButton   # khi chạy trực tiếp menu.py
=======
    from .buttons import Button, ToggleSwitch, OptionButton   # chạy trong package
    from src.utils.background import load_background
    from src.ui.panel import draw_pixel_panel, draw_pixel_badge, PANEL_BG, PANEL_WELL, PANEL_BORDER, GOLD
except ImportError:
    from buttons import Button, ToggleSwitch, OptionButton    # tui chạy trực tiếp để test
    load_background = lambda *args, **kwargs: None
    from panel import draw_pixel_panel, draw_pixel_badge, PANEL_BG, PANEL_WELL, PANEL_BORDER, GOLD
>>>>>>> main

# ----------------------------------------------------------------------------
# THEME  (màu nền giống Block Blast: xanh navy-tím + khối màu bóng 3D)
# ----------------------------------------------------------------------------
BG_TOP = (46, 54, 124)
BG_BOTTOM = (22, 26, 74)
PANEL = (32, 38, 96)
PANEL_DARK = (22, 27, 74)
PANEL_EDGE = (70, 82, 166)
SHADOW = (12, 14, 44)
WHITE = (255, 255, 255)
TEXT_DIM = (160, 172, 228)

<<<<<<< HEAD
RED = (240, 74, 86)
ORANGE = (255, 150, 46)
YELLOW = (255, 212, 62)
GREEN = (84, 205, 92)
CYAN = (62, 198, 236)
BLUE = (72, 122, 246)
PURPLE = (160, 98, 242)
PINK = (246, 106, 180)
SLATE = (96, 108, 200)

BLOCK_COLORS = [RED, ORANGE, YELLOW, GREEN, CYAN, BLUE, PURPLE, PINK]

# Hình khối kiểu Block Blast rơi lơ lửng ở nền
SHAPES = [
    [(0, 0), (1, 0), (2, 0), (3, 0)],
    [(0, 0), (1, 0), (0, 1), (1, 1)],
    [(0, 0), (0, 1), (0, 2), (1, 2)],
    [(1, 0), (0, 1), (1, 1), (2, 1)],
    [(0, 0), (1, 0), (1, 1), (2, 1)],
    [(0, 0), (1, 0), (2, 0), (0, 1), (1, 1), (2, 1)],
    [(0, 0), (1, 0), (2, 0), (2, 1), (2, 2)],
]

# Preset của 2 chế độ có sẵn
PRESETS = {
    "tictactoe": {"size": 9, "win": 3},
    "classic": {"size": 15, "win": 5},
}

SIZE_MAX = 25  # kích thước bàn tối đa ở Custom (cũng là số quân thắng tối đa khi Infinite)

HEADERS = {"opponent": "OPPONENT", "mode": "MODE", "custom": "CUSTOM"}
BACK_OF = {"opponent": "start", "mode": "opponent", "custom": "mode"}
=======
SIZE_MIN, SIZE_MAX, WIN_MIN = 4, 25, 3
TIMER_OPTIONS = (30, 60, 90, 120, None)
BACK = {"opponent": "start", "names": "opponent", "mode": "names", "custom": "mode",
        "settings": "start"}
NAME_MAX = 50   # số ký tự tối đa của tên
_ROOT_DIR = Path(__file__).resolve().parents[2]
_DEFAULT_CLICK = _ROOT_DIR / "assets" / "sounds" / "click.wav"
CLICK_SOUND = str(_DEFAULT_CLICK if _DEFAULT_CLICK.is_file()
                  else Path(__file__).resolve().parent / "game-start-sound-effect.mp3")
>>>>>>> main


# ----------------------------------------------------------------------------
# HÀM TIỆN ÍCH
# ----------------------------------------------------------------------------
def lerp(a, b, t):
    return a + (b - a) * t

<<<<<<< HEAD

def mix(c1, c2, t):
    return tuple(int(lerp(a, b, t)) for a, b in zip(c1, c2))
=======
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
>>>>>>> main


def shade(color, f):
    return tuple(max(0, min(255, int(c * f))) for c in color)


_FONTS = {}


def font(size):
    size = max(8, int(size))
    if size not in _FONTS:
        _FONTS[size] = pygame.font.SysFont(
            "arialroundedmtbold,segoeuiblack,arialblack,verdana,arial", size, bold=True
        )
    return _FONTS[size]


def blit_text(surf, s, fnt, color, pos, anchor="center", shadow=None, off=3):
    img = fnt.render(s, True, color)
    r = img.get_rect()
    setattr(r, anchor, pos)
    if shadow:
        surf.blit(fnt.render(s, True, shadow), r.move(0, off))
    surf.blit(img, r)
    return r


def draw_block(surf, rect, color, radius=10, depth=None):
    """Vẽ 1 khối bóng 3D kiểu Block Blast."""
    rect = pygame.Rect(rect)
    if depth is None:
        depth = max(3, rect.h // 9)
    radius = max(2, min(radius, rect.h // 2))
    pygame.draw.rect(surf, shade(color, 0.62), rect, border_radius=radius)
    top = pygame.Rect(rect.x, rect.y, rect.w, max(2, rect.h - depth))
    pygame.draw.rect(surf, color, top, border_radius=radius)
    pygame.draw.rect(surf, shade(color, 1.22), top, width=2, border_radius=radius)
    hl = pygame.Rect(top.x + max(3, top.w // 10), top.y + 3, max(2, top.w - 2 * max(3, top.w // 10)), max(3, top.h // 4))
    gloss = pygame.Surface(hl.size, pygame.SRCALPHA)
    pygame.draw.rect(gloss, (255, 255, 255, 72), gloss.get_rect(), border_radius=max(2, hl.h // 2))
    surf.blit(gloss, hl)


# ----------------------------------------------------------------------------
# NỀN
# ----------------------------------------------------------------------------
class Drop:
    """Một cụm khối trang trí rơi chậm ở nền."""

    def __init__(self, w, h, first=False):
        self.w, self.h = w, h
        cell = random.randint(18, 30)
        shape = random.choice(SHAPES)
        color = random.choice(BLOCK_COLORS)
        sw = (max(x for x, _ in shape) + 1) * cell
        sh = (max(y for _, y in shape) + 1) * cell
        self.img = pygame.Surface((sw, sh), pygame.SRCALPHA)
        for x, y in shape:
            draw_block(self.img, (x * cell, y * cell, cell - 2, cell - 2), color, 5)
        self.img.set_alpha(80)
        self.x = random.randint(0, max(0, w - sw))
        self.y = random.randint(-sh, h) if first else -sh - random.randint(0, 200)
        self.speed = random.uniform(22, 60)

    def update(self, dt):
        self.y += self.speed * dt
        if self.y > self.h:
            self.__init__(self.w, self.h)

    def draw(self, surf):
        surf.blit(self.img, (self.x, self.y))


class Background:
    def __init__(self, size):
        self.resize(size)

    def resize(self, size):
        self.size = size
        w, h = size
        base = pygame.Surface(size)
        for y in range(h):
            base.fill(mix(BG_TOP, BG_BOTTOM, y / max(1, h - 1)), (0, y, w, 1))
        cs = w / 8
        overlay = pygame.Surface(size, pygame.SRCALPHA)
        for r in range(int(h / cs) + 2):
            for c in range(8):
                cell = pygame.Rect(int(c * cs), int(r * cs), int(cs), int(cs)).inflate(-5, -5)
                pygame.draw.rect(overlay, (255, 255, 255, 13), cell, border_radius=8)
        base.blit(overlay, (0, 0))
        self.base = base
        self.drops = [Drop(w, h, True) for _ in range(12)]

    def update(self, dt):
        for d in self.drops:
            d.update(dt)

    def draw(self, surf):
        surf.blit(self.base, (0, 0))
        for d in self.drops:
            d.draw(surf)


# ----------------------------------------------------------------------------
# WIDGET
# ----------------------------------------------------------------------------
def make_button_image(w, h, text, color, fnt, sub=None, sub_font=None, text_color=WHITE, state="normal"):
    """Vẽ sẵn ảnh nút 3D (kèm chữ + bóng đổ) thành Surface để đưa vào buttons.Button."""
    if state == "hover":
        color = shade(color, 1.12)
    depth = max(4, h // 9)
    radius = max(8, min(22, h // 3))
    off = 3 if state == "pressed" else 0
    img = pygame.Surface((w, h + depth + 3), pygame.SRCALPHA)
    r = pygame.Rect(0, 0, w, h)
    pygame.draw.rect(img, SHADOW, r.move(0, depth + 3 - off), border_radius=radius)
    r = r.move(0, off)
    draw_block(img, r, color, radius, depth)
    cy = r.y + (r.h - depth) // 2
    edge = shade(color, 0.5)
    if sub:
        blit_text(img, text, fnt, text_color, (r.centerx, cy - int(r.h * 0.10)), shadow=edge, off=2)
        blit_text(img, sub, sub_font, shade(text_color, 0.92), (r.centerx, cy + int(r.h * 0.20)))
    else:
        blit_text(img, text, fnt, text_color, (r.centerx, cy), shadow=edge, off=2)
    return img


class MenuButton:
    """Nút của menu, bên trong dùng buttons.Button (ImageButton) của Gia Khanh.

    Giữ nguyên giao diện cũ (handle / update / draw / rect / pressed) để Menu và Stepper
    không phải sửa. Ảnh nút được vẽ sẵn bằng make_button_image().
    """

    def __init__(self, rect, text, color, fnt, on_click=None, sub=None, sub_font=None, text_color=WHITE):
        self.rect = pygame.Rect(rect)
        self.on_click = on_click
        self.pressed = False
        self.hover = False
        self._fired = False
        args = (self.rect.w, self.rect.h, text, color, fnt, sub, sub_font, text_color)
        self.imgs = {s: make_button_image(*args, state=s) for s in ("normal", "hover", "pressed")}
        self.btn = ImageButton(self.rect.x, self.rect.y, self.imgs["normal"], 1)
        # nút mới dựng lúc chuột đang giữ -> phải nhả chuột rồi mới tính click (tránh click "xuyên" màn hình)
        self.btn.click = pygame.mouse.get_pressed()[0] == 1

    def update(self, dt, mouse):
        self.hover = self.rect.collidepoint(mouse)
        if self._fired:
            self._fired = False
            if self.on_click:
                self.on_click()

    def handle(self, e):
        pass  # click được ImageButton xử lý trong draw()

    def draw(self, surf):
        down = self.pressed or (self.hover and pygame.mouse.get_pressed()[0] == 1)
        self.btn.img = self.imgs["pressed" if down else "hover" if self.hover else "normal"]
        if self.btn.draw(surf) and self.on_click:
            self._fired = True  # chạy callback ở update() kế tiếp, không đổi màn hình giữa lúc đang vẽ


def _ctrl_rect(row, max_w, ratio):
    cw = int(min(max_w, row.w * ratio))
    ch = int(min(52, row.h * 0.62))
    return pygame.Rect(row.right - cw, row.centery - ch // 2, cw, ch)


class Stepper:
    """Hàng [nhãn]  [-] giá trị [+], giữ chuột để tăng/giảm nhanh."""

    def __init__(self, row, label, value, lo, hi, on_change, lab_font, val_font):
        self.row, self.label = row, label
        self.value, self.lo, self.hi = value, lo, hi
        self.on_change = on_change
        self.lab_font, self.val_font = lab_font, val_font
        c = _ctrl_rect(row, 190, 0.45)
        ch = c.h
        self.minus = MenuButton((c.x, c.y, ch, ch), "-", ORANGE, val_font)
        self.plus = MenuButton((c.right - ch, c.y, ch, ch), "+", GREEN, val_font)
        self.box = pygame.Rect(c.x + ch + 6, c.y, c.w - 2 * ch - 12, ch)
        self.dir, self.hold, self.rep = 0, 0.0, 0.0
        self.disabled = False       # True: khóa, hiện chữ thay cho số
        self.disabled_text = "INF"

    def set(self, v):
        v = max(self.lo, min(self.hi, v))
        if v != self.value:
            self.value = v
            self.on_change(v)

    def handle(self, e):
        if self.disabled:
            self.dir = 0
            return
        if e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
            d = -1 if self.minus.rect.collidepoint(e.pos) else 1 if self.plus.rect.collidepoint(e.pos) else 0
            if d:
                self.dir, self.hold, self.rep = d, 0.0, 0.0
                self.set(self.value + d)
        elif e.type == pygame.MOUSEBUTTONUP and e.button == 1:
            self.dir = 0

<<<<<<< HEAD
    def update(self, dt, mouse):
        if self.disabled:
            self.dir = 0
            self.minus.pressed = self.plus.pressed = False
            return
        self.minus.update(dt, mouse)
        self.plus.update(dt, mouse)
        self.minus.pressed = self.dir < 0
        self.plus.pressed = self.dir > 0
        if self.dir:
            self.hold += dt
            if self.hold > 0.4:
                self.rep += dt
                while self.rep >= 0.07:
                    self.rep -= 0.07
                    self.set(self.value + self.dir)
=======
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
        if self.page == "mode":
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
>>>>>>> main

    def draw(self, surf):
        if self.disabled:
            blit_text(surf, self.label, self.lab_font, TEXT_DIM, (self.row.x, self.row.centery), "midleft")
            for b, sym in ((self.minus, "-"), (self.plus, "+")):
                pygame.draw.rect(surf, PANEL_DARK, b.rect, border_radius=12)
                pygame.draw.rect(surf, PANEL_EDGE, b.rect, width=2, border_radius=12)
                blit_text(surf, sym, self.val_font, (84, 94, 160), b.rect.center)
            pygame.draw.rect(surf, PANEL_DARK, self.box, border_radius=10)
            pygame.draw.rect(surf, CYAN, self.box, width=2, border_radius=10)
            blit_text(surf, self.disabled_text, self.val_font, CYAN, self.box.center)
            return
        blit_text(surf, self.label, self.lab_font, WHITE, (self.row.x, self.row.centery), "midleft")
        self.minus.draw(surf)
        self.plus.draw(surf)
        pygame.draw.rect(surf, PANEL_DARK, self.box, border_radius=10)
        pygame.draw.rect(surf, PANEL_EDGE, self.box, width=2, border_radius=10)
        blit_text(surf, str(self.value), self.val_font, YELLOW, self.box.center)


class Toggle:
    """Công tắc bật/tắt."""

    OFF = (74, 82, 146)

    def __init__(self, row, label, value, on_change, lab_font, small_font):
        self.row, self.label = row, label
        self.value, self.on_change = value, on_change
        self.lab_font, self.small_font = lab_font, small_font
        self.anim = 1.0 if value else 0.0

    def handle(self, e):
        if e.type == pygame.MOUSEBUTTONDOWN and e.button == 1 and self.row.collidepoint(e.pos):
            self.value = not self.value
            self.on_change(self.value)

    def update(self, dt, mouse):
        self.anim += ((1.0 if self.value else 0.0) - self.anim) * min(1.0, dt * 16)

    def draw(self, surf):
        r = self.row
        blit_text(surf, self.label, self.lab_font, WHITE, (r.x, r.centery), "midleft")
        pw = int(min(96, r.w * 0.28))
        ph = int(min(46, r.h * 0.58))
        pill = pygame.Rect(r.right - pw, r.centery - ph // 2, pw, ph)
        col = mix(self.OFF, GREEN, self.anim)
        pygame.draw.rect(surf, shade(col, 0.6), pill.move(0, 4), border_radius=ph // 2)
        pygame.draw.rect(surf, col, pill, border_radius=ph // 2)
        pygame.draw.rect(surf, shade(col, 1.25), pill, width=2, border_radius=ph // 2)
        kx = int(lerp(pill.x + ph // 2, pill.right - ph // 2, self.anim))
        pygame.draw.circle(surf, shade(col, 0.5), (kx, pill.centery + 2), ph // 2 - 4)
        pygame.draw.circle(surf, WHITE, (kx, pill.centery), ph // 2 - 4)
        tx = int(lerp(pill.x + ph + (pw - ph) / 2, pill.x + (pw - ph) / 2, self.anim))
        blit_text(surf, "ON" if self.anim > 0.5 else "OFF", self.small_font, WHITE, (tx, pill.centery))


class Choice:
    """Chọn 1 trong 2: White / Black."""

    def __init__(self, row, label, options, value, on_change, lab_font, small_font):
        self.row, self.label = row, label
        self.options, self.value, self.on_change = options, value, on_change
        self.lab_font, self.small_font = lab_font, small_font
        c = _ctrl_rect(row, 220, 0.52)
        w = (c.w - 8) // 2
        self.segs = [pygame.Rect(c.x + i * (w + 8), c.y, w, c.h) for i in range(len(options))]

    def handle(self, e):
        if e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
            for (key, _), seg in zip(self.options, self.segs):
                if seg.collidepoint(e.pos) and key != self.value:
                    self.value = key
                    self.on_change(key)

    def update(self, dt, mouse):
        pass

    def draw(self, surf):
        blit_text(surf, self.label, self.lab_font, WHITE, (self.row.x, self.row.centery), "midleft")
        for (key, name), seg in zip(self.options, self.segs):
            sel = key == self.value
            white = key == "white"
            if sel:
                draw_block(surf, seg, (238, 242, 255) if white else (30, 32, 56), 12)
                pygame.draw.rect(surf, YELLOW, seg.inflate(6, 6), width=3, border_radius=14)
                txt = (36, 40, 90) if white else WHITE
            else:
                pygame.draw.rect(surf, PANEL_DARK, seg, border_radius=12)
                pygame.draw.rect(surf, PANEL_EDGE, seg, width=2, border_radius=12)
                txt = TEXT_DIM
            rad = int(seg.h * 0.2)
            dx = seg.x + int(seg.w * 0.2)
            body, rim = ((240, 244, 255), (140, 150, 205)) if white else ((18, 20, 38), (210, 216, 245))
            pygame.draw.circle(surf, body, (dx, seg.centery - 2), rad)
            pygame.draw.circle(surf, rim, (dx, seg.centery - 2), rad, 2)
            blit_text(surf, name, self.small_font, txt, (seg.x + int(seg.w * 0.34), seg.centery - 2), "midleft")


# ----------------------------------------------------------------------------
# MENU
# ----------------------------------------------------------------------------
class Menu:
    def __init__(self, screen, clock=None):
        if not pygame.get_init():
            pygame.init()
        self.screen = screen
        self.clock = clock or pygame.time.Clock()
        self.bg = Background(screen.get_size())
        self.t = 0.0
        self.fade = 1.0
        self.state = "start"
        self.opponent = "PVE"
        self.custom = {"size": 10, "win": 5, "first": "black", "infinite": False, "block_ends": False}
        self.result = None
        self.running = True
        self.confirm = False  # đang hiện hộp xác nhận thoát?
        self._build()

<<<<<<< HEAD
    # ---------------- dựng giao diện ----------------
    def _build(self):
        W, H = self.screen.get_size()
        self.W, self.H = W, H
        self.s = max(0.6, min(W / 540, H / 720))
        self.cx = W // 2
        self.bw = int(min(W * 0.82, 460))
        self.bh = int(max(58, min(H * 0.105, 88)))
        self.veil = pygame.Surface((W, H))
        self.veil.fill((14, 16, 48))
        self.screens = {
            "start": self._build_start(),
            "opponent": self._build_opponent(),
            "mode": self._build_mode(),
            "custom": self._build_custom(),
            "quit": self._build_quit(),
        }

    def _back_button(self):
        s = self.s
        return MenuButton((int(16 * s), int(16 * s), int(118 * s), int(48 * s)), "< BACK", SLATE, font(20 * s), self.back)

    def _build_start(self):
        s = self.s
        x, y, h = self.cx - self.bw // 2, int(self.H * 0.60), int(self.bh * 1.15)
        exit_h = int(self.bh * 0.8)
        return [
            MenuButton((x, y, self.bw, h), "START", GREEN, font(38 * s), lambda: self._goto("opponent")),
            MenuButton((x, y + h + int(26 * s), self.bw, exit_h), "EXIT", RED, font(28 * s), self._ask_quit),
        ]
=======
    def back(self):
        if self.page == "start":
            self.exit_requested = True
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
        self.go("names")

    def finish(self, mode, size, win):
        name1, name2 = self._final_names()
        self._config = {"opponent": self.opponent, "name1": name1, "name2": name2, "mode": mode, "size": size, "win": win,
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
>>>>>>> main

    def _build_quit(self):
        s = self.s
        pw, ph = int(min(self.W * 0.86, 440)), int(max(200, self.H * 0.3))
        self.quit_panel = pygame.Rect(self.cx - pw // 2, self.H // 2 - ph // 2, pw, ph)
        gap, h = int(18 * s), int(self.bh * 0.85)
        w = (pw - 3 * gap) // 2
        y = self.quit_panel.bottom - h - gap - 4
        return [
            MenuButton((self.quit_panel.x + gap, y, w, h), "YES", RED, font(28 * s), self._quit),
            MenuButton((self.quit_panel.x + 2 * gap + w, y, w, h), "NO", GREEN, font(28 * s), self._close_quit),
        ]

    def _build_opponent(self):
        s, x = self.s, self.cx - self.bw // 2
        y0, h = int(self.H * 0.36), int(self.bh * 1.2)
        gap = int(h * 1.3)
        return [
            MenuButton((x, y0, self.bw, h), "PVE", BLUE, font(36 * s),
                   lambda: self._pick_opponent("PVE"), "Play vs Computer", font(17 * s)),
            MenuButton((x, y0 + gap, self.bw, h), "PVP", PINK, font(36 * s),
                   lambda: self._pick_opponent("PVP"), "2 Players", font(17 * s)),
            self._back_button(),
        ]

    def _build_mode(self):
        s, x = self.s, self.cx - self.bw // 2
        y0, h = int(self.H * 0.31), self.bh
        gap = int(h * 1.35)
        sub = font(16 * s)
        return [
            MenuButton((x, y0, self.bw, h), "TIC TAC TOE", GREEN, font(30 * s),
                   lambda: self._finish("tictactoe"), "9x9 board  -  3 in a row", sub),
            MenuButton((x, y0 + gap, self.bw, h), "CLASSIC", BLUE, font(30 * s),
                   lambda: self._finish("classic"), "15x15 board  -  5 in a row", sub),
            MenuButton((x, y0 + 2 * gap, self.bw, h), "CUSTOM", PURPLE, font(30 * s),
                   lambda: self._goto("custom"), "Set your own rules", sub),
            self._back_button(),
        ]

    def _build_custom(self):
        s, c = self.s, self.custom
        pw = int(min(self.W * 0.9, 520))
        px, py, ph = self.cx - pw // 2, int(self.H * 0.235), int(self.H * 0.52)
        self.panel = pygame.Rect(px, py, pw, ph)
        rh = ph // 5
        row = lambda i: pygame.Rect(px + 22, py + i * rh, pw - 44, rh)
        lab, small, val = font(22 * s), font(15 * s), font(26 * s)

        win_hi = SIZE_MAX if c["infinite"] else c["size"]
        self.win_stepper = Stepper(row(1), "Win in a row", min(c["win"], win_hi), 4, win_hi,
                                   lambda v: c.__setitem__("win", v), lab, val)
        self.size_stepper = Stepper(row(0), "Board size", c["size"], 4, SIZE_MAX, self._set_size, lab, val)
        self.size_stepper.disabled = c["infinite"]  # Infinite bật -> khóa ô size, hiện "INF"
        widgets = [
            self.size_stepper,
            self.win_stepper,
            Toggle(row(2), "Infinite", c["infinite"], self._set_infinite, lab, small),
            Toggle(row(3), "Block both ends", c["block_ends"], lambda v: c.__setitem__("block_ends", v), lab, small),
            Choice(row(4), "First move", [("white", "White"), ("black", "Black")], c["first"],
                   lambda v: c.__setitem__("first", v), lab, small),
        ]
        play_y = self.panel.bottom + int(self.H * 0.035)
        widgets.append(MenuButton((self.cx - self.bw // 2, play_y, self.bw, self.bh), "PLAY", GREEN,
                              font(34 * s), self._finish_custom))
        widgets.append(self._back_button())
        return widgets

    # ---------------- điều hướng / kết quả ----------------
    def _goto(self, state):
        self.state = state
        self._build()  # dựng lại để reset trạng thái nhấn chuột; giá trị vẫn giữ trong self.custom
        self.fade = 1.0

    def back(self):
        if self.state in BACK_OF:
            self._goto(BACK_OF[self.state])

    # ---------------- thoát game ----------------
    def _ask_quit(self):
        self._build()  # reset trạng thái nhấn chuột của các nút
        self.confirm = True

    def _close_quit(self):
        self._build()
        self.confirm = False

    def _quit(self):
        self.result = None
        self.running = False

    def _pick_opponent(self, who):
        self.opponent = who
        self._goto("mode")

    def _set_size(self, v):
        self.custom["size"] = v
        self.win_stepper.hi = v
        if self.win_stepper.value > v:
            self.win_stepper.set(v)

    def _set_infinite(self, v):
        c = self.custom
        c["infinite"] = v
        self.size_stepper.disabled = v
        self.win_stepper.hi = SIZE_MAX if v else c["size"]
        if self.win_stepper.value > self.win_stepper.hi:
            self.win_stepper.set(self.win_stepper.hi)

    def _finish(self, mode):
        p = PRESETS[mode]
        self.result = {"opponent": self.opponent, "mode": mode, "size": p["size"], "win": p["win"],
                       "first": "black", "infinite": False, "block_ends": False}
        self.running = False

    def _finish_custom(self):
        c = self.custom
        inf = c["infinite"]
        self.result = {"opponent": self.opponent, "mode": "custom", "size": None if inf else c["size"],
                       "win": c["win"] if inf else min(c["win"], c["size"]), "first": c["first"],
                       "infinite": c["infinite"], "block_ends": c["block_ends"]}
        self.running = False

    # ---------------- vòng lặp ----------------
    def handle(self, e):
        if e.type == pygame.KEYDOWN:
            if e.key == pygame.K_ESCAPE:
                if self.confirm:
                    self._close_quit()
                elif self.state == "start":
                    self._ask_quit()
                else:
                    self.back()
                return
            if e.key in (pygame.K_RETURN, pygame.K_KP_ENTER) and self.state == "start" and not self.confirm:
                self._goto("opponent")
                return
        for w in list(self._active_widgets()):
            w.handle(e)

<<<<<<< HEAD
    def _active_widgets(self):
        return self.screens["quit"] if self.confirm else self.screens[self.state]
=======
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
>>>>>>> main

    def update(self, dt):
        self.t += dt
        self.fade = max(0.0, self.fade - dt * 4)
        self.bg.update(dt)
        mouse = pygame.mouse.get_pos()
        for w in self._active_widgets():
            w.update(dt, mouse)

<<<<<<< HEAD
    def _draw_quit(self, surf):
        dim = pygame.Surface((self.W, self.H), pygame.SRCALPHA)
        dim.fill((8, 10, 34, 175))
        surf.blit(dim, (0, 0))
        p, s = self.quit_panel, self.s
        pygame.draw.rect(surf, SHADOW, p.move(0, 8), border_radius=24)
        pygame.draw.rect(surf, PANEL, p, border_radius=24)
        pygame.draw.rect(surf, PANEL_EDGE, p, width=3, border_radius=24)
        blit_text(surf, "QUIT GAME?", font(36 * s), WHITE, (p.centerx, p.y + int(p.h * 0.24)), shadow=SHADOW, off=3)
        blit_text(surf, "Are you sure you want to exit?", font(16 * s), TEXT_DIM, (p.centerx, p.y + int(p.h * 0.42)))
        for w in self.screens["quit"]:
            w.draw(surf)

    def _draw_title(self, surf):
        s = self.s
        fnt = font(170 * s)
        letters = [("K", YELLOW), ("-", PINK), ("7", CYAN)]
        gap = int(10 * s)
        widths = [fnt.size(ch)[0] for ch, _ in letters]
        x = self.cx - (sum(widths) + gap * (len(letters) - 1)) // 2
        top = int(self.H * 0.12)
        for i, (ch, col) in enumerate(letters):
            y = top + math.sin(self.t * 2.4 + i * 0.9) * 8 * s
            surf.blit(fnt.render(ch, True, SHADOW), (x, y + 14 * s))
            outline = fnt.render(ch, True, WHITE)
            r = max(3, int(5 * s))
            for dx, dy in ((-r, 0), (r, 0), (0, -r), (0, r), (-r, -r), (r, -r), (-r, r), (r, r)):
                surf.blit(outline, (x + dx, y + dy))
            surf.blit(fnt.render(ch, True, col), (x, y))
            x += widths[i] + gap
        # hàng khối nhảy dưới logo
        n, size = 5, int(36 * s)
        x0 = self.cx - (n * size + (n - 1) * int(8 * s)) // 2
        by = top + fnt.get_height() + int(6 * s)
        for i in range(n):
            bounce = abs(math.sin(self.t * 3 + i * 0.7)) * 14 * s
            draw_block(surf, (x0 + i * (size + int(8 * s)), by - bounce, size, size), BLOCK_COLORS[i], 8)
=======
    def _font(self, size):
        if size not in self._fonts:
            px_size = max(11, int(size * 0.66))
            self._fonts[size] = get_font(px_size, role = "ui")
        return self._fonts[size]

    def _build(self):
        W, items, snd = self.W, [], self.click_sound
        self.size_btns, self.first_btns, self.timer_btns = [], {}, []
>>>>>>> main

    def _draw_header(self, surf, text):
        s = self.s
        cy = int(self.H * 0.135)
        blit_text(surf, text, font(64 * s), WHITE, (self.cx, cy), shadow=SHADOW, off=int(6 * s))
        n, size = 5, int(14 * s)
        x0 = self.cx - (n * size + (n - 1) * 6) // 2
        for i in range(n):
            draw_block(surf, (x0 + i * (size + 6), cy + int(44 * s), size, size), BLOCK_COLORS[i], 4)

<<<<<<< HEAD
    def _draw_panel(self, surf):
        p = self.panel
        pygame.draw.rect(surf, SHADOW, p.move(0, 8), border_radius=24)
        pygame.draw.rect(surf, PANEL, p, border_radius=24)
        pygame.draw.rect(surf, PANEL_EDGE, p, width=3, border_radius=24)
        rh = p.h // 5
        for i in range(1, 5):
            y = p.y + i * rh
            pygame.draw.line(surf, PANEL_EDGE, (p.x + 22, y), (p.right - 22, y), 1)
=======
        def step(y, key, left_text="-", right_text="+"):
            minus = Button(left_text, 50, 50, (W - 210, y), ORANGE, size_text=36, sound=snd)
            plus = Button(right_text, 50, 50, (W - 80, y), GREEN, size_text=36, sound=snd)
            items.extend([(minus, lambda: self.change(key, -1)), (plus, lambda: self.change(key, 1))])
            return [minus, plus]
>>>>>>> main

    def draw(self):
        surf = self.screen
        self.bg.draw(surf)
        if self.state == "start":
            self._draw_title(surf)
        else:
            self._draw_header(surf, HEADERS[self.state])
        if self.state == "custom":
            self._draw_panel(surf)
        for w in self.screens[self.state]:
            w.draw(surf)
        if self.confirm:
            self._draw_quit(surf)
        if self.fade > 0:
            self.veil.set_alpha(int(255 * self.fade))
            surf.blit(self.veil, (0, 0))

    def run(self):
        while self.running:
            dt = min(self.clock.tick(60) / 1000.0, 0.05)
            surf = pygame.display.get_surface()
            if surf is not None:
                self.screen = surf
                if surf.get_size() != (self.W, self.H):  # cửa sổ bị đổi kích thước
                    self.bg.resize(surf.get_size())
                    self._build()
            for e in pygame.event.get():
                if e.type == pygame.QUIT:
                    return None
                self.handle(e)
            self.update(dt)
            self.draw()
            pygame.display.flip()
        return self.result

<<<<<<< HEAD

def run_menu(screen=None, clock=None):
    """Chạy menu, trả về dict cấu hình (xem docstring đầu file) hoặc None nếu thoát."""
    if screen is None:
        pygame.init()
        screen = pygame.display.set_mode((540, 720), pygame.RESIZABLE)
        pygame.display.set_caption("K-7")
    return Menu(screen, clock).run()
=======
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
>>>>>>> main


if __name__ == "__main__":
    cfg = run_menu()
    print("Cấu hình trả về:", cfg)
    pygame.quit()
