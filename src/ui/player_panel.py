import math
import os

import pygame

SS = 4          # độ phóng khi dựng hình tĩnh (để mép mịn, không nhòe)
LIVE_SS = 3     # độ phóng cho vòng đếm giờ (vẽ lại mỗi frame)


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


def polar(center, radius, turn):
    """turn tính theo số vòng: 0 ở hướng 12 giờ, quay theo chiều kim đồng hồ."""
    a = turn * 2 * math.pi
    return (center[0] + radius * math.sin(a), center[1] - radius * math.cos(a))


# =====================================================================
#  Panel người chơi
# =====================================================================
class PlayerPanel:
    X_COLOR = (255, 88, 112)
    O_COLOR = (72, 166, 255)
    ACTIVE_COLOR = (64, 214, 120)     # xanh lá khi đến lượt
    WARN_COLOR = (255, 184, 56)

    TEXT_COLOR = (244, 246, 255)
    MUTED_COLOR = (128, 136, 168)

    CARD_H = 92
    PAD = 30          # chừa chỗ cho bóng và ánh sáng quanh thẻ
    TIMER = 200       # kích thước khung vòng đếm giờ
    RING_R = 72       # bán kính vòng đếm
    RING_HALF = 5     # nửa độ dày vòng đếm

    # Cấu hình ký hiệu trong avatar, dùng cùng cách render với Renderer
    SYMBOL_FONT_NAMES = ["segoeuisymbol", "dejavusans", "applesymbols",
                         "arialunicodems", "freesans"]
    X_CHAR = "✕"
    O_CHAR = "○"
    SYMBOL_FONT_SIZE = 40
    SYMBOL_THICKNESS = 2

    def __init__(self, name1="Player 1", name2="Player 2", board_left=300,
                 screen_height=800, turn_time=5.0, loop=True):
        self.names = (name1, name2)
        self.symbols = ("X", "O")
        self.colors = (self.X_COLOR, self.O_COLOR)
        self.center_x = max(100, (board_left - 10) // 2)
        self.center_y = screen_height // 2
        self.card_w = max(180, min(260, board_left - 36))

        fonts = "segoeui,arial,dejavusans"   # có đủ dấu tiếng Việt
        self.name_font = pygame.font.SysFont(fonts, 23, bold=True)
        self.small_font = pygame.font.SysFont(fonts, 14)
        self.time_font = pygame.font.SysFont(fonts, 56, bold=True)
        self.unit_font = pygame.font.SysFont(fonts, 12, bold=True)

        self._xo_font_path = self._find_xo_font_path()
        self._xo_font = self._get_xo_font(self.SYMBOL_FONT_SIZE)
        self._symbol_cache = {}
        self.x_char = self.X_CHAR if self._has_glyph(self._xo_font, self.X_CHAR) else "X"
        self.o_char = self.O_CHAR if self._has_glyph(self._xo_font, self.O_CHAR) else "O"

        self.turn_time = turn_time
        self.loop = loop          # True: hết giờ tự đếm lại
        self.current = 0          # 0: người chơi 1 (X), 1: người chơi 2 (O)

        self._build_cards()
        self._build_timer()

        self.level = [1.0, 0.0]   # độ "sáng" của mỗi thẻ, để chuyển lượt mượt
        self.ring_color = list(self.ACTIVE_COLOR)
        self.last_frame = pygame.time.get_ticks()
        self.reset_timer()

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
        self.reset_timer()

    def time_left(self):
        elapsed = (pygame.time.get_ticks() - self.start_ticks) / 1000
        if self.loop:
            elapsed %= self.turn_time
        return max(0.0, self.turn_time - elapsed)

    def is_time_up(self):
        # chỉ có ý nghĩa khi loop=False
        return self.time_left() <= 0

    # ---------------- Dựng sẵn hình tĩnh (chỉ chạy 1 lần) ----------------
    def _build_cards(self):
        size = (self.card_w + self.PAD * 2, self.CARD_H + self.PAD * 2)
        body_rect = pygame.Rect(self.PAD, self.PAD, self.card_w, self.CARD_H)
        body = rect_mask(self.card_w, self.CARD_H, 18)
        border = rect_mask(self.card_w, self.CARD_H, 18, border=1.5)
        avatar = (self.PAD + 46, size[1] // 2)
        green = self.ACTIVE_COLOR

        self.cards, self.glows = [], []
        for i, color in enumerate(self.colors):
            pair = []
            for active in (False, True):
                surf = new_surface(*size)
                soft_rect(surf, body_rect.move(0, 4), 18, (0, 0, 0), 0.30, 16, 8, inset=2)

                surf.blit(tint(body, (31, 36, 56)), body_rect)
                if active:
                    surf.blit(tint(body, (*green, 20)), body_rect)
                edge = (*green, 255) if active else (62, 70, 102, 255)
                surf.blit(tint(border, edge), body_rect)

                # avatar: hình tròn phẳng + viền, bên trong là X hoặc O
                ring = (*green, 255) if active else (70, 78, 112, 255)
                stamp(surf, tint(circle_mask(30, border=2), ring), avatar)
                stamp(surf, tint(circle_mask(28), (24, 28, 44)), avatar)

                symbol_color = color if active else mix(color, (45, 50, 74), 0.45)
                label = self.x_char if i == 0 else self.o_char
                self._stamp_symbol(surf, label, symbol_color, avatar)

                self._card_text(surf, i, active)
                pair.append(surf)
            self.cards.append(pair)

            glow = new_surface(*size)
            soft_rect(glow, body_rect, 18, green, 0.45, 24, 10)
            self.glows.append(glow)

    def _card_text(self, surf, index, active):
        left = self.PAD + 88
        max_w = self.card_w - 100
        label = self.names[index]
        if self.name_font.size(label)[0] > max_w:
            while label and self.name_font.size(label + "…")[0] > max_w:
                label = label[:-1]
            label += "…"
        text = self.name_font.render(label, True,
                                     self.TEXT_COLOR if active else (176, 183, 210))
        mid = surf.get_height() // 2
        surf.blit(text, text.get_rect(midleft=(left, mid)))

    def _build_timer(self):
        n = self.TIMER
        c = (n // 2, n // 2)
        base = new_surface(n, n)
        stamp(base, tint(circle_mask(88), (31, 36, 56)), c)
        # rãnh nền của vòng đếm
        stamp(base, tint(circle_mask(self.RING_R + self.RING_HALF,
                                     border=2 * self.RING_HALF), (20, 24, 40)), c)
        self.timer_base = base
        self.live_layer = new_surface(n * LIVE_SS, n * LIVE_SS)

    # ---------------- Vẽ mỗi frame ----------------
    def draw(self, screen, turn_info=None):
        if turn_info is not None:
            player, left = turn_info
            self.current = 0 if player == 1 else 1
            left = max(0.0, float(left))
        else:
            left = self.time_left()

        now = pygame.time.get_ticks()
        dt = min(0.1, (now - self.last_frame) / 1000)
        self.last_frame = now
        ease = 1 - math.exp(-dt * 12)

        for i, offset in enumerate((-170, 170)):
            target = 1.0 if i == self.current else 0.0
            self.level[i] += (target - self.level[i]) * ease
            self._draw_card(screen, i, (self.center_x, self.center_y + offset))

        goal = self.WARN_COLOR if left <= 2 else self.ACTIVE_COLOR
        self.ring_color = [c + (g - c) * ease for c, g in zip(self.ring_color, goal)]
        self._draw_timer(screen, (self.center_x, self.center_y), left)

    def _draw_card(self, screen, i, center):
        level = self.level[i]
        idle, active = self.cards[i]
        rect = idle.get_rect(center=center)

        self.glows[i].set_alpha(int(255 * level))
        screen.blit(self.glows[i], rect)

        screen.blit(idle, rect)
        active.set_alpha(int(255 * level))
        screen.blit(active, rect)

    def _draw_timer(self, screen, center, left):
        color = tuple(int(c + 0.5) for c in self.ring_color)
        ratio = left / self.turn_time

        s = LIVE_SS
        c = (self.TIMER / 2, self.TIMER / 2)
        hc = (c[0] * s, c[1] * s)
        radius, half = self.RING_R * s, self.RING_HALF * s
        live = self.live_layer
        live.fill((*color, 0))   # cùng màu với nét vẽ để mép không bị viền tối

        if ratio > 0.001:
            if ratio >= 0.999:
                pygame.draw.circle(live, color, hc, radius + half, int(2 * half))
            else:
                start = 1.0 - ratio
                steps = max(2, math.ceil(ratio * 120))
                turns = [start + ratio * k / steps for k in range(steps + 1)]
                outer = [polar(hc, radius + half, t) for t in turns]
                inner = [polar(hc, radius - half, t) for t in reversed(turns)]
                pygame.draw.polygon(live, color, outer + inner)
                for t in (start, 1.0):      # hai đầu bo tròn
                    pygame.draw.circle(live, color, polar(hc, radius, t), half)

        stamp(screen, self.timer_base, center)
        stamp(screen, pygame.transform.smoothscale(live, (self.TIMER, self.TIMER)), center)

        value = math.ceil(left - 1e-6)
        number = self.time_font.render(str(value), True, self.TEXT_COLOR)
        stamp(screen, number, (center[0], center[1] - 7))
        unit = self.unit_font.render("GIÂY", True, self.MUTED_COLOR)
        stamp(screen, unit, (center[0], center[1] + 28))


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

        window.fill((17, 20, 33))
        panel.draw(window)
        pygame.display.flip()
        clock.tick(60)

    pygame.quit()