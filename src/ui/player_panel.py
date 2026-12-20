import math
import os
import random

import pygame

try:
    from .font_manager import get_compatible_font, get_font
except ImportError:
    from src.ui.font_manager import get_compatible_font, get_font

SS = 4          # độ phóng khi dựng hình tĩnh (để mép mịn, không nhòe)
LIVE_SS = 3     # độ phóng cho viền đếm giờ (vẽ lại mỗi frame)


def mix(a, b, t):
    return tuple(int(p + (q - p) * t + 0.5) for p, q in zip(a, b))


def new_surface(w, h, color=(0, 0, 0)):
    surf = pygame.Surface((w, h), pygame.SRCALPHA)
    surf.fill((*color, 0))
    return surf


def rect_mask(w, h, radius, border=0):
    """Hình chữ nhật bo góc màu trắng, mép mịn. border > 0: chỉ lấy viền."""
    hi = new_surface(w * SS, h * SS, (255, 255, 255))
    area = hi.get_rect()
    pygame.draw.rect(hi, (255, 255, 255, 255), area, border_radius=int(radius * SS))
    if border:
        t = int(border * SS)
        pygame.draw.rect(hi, (255, 255, 255, 0), area.inflate(-2 * t, -2 * t),
                         border_radius=max(0, int(radius * SS) - t))
    return pygame.transform.smoothscale(hi, (w, h))


def circle_mask(radius, border=0):
    size = 2 * math.ceil(radius) + 2
    hi = new_surface(size * SS, size * SS, (255, 255, 255))
    center = (size * SS / 2, size * SS / 2)
    pygame.draw.circle(hi, (255, 255, 255, 255), center, radius * SS)
    if border:
        pygame.draw.circle(hi, (255, 255, 255, 0), center, (radius - border) * SS)
    return pygame.transform.smoothscale(hi, (size, size))


def tint(mask, color):
    """Tô màu (RGB / RGBA) lên mặt nạ trắng."""
    out = mask.copy()
    rgba = tuple(color) if len(color) == 4 else (*color, 255)
    out.fill(rgba, special_flags=pygame.BLEND_RGBA_MULT)
    return out


def stamp(target, sprite, center):
    target.blit(sprite, sprite.get_rect(center=(round(center[0]), round(center[1]))))


def soft_rect(target, rect, radius, color, strength, spread, sigma, inset=0):
    """Bóng đổ / ánh sáng mờ dần ra ngoài."""
    layer = new_surface(*target.get_size(), color)
    for d in range(spread, -inset - 1, -1):
        alpha = strength * math.exp(-(max(d + inset, 0) / sigma) ** 2)
        pygame.draw.rect(layer, (*color, int(alpha * 255)), rect.inflate(2 * d, 2 * d),
                         border_radius=max(0, radius + d))
    target.blit(layer, (0, 0))


def rounded_rect_path(x, y, w, h, r, step):
    """Các điểm cách đều trên viền chữ nhật bo góc.
    Bắt đầu ở giữa cạnh trên, đi theo chiều kim đồng hồ."""
    half_top = w / 2 - r
    side_w, side_h = w - 2 * r, h - 2 * r
    arc = math.pi * r / 2

    def line(x0, y0, x1, y1):
        return (math.hypot(x1 - x0, y1 - y0),
                lambda t: (x0 + (x1 - x0) * t, y0 + (y1 - y0) * t))

    def corner(cx, cy, start):
        return (arc,
                lambda t: (cx + r * math.cos(start + t * math.pi / 2),
                           cy + r * math.sin(start + t * math.pi / 2)))

    segments = [
        line(x + w / 2, y, x + w / 2 + half_top, y),
        corner(x + w - r, y + r, -math.pi / 2),
        line(x + w, y + r, x + w, y + r + side_h),
        corner(x + w - r, y + h - r, 0),
        line(x + r + side_w, y + h, x + r, y + h),
        corner(x + r, y + h - r, math.pi / 2),
        line(x, y + h - r, x, y + r),
        corner(x + r, y + r, math.pi),
        line(x + r, y, x + w / 2, y),
    ]

    total = sum(length for length, _ in segments)
    count = math.ceil(total / step)
    points, index, passed = [], 0, 0.0
    for k in range(count + 1):
        dist = total * k / count
        while index < len(segments) - 1 and dist > passed + segments[index][0]:
            passed += segments[index][0]
            index += 1
        length, at = segments[index]
        points.append(at((dist - passed) / length if length else 0))
    return points


# =====================================================================
#  Nút UNDO / REDO
# =====================================================================
def arrow_icon(size, flip=False):
    """Icon mũi tên quay đầu (↶). flip=True cho REDO."""
    s = size * SS
    hi = new_surface(s, s, (255, 255, 255))
    cx, cy, r, w = s * 0.5, s * 0.52, s * 0.30, s * 0.11

    pts = [(cx + r, cy + r * 0.85), (cx + r, cy)]
    pts += [(cx + r * math.cos(math.pi * k / 40), cy - r * math.sin(math.pi * k / 40))
            for k in range(1, 40)]
    pts += [(cx - r, cy), (cx - r, cy + r * 0.3)]

    # nét vẽ liền mạch: rải đều các chấm tròn dọc đường đi
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        steps = max(1, int(math.hypot(x1 - x0, y1 - y0) / (w * 0.25)))
        for k in range(steps + 1):
            t = k / steps
            pygame.draw.circle(hi, (255, 255, 255, 255),
                               (x0 + (x1 - x0) * t, y0 + (y1 - y0) * t), w / 2)

    # đầu mũi tên chỉ xuống
    hx, hy = cx - r, cy + r * 0.3
    pygame.draw.polygon(hi, (255, 255, 255, 255),
                        [(hx - w * 1.8, hy), (hx + w * 1.8, hy), (hx, hy + w * 2.4)])

    icon = pygame.transform.smoothscale(hi, (size, size))
    return pygame.transform.flip(icon, True, False) if flip else icon


class ActionButton:
    BASE = (31, 36, 56)
    HOVER = (42, 49, 78)
    PRESS = (22, 26, 42)
    OFF = (26, 30, 46)
    EDGE = (62, 70, 102)
    TEXT = (176, 183, 210)
    PAD = 20
    RADIUS = 14

    def __init__(self, label, size, topleft, accent, font, flip=False):
        w, h = size
        self.rect = pygame.Rect(topleft, size)
        self.accent = accent
        self.enabled = True
        self.hover = 0.0
        self.press = 0.0
        self._down = False

        self.body = rect_mask(w, h, self.RADIUS)
        self.edge = rect_mask(w, h, self.RADIUS, border=1.5)

        area = pygame.Rect(self.PAD, self.PAD, w, h)
        big = (w + 2 * self.PAD, h + 2 * self.PAD)
        self.shadow = new_surface(*big)
        soft_rect(self.shadow, area.move(0, 4), self.RADIUS, (0, 0, 0), 0.35, 12, 7, inset=2)
        self.glow = new_surface(*big, (255, 255, 255))
        soft_rect(self.glow, area, self.RADIUS, (255, 255, 255), 0.40, 16, 8)

        # nội dung (icon + chữ) dựng một lần, màu trắng để tô lại mỗi frame
        icon = arrow_icon(22, flip)
        text = font.render(label, False, (255, 255, 255))
        gap = 8
        parts = [text, icon] if flip else [icon, text]
        content = new_surface(icon.get_width() + gap + text.get_width(),
                              max(icon.get_height(), text.get_height()))
        x = 0
        for part in parts:
            content.blit(part, (x, (content.get_height() - part.get_height()) // 2))
            x += part.get_width() + gap
        self.content = content

    def set_enabled(self, value):
        self.enabled = bool(value)

    def handle_event(self, event):
        """Trả về True khi người dùng vừa bấm xong nút."""
        if not self.enabled:
            self._down = False
            return False
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            self._down = self.rect.collidepoint(event.pos)
        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            fired = self._down and self.rect.collidepoint(event.pos)
            self._down = False
            return fired
        return False

    is_clicked = handle_event   # tên dự phòng

    def draw(self, screen, dt):
        over = self.enabled and self.rect.collidepoint(pygame.mouse.get_pos())
        down = over and pygame.mouse.get_pressed()[0]
        ease = min(1.0, 1 - math.exp(-dt * 14))
        self.hover += ((1.0 if over else 0.0) - self.hover) * ease
        self.press += ((1.0 if down else 0.0) - self.press) * min(1.0, ease * 1.6)

        h, p = self.hover, self.press
        rect = self.rect.move(0, round(2 * p))        # bấm thì lún xuống
        origin = (self.rect.x - self.PAD, self.rect.y - self.PAD)

        screen.blit(self.shadow, origin)
        if h > 0.01:
            glow = tint(self.glow, self.accent)
            glow.set_alpha(int(255 * h))
            screen.blit(glow, origin)

        if self.enabled:
            body = mix(mix(self.BASE, self.HOVER, h), self.PRESS, p * 0.7)
            edge = mix(self.EDGE, self.accent, h)
            text = mix(self.TEXT, (255, 255, 255), h)
        else:
            body, edge, text = self.OFF, mix(self.EDGE, self.OFF, 0.5), (84, 91, 120)

        screen.blit(tint(self.body, body), rect)
        screen.blit(tint(self.edge, edge), rect)
        screen.blit(tint(self.content, text), self.content.get_rect(center=rect.center))


# =====================================================================
#  Panel người chơi
# =====================================================================
class PlayerPanel:
    X_COLOR = (255, 88, 112)
    O_COLOR = (72, 166, 255)
    ACTIVE_COLOR = (64, 214, 120)     # xanh lá khi đến lượt
    WARN_COLOR = (255, 196, 40)
    DANGER_COLOR = (255, 58, 76)

    TEXT_COLOR = (244, 246, 255)

    CARD_H = 92
    CARD_RADIUS = 18
    PAD = 30          # chừa chỗ cho bóng và ánh sáng quanh thẻ
    BORDER = 8        # độ dày viền đếm giờ
    GLOW = 18         # độ lan của ánh sáng quanh viền

    # Cấu hình ký hiệu trong avatar, dùng cùng cách render với Renderer
    SYMBOL_FONT_NAMES = ["segoeuisymbol", "dejavusans", "applesymbols",
                         "arialunicodems", "freesans"]
    X_CHAR = "✕"
    O_CHAR = "○"
    SYMBOL_FONT_SIZE = 40
    SYMBOL_THICKNESS = 2

    def __init__(self, name1="Player 1", name2="Player 2", board_left=300,
                 screen_height=800, turn_time=10.0, loop=True, scores=None):
        self.names = (name1, name2)
        self.symbols = ("X", "O")
        self.colors = (self.X_COLOR, self.O_COLOR)
        if scores is None:
            self.scores = [(0, 0, 0), (0, 0, 0)]
        else:
            self.scores = [tuple(scores[0]), tuple(scores[1])]
        self.center_x = max(100, (board_left - 10) // 2)
        self.center_y = screen_height // 2
        self.card_w = max(180, min(260, board_left - 36))

        self.score_font = get_font(15, role="ui")

        self._xo_font_path = self._find_xo_font_path()
        self._xo_font = self._get_xo_font(self.SYMBOL_FONT_SIZE)
        self._symbol_cache = {}
        self.x_char = self.X_CHAR if self._has_glyph(self._xo_font, self.X_CHAR) else "X"
        self.o_char = self.O_CHAR if self._has_glyph(self._xo_font, self.O_CHAR) else "O"

        self.turn_time = turn_time
        self.loop = loop          # True: hết giờ tự đếm lại
        self.current = 0          # 0: người chơi 1 (X), 1: người chơi 2 (O)

        self._build_cards()
        self._build_timer_border()

        self.level = [1.0, 0.0]   # độ "sáng" của mỗi thẻ, để chuyển lượt mượt
        self.ring_color = list(self.ACTIVE_COLOR)
        self.sparks = []          # tia lửa: [x, y, vx, vy, tuổi, tuổi thọ]
        self.spark_wait = 0.0
        self.last_frame = pygame.time.get_ticks()
        self.reset_timer()

        btn_w, btn_h, gap = 112, 44, 16
        btn_y = self.center_y + 250
        undo_x = self.center_x - btn_w - gap // 2
        redo_x = self.center_x + gap // 2
        btn_font = get_font(13, role="ui")
        accent = (110, 124, 235)
        self.undo_button = ActionButton("UNDO", (btn_w, btn_h), (undo_x, btn_y),
                                        accent, btn_font)
        self.redo_button = ActionButton("REDO", (btn_w, btn_h), (redo_x, btn_y),
                                        accent, btn_font, flip=True)

    # ---------------- Font và ký hiệu X/O trong avatar ----------------
    def _find_xo_font_path(self):
        try:
            if os.path.exists("DejaVuSans.ttf"):
                return "DejaVuSans.ttf"
            return pygame.font.match_font(self.SYMBOL_FONT_NAMES)
        except Exception:
            return None

    def _get_xo_font(self, size):
        try:
            return pygame.font.Font(self._xo_font_path, size)
        except Exception:
            self._xo_font_path = None
            return pygame.font.Font(None, size)

    @staticmethod
    def _has_glyph(font, ch):
        try:
            metrics = font.metrics(ch)
            return bool(metrics) and metrics[0] is not None
        except Exception:
            return False

    def _get_symbol(self, font, label, color, thickness):
        """Render ký hiệu và làm dày nét bằng cách blit nhiều lần, có cache."""
        key = (label, color, font.get_height(), thickness)
        cached = self._symbol_cache.get(key)
        if cached is not None:
            return cached

        if len(self._symbol_cache) > 64:
            self._symbol_cache.clear()

        base = font.render(label, True, color)
        if thickness <= 0:
            symbol = base
        else:
            width, height = base.get_size()
            symbol = pygame.Surface(
                (width + 2 * thickness, height + 2 * thickness),
                pygame.SRCALPHA
            )
            for dx in range(-thickness, thickness + 1):
                for dy in range(-thickness, thickness + 1):
                    if dx * dx + dy * dy <= thickness * thickness:
                        symbol.blit(base, (thickness + dx, thickness + dy))

        bound = symbol.get_bounding_rect()
        if bound.width == 0 or bound.height == 0:
            bound = symbol.get_rect()

        result = (symbol, bound)
        self._symbol_cache[key] = result
        return result

    def _stamp_symbol(self, target, label, color, center):
        symbol, bound = self._get_symbol(
            self._xo_font, label, color, self.SYMBOL_THICKNESS
        )
        target.blit(
            symbol,
            (round(center[0] - bound.centerx),
             round(center[1] - bound.centery))
        )

    # ---------------- Điều khiển (để tích hợp sau) ----------------
    def reset_timer(self):
        self.start_ticks = pygame.time.get_ticks()

    def switch_turn(self):
        self.current = 1 - self.current
        self.sparks.clear()
        self.reset_timer()

    def time_left(self):
        if self.turn_time is None:
            return None
        elapsed = (pygame.time.get_ticks() - self.start_ticks) / 1000
        if self.loop:
            elapsed %= self.turn_time
        return max(0.0, self.turn_time - elapsed)

    def is_time_up(self):
        # chỉ có ý nghĩa khi loop=False
        left = self.time_left()
        return left is not None and left <= 0

    # ---------------- Dựng sẵn hình tĩnh (chỉ chạy 1 lần) ----------------
    def _build_cards(self):
        size = (self.card_w + self.PAD * 2, self.CARD_H + self.PAD * 2)
        body_rect = pygame.Rect(self.PAD, self.PAD, self.card_w, self.CARD_H)
        radius = self.CARD_RADIUS
        body = rect_mask(self.card_w, self.CARD_H, radius)
        border = rect_mask(self.card_w, self.CARD_H, radius, border=1.5)
        track = rect_mask(self.card_w, self.CARD_H, radius, border=self.BORDER)
        self.active_border = track
        avatar = (self.PAD + 46, size[1] // 2)
        # hình trắng, tô màu mỗi frame theo thời gian còn lại
        self.avatar_ring = circle_mask(30, border=3)
        self.avatar_offset = (46 - self.card_w / 2, 0)
        self.body_mask = body
        self.glow = new_surface(*size, (255, 255, 255))
        soft_rect(self.glow, body_rect, radius, (255, 255, 255), 0.30, 24, 11)
        # khoét phần trong thẻ để ánh sáng chỉ nằm bên ngoài
        self.glow.blit(tint(body, (0, 0, 0, 255)), body_rect, special_flags=pygame.BLEND_RGBA_SUB)

        self.cards = []
        for i, color in enumerate(self.colors):
            pair = []
            for active in (False, True):
                surf = new_surface(*size)
                soft_rect(surf, body_rect.move(0, 4), radius, (0, 0, 0), 0.30, 16, 8, inset=2)

                surf.blit(tint(body, (31, 36, 56)), body_rect)
                if active:
                    # rãnh tối, viền đếm giờ chạy đè lên trên
                    surf.blit(tint(track, (20, 24, 40)), body_rect)
                else:
                    surf.blit(tint(border, (62, 70, 102)), body_rect)

                # avatar: hình tròn phẳng + viền, bên trong là X hoặc O
                if not active:
                    stamp(surf, tint(circle_mask(30, border=2), (70, 78, 112)), avatar)
                stamp(surf, tint(circle_mask(28), (24, 28, 44)), avatar)

                symbol_color = color if active else mix(color, (45, 50, 74), 0.45)
                label = self.x_char if i == 0 else self.o_char
                self._stamp_symbol(surf, label, symbol_color, avatar)

                self._card_text(surf, i, active)
                pair.append(surf)
            self.cards.append(pair)

    def set_scores(self, scores):
        new_scores = [tuple(scores[0]), tuple(scores[1])]
        if new_scores != self.scores:
            self.scores = new_scores
            self._build_cards()

    def _card_text(self, surf, index, active):
        left = self.PAD + 88
        max_w = self.card_w - 100
        label = self.names[index]
        name_font = get_compatible_font(label, 15, role="ui")
        if name_font.size(label)[0] > max_w:
            while label and name_font.size(label + "...")[0] > max_w:
                label = label[:-1]
            label += "..."
        text = name_font.render(label, False,
                                self.TEXT_COLOR if active else (176, 183, 210))
        mid = surf.get_height() // 2
        surf.blit(text, text.get_rect(midleft=(left, mid - 15)))
        self._card_score(surf, (left, mid + 17), active, self.scores[index])

    def _card_score(self, surf, midleft, active, score=(0, 0, 0)):
        """Dòng W/L/D (xanh / đỏ / vàng)."""
        wins, losses, draws = score
        parts = ((str(wins), self.ACTIVE_COLOR), ("/", (128, 136, 168)),
                 (str(losses), self.DANGER_COLOR), ("/", (128, 136, 168)),
                 (str(draws), self.WARN_COLOR))
        x, y = midleft
        for char, color in parts:
            if not active:      # thẻ chờ lượt thì màu dịu đi
                color = mix(color, (45, 50, 74), 0.35)
            image = self.score_font.render(char, False, color)
            surf.blit(image, image.get_rect(midleft=(x, y)))
            x += image.get_width() + 5

    def _build_timer_border(self):
        s = LIVE_SS
        half = self.BORDER / 2
        # đường tâm của viền, nằm gọn bên trong thẻ
        self.path = rounded_rect_path(
            half * s, half * s,
            (self.card_w - self.BORDER) * s, (self.CARD_H - self.BORDER) * s,
            (self.CARD_RADIUS - half) * s, step=2)
        self.live_layer = new_surface(self.card_w * s, self.CARD_H * s)

        # một đốm sáng mờ dần, đóng dọc theo viền để tạo quầng neon
        g = self.GLOW
        self.spot = new_surface(2 * g + 1, 2 * g + 1, (255, 255, 255))
        for y in range(2 * g + 1):
            for x in range(2 * g + 1):
                d = max(0.0, math.hypot(x - g, y - g) - self.BORDER / 2)
                fade = max(0.0, 1 - d / (g - self.BORDER / 2))
                self.spot.set_at((x, y), (255, 255, 255, int(170 * fade ** 2)))
        self.spark_dot = circle_mask(2)
        self.heads = []
        self.glow_layer = new_surface(self.card_w + 2 * self.PAD,
                                      self.CARD_H + 2 * self.PAD)

    # ---------------- Vẽ mỗi frame ----------------
    def draw(self, screen, turn_info=None):
        if turn_info is not None:
            player, left = turn_info
            self.current = 0 if player == 1 else 1
            left = None if left is None else max(0.0, float(left))
        else:
            left = self.time_left()

        now = pygame.time.get_ticks()
        dt = min(0.1, (now - self.last_frame) / 1000)
        self.last_frame = now
        ease = 1 - math.exp(-dt * 12)

        if self.turn_time is None or left is None:
            goal = self.ACTIVE_COLOR
        else:
            goal = self._time_color(left / self.turn_time)
        self.ring_color = [c + (g - c) * ease for c, g in zip(self.ring_color, goal)]
        color = tuple(int(c + 0.5) for c in self.ring_color)

        for i, offset in enumerate((-170, 170)):
            target = 1.0 if i == self.current else 0.0
            self.level[i] += (target - self.level[i]) * ease
            center = (self.center_x, self.center_y + offset)
            self._draw_card(screen, i, center, color)
            if i == self.current:
                if self.turn_time is None or left is None:
                    self.heads = []
                    self.sparks.clear()
                    border = tint(self.active_border, (*color, int(255 * self.level[i])))
                    stamp(screen, border, center)
                else:
                    self._draw_timer_border(screen, center, left, color, self.level[i])
                    self._draw_sparks(screen, center, color, dt)

        self.undo_button.draw(screen, dt)
        self.redo_button.draw(screen, dt)

    def _time_color(self, ratio):
        """Xanh lá -> vàng (còn một nửa) -> đỏ (sắp hết)."""
        if ratio >= 0.5:
            return mix(self.WARN_COLOR, self.ACTIVE_COLOR, min(1.0, (ratio - 0.5) / 0.3))
        return mix(self.DANGER_COLOR, self.WARN_COLOR, max(0.0, (ratio - 0.2) / 0.3))

    def _draw_card(self, screen, i, center, color):
        level = self.level[i]
        idle, active = self.cards[i]
        rect = idle.get_rect(center=center)

        glow = tint(self.glow, color)
        glow.set_alpha(int(255 * level))
        screen.blit(glow, rect)

        screen.blit(idle, rect)
        active.set_alpha(int(255 * level))
        screen.blit(active, rect)

        wash = tint(self.body_mask, (*color, int(24 * level)))
        stamp(screen, wash, center)
        ring = tint(self.avatar_ring, (*color, int(255 * level)))
        stamp(screen, ring, (center[0] + self.avatar_offset[0], center[1]))

    def _draw_timer_border(self, screen, center, left, color, level):
        ratio = min(1.0, left / self.turn_time)
        if ratio <= 0.001:
            self.heads = []
            return

        # 1.5 giây cuối: nhấp nháy theo nhịp
        pulse = 1.0
        if left <= 1.5:
            pulse = 0.65 + 0.35 * math.cos(pygame.time.get_ticks() / 1000 * 6 * math.pi)

        # hai đầu lửa cháy từ giữa cạnh trên, xuống hai bên, gặp nhau ở cạnh dưới
        points = self._remaining_path(ratio)

        # 1) quầng sáng
        halo = self.glow_layer
        halo.fill((255, 255, 255, 0))
        shift = self.PAD - self.GLOW
        for x, y in points[::3] + [points[-1]]:
            halo.blit(self.spot, (round(x / LIVE_SS) + shift, round(y / LIVE_SS) + shift),
                      special_flags=pygame.BLEND_RGBA_MAX)
        stamp(screen, tint(halo, (*color, int(255 * level * pulse))), center)

        # 2) thân viền: dải đa giác liền mạch nên góc bo tròn mịn
        live = self.live_layer
        live.fill((*color, 0))   # cùng màu với nét vẽ để mép không bị viền tối
        brush = self.BORDER * LIVE_SS / 2
        self._draw_strip(live, color, points, brush)

        # lõi sáng, càng gần đầu lửa càng trắng
        n = len(points)
        for k, point in enumerate(points):
            heat = max(0.0, 1 - min(k, n - 1 - k) / 45)
            core = mix(color, (255, 255, 255), 0.35 + 0.65 * heat)
            pygame.draw.circle(live, core, point, brush * (0.32 + 0.4 * heat))

        small = pygame.transform.smoothscale(live, (self.card_w, self.CARD_H))
        small.set_alpha(int(255 * level))
        stamp(screen, small, center)

        # 3) hai đầu lửa
        flicker = random.uniform(0.75, 1.0)
        for x, y in (points[0], points[-1]):
            head = (center[0] - self.card_w / 2 + x / LIVE_SS,
                    center[1] - self.CARD_H / 2 + y / LIVE_SS)
            stamp(screen, tint(self.spot, (255, 255, 255, int(255 * level * flicker))), head)

        self.heads = [(x / LIVE_SS - self.card_w / 2, y / LIVE_SS - self.CARD_H / 2)
                      for x, y in (points[0], points[-1])]

    def _remaining_path(self, ratio):
        """Đoạn viền chưa cháy, đối xứng qua trục dọc; hai đầu được nội suy
        để chuyển động không bị giật."""
        last = len(self.path) - 1
        cut = (1.0 - min(1.0, ratio)) * last / 2

        def at(pos):
            i = min(int(pos), last - 1)
            f = pos - i
            (x0, y0), (x1, y1) = self.path[i], self.path[i + 1]
            return (x0 + (x1 - x0) * f, y0 + (y1 - y0) * f)

        middle = self.path[int(cut) + 1:math.ceil(last - cut)]
        return [at(cut)] + middle + [at(last - cut)]

    @staticmethod
    def _draw_strip(surf, color, points, half):
        left_side, right_side = [], []
        n = len(points)
        for k, (x, y) in enumerate(points):
            ax, ay = points[max(0, k - 2)]
            bx, by = points[min(n - 1, k + 2)]
            length = math.hypot(bx - ax, by - ay) or 1
            nx, ny = -(by - ay) / length * half, (bx - ax) / length * half
            left_side.append((x + nx, y + ny))
            right_side.append((x - nx, y - ny))
        if n > 2:
            pygame.draw.polygon(surf, color, left_side + right_side[::-1])
        for end in (points[0], points[-1]):
            pygame.draw.circle(surf, color, end, half)

    def _draw_sparks(self, screen, center, color, dt):
        self.spark_wait += dt
        while self.spark_wait >= 0.035:
            self.spark_wait -= 0.035
            for x, y in self.heads:
                angle = random.uniform(0, 2 * math.pi)
                speed = random.uniform(18, 60)
                self.sparks.append([x, y, math.cos(angle) * speed,
                                    math.sin(angle) * speed, 0.0,
                                    random.uniform(0.25, 0.55)])

        alive = []
        for p in self.sparks:
            p[4] += dt
            if p[4] >= p[5]:
                continue
            p[3] += 90 * dt          # rơi nhẹ xuống
            p[0] += p[2] * dt
            p[1] += p[3] * dt
            fade = 1 - p[4] / p[5]
            dot = tint(self.spark_dot, (*mix(color, (255, 255, 255), fade), int(255 * fade)))
            stamp(screen, dot, (center[0] + p[0], center[1] + p[1]))
            alive.append(p)
        self.sparks = alive


# =====================================================================
#  Chạy trực tiếp file này để xem thử. SPACE: đổi lượt
# =====================================================================
if __name__ == "__main__":
    import sys

    if sys.platform == "win32":
        # không cho Windows tự phóng to cửa sổ (nguyên nhân gây nhoè / răng cưa)
        import ctypes
        ctypes.windll.user32.SetProcessDPIAware()

    pygame.init()
    window = pygame.display.set_mode((300, 800))
    pygame.display.set_caption("PlayerPanel demo")
    clock = pygame.time.Clock()
    panel = PlayerPanel()

    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
                panel.switch_turn()
            if panel.undo_button.handle_event(event):
                print("UNDO")
            if panel.redo_button.handle_event(event):
                print("REDO")

        window.fill((17, 20, 33))
        panel.draw(window)
        pygame.display.flip()
        clock.tick(60)

    pygame.quit()