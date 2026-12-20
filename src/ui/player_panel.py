import math
import random

import pygame

from src.ui.theme import (
    BLUE,
    GOLD,
    GREEN,
    O_COLOR,
    OUTLINE_DARK,
    PANEL_BG,
    PANEL_BORDER,
    PANEL_WELL,
    RED,
    TEXT_MUTED,
    TEXT_SOFT,
    TEXT_WHITE,
    X_COLOR,
    draw_pixel_badge,
    draw_pixel_piece,
    mix_color,
    render_pixel_text,
    shade_color,
)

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
        pygame.draw.rect(
            hi,
            (255, 255, 255, 0),
            area.inflate(-2 * t, -2 * t),
            border_radius=max(0, int(radius * SS) - t),
        )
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
        pygame.draw.rect(
            layer,
            (*color, int(alpha * 255)),
            rect.inflate(2 * d, 2 * d),
            border_radius=max(0, radius + d),
        )
    target.blit(layer, (0, 0))


def rounded_rect_path(x, y, w, h, r, step):
    """Các điểm cách đều trên viền chữ nhật bo góc.
    Bắt đầu ở giữa cạnh trên, đi theo chiều kim đồng hồ."""
    half_top = w / 2 - r
    side_w, side_h = w - 2 * r, h - 2 * r
    arc = math.pi * r / 2

    def line(x0, y0, x1, y1):
        return (
            math.hypot(x1 - x0, y1 - y0),
            lambda t: (x0 + (x1 - x0) * t, y0 + (y1 - y0) * t),
        )

    def corner(cx, cy, start):
        return (
            arc,
            lambda t: (cx + r * math.cos(start + t * math.pi / 2), cy + r * math.sin(start + t * math.pi / 2)),
        )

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
#  Nút UNDO / REDO (Block-Blast Pixel 3D)
# =====================================================================
def arrow_icon(size, flip=False):
    """Icon mũi tên pixel quay đầu (↶). flip=True cho REDO."""
    s = size * SS
    hi = new_surface(s, s, (255, 255, 255))
    cx, cy, r, w = s * 0.5, s * 0.52, s * 0.30, s * 0.12

    pts = [(cx + r, cy + r * 0.85), (cx + r, cy)]
    pts += [
        (cx + r * math.cos(math.pi * k / 40), cy - r * math.sin(math.pi * k / 40))
        for k in range(1, 40)
    ]
    pts += [(cx - r, cy), (cx - r, cy + r * 0.3)]

    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        steps = max(1, int(math.hypot(x1 - x0, y1 - y0) / (w * 0.25)))
        for k in range(steps + 1):
            t = k / steps
            pygame.draw.circle(
                hi,
                (255, 255, 255, 255),
                (x0 + (x1 - x0) * t, y0 + (y1 - y0) * t),
                w / 2,
            )

    hx, hy = cx - r, cy + r * 0.3
    pygame.draw.polygon(
        hi,
        (255, 255, 255, 255),
        [(hx - w * 1.8, hy), (hx + w * 1.8, hy), (hx, hy + w * 2.4)],
    )

    icon = pygame.transform.smoothscale(hi, (size, size))
    return pygame.transform.flip(icon, True, False) if flip else icon


class ActionButton:
    BASE = (48, 72, 168)
    HOVER = (66, 98, 212)
    PRESS = (34, 52, 128)
    OFF = (34, 42, 82)
    EDGE = (92, 124, 224)
    TEXT = (242, 246, 255)
    ELEVATE = 5
    RADIUS = 10

    def __init__(self, label, size, topleft, accent, font=None, flip=False):
        w, h = size
        self.rect = pygame.Rect(topleft, size)
        self.accent = accent
        self.enabled = True
        self.hover = 0.0
        self.press = 0.0
        self._down = False

        icon = arrow_icon(20, flip)
        text = render_pixel_text(label, 14, (255, 255, 255), role="ui", shadow_color=None)
        gap = 6
        parts = [text, icon] if flip else [icon, text]
        content = new_surface(
            icon.get_width() + gap + text.get_width(),
            max(icon.get_height(), text.get_height()),
        )
        x = 0
        for part in parts:
            content.blit(part, (x, (content.get_height() - part.get_height()) // 2))
            x += part.get_width() + gap
        self.content = content

    def set_enabled(self, value):
        self.enabled = bool(value)

    def handle_event(self, event):
        if not self.enabled:
            self._down = False
            return False
        click_rect = pygame.Rect(self.rect.x, self.rect.y, self.rect.width, self.rect.height + self.ELEVATE)
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            self._down = click_rect.collidepoint(event.pos)
        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            fired = self._down and click_rect.collidepoint(event.pos)
            self._down = False
            return fired
        return False

    is_clicked = handle_event

    def draw(self, screen, dt):
        click_rect = pygame.Rect(self.rect.x, self.rect.y, self.rect.width, self.rect.height + self.ELEVATE)
        over = self.enabled and click_rect.collidepoint(pygame.mouse.get_pos())
        down = over and pygame.mouse.get_pressed()[0]
        ease = min(1.0, 1 - math.exp(-dt * 16))
        self.hover += ((1.0 if over else 0.0) - self.hover) * ease
        self.press += ((1.0 if down else 0.0) - self.press) * min(1.0, ease * 1.8)

        h, p = self.hover, self.press
        y_shift = round(self.ELEVATE * p)
        top_rect = self.rect.move(0, y_shift)
        bot_rect = self.rect.move(0, self.ELEVATE)

        if self.enabled:
            body = mix(mix(self.BASE, self.HOVER, h), self.PRESS, p * 0.6)
            edge = mix(self.EDGE, self.accent, h)
            sh = shade_color(body, 0.54)
            text_col = mix(self.TEXT, (255, 255, 255), h)
        else:
            body, edge, sh, text_col = self.OFF, (58, 68, 114), (20, 26, 56), (112, 124, 170)

        frame = top_rect.union(bot_rect).inflate(4, 4)
        pygame.draw.rect(screen, OUTLINE_DARK, frame, border_radius=self.RADIUS + 2)
        pygame.draw.rect(screen, sh, bot_rect, border_radius=self.RADIUS)
        pygame.draw.rect(screen, body, top_rect, border_radius=self.RADIUS)

        if self.enabled:
            pygame.draw.rect(
                screen,
                mix(body, (255, 255, 255), 0.35),
                (top_rect.x + 6, top_rect.y + 3, top_rect.width - 12, 3),
                border_radius=1,
            )

        pygame.draw.rect(screen, edge, top_rect, width=2, border_radius=self.RADIUS)
        screen.blit(tint(self.content, text_col), self.content.get_rect(center=top_rect.center))


# =====================================================================
#  Panel người chơi
# =====================================================================
class PlayerPanel:
    X_COLOR = X_COLOR
    O_COLOR = O_COLOR
    ACTIVE_COLOR = GREEN
    WARN_COLOR = GOLD
    DANGER_COLOR = RED

    TEXT_COLOR = TEXT_WHITE

    CARD_H = 104
    CARD_RADIUS = 14
    PAD = 28
    BORDER = 7
    GLOW = 16

    def __init__(
        self,
        name1="Player 1",
        name2="Player 2",
        board_left=300,
        screen_height=800,
        turn_time=10.0,
        loop=True,
        scores=None,
        mode_label="CARO",
    ):
        self.names = (name1, name2)
        self.symbols = ("X", "O")
        self.colors = (self.X_COLOR, self.O_COLOR)
        self.mode_label = mode_label
        self.move_count = 0

        if scores is None:
            self.scores = [(0, 0, 0), (0, 0, 0)]
        else:
            self.scores = [tuple(scores[0]), tuple(scores[1])]

        self.center_x = max(140, (board_left - 12) // 2)
        self.screen_height = screen_height
        self.center_y = 370
        self.card_w = max(210, min(286, board_left - 34))

        self.turn_time = turn_time
        self.loop = loop
        self.current = 0

        self._build_cards()
        self._build_timer_border()

        self.level = [1.0, 0.0]
        self.ring_color = list(self.ACTIVE_COLOR)
        self.sparks = []
        self.spark_wait = 0.0
        self.last_frame = pygame.time.get_ticks()
        self.reset_timer()

        btn_w, btn_h, gap = 120, 44, 14
        btn_y = 588
        undo_x = max(16, self.center_x - btn_w - gap // 2)
        redo_x = undo_x + btn_w + gap
        accent = GOLD
        self.undo_button = ActionButton("UNDO", (btn_w, btn_h), (undo_x, btn_y), accent)
        self.redo_button = ActionButton("REDO", (btn_w, btn_h), (redo_x, btn_y), accent, flip=True)

    # ---------------- Điều khiển ----------------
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
        left = self.time_left()
        return left is not None and left <= 0

    # ---------------- Dựng sẵn hình tĩnh ----------------
    def _build_cards(self):
        size = (self.card_w + self.PAD * 2, self.CARD_H + self.PAD * 2)
        body_rect = pygame.Rect(self.PAD, self.PAD, self.card_w, self.CARD_H)
        radius = self.CARD_RADIUS
        body = rect_mask(self.card_w, self.CARD_H, radius)
        border = rect_mask(self.card_w, self.CARD_H, radius, border=2)
        track = rect_mask(self.card_w, self.CARD_H, radius, border=self.BORDER)
        self.active_border = track

        avatar_rect = pygame.Rect(self.PAD + 16, size[1] // 2 - 26, 52, 52)
        self.body_mask = body
        self.glow = new_surface(*size, (255, 255, 255))
        soft_rect(self.glow, body_rect, radius, (255, 255, 255), 0.30, 22, 10)
        self.glow.blit(tint(body, (0, 0, 0, 255)), body_rect, special_flags=pygame.BLEND_RGBA_SUB)

        self.cards = []
        for i, color in enumerate(self.colors):
            pair = []
            for active in (False, True):
                surf = new_surface(*size)
                soft_rect(surf, body_rect.move(0, 5), radius, (6, 9, 26), 0.45, 14, 7, inset=2)

                card_bg = PANEL_BG if active else (20, 26, 66)
                surf.blit(tint(body, card_bg), body_rect)

                # Glossy top highlight bar inside card
                if active:
                    pygame.draw.rect(
                        surf,
                        mix_color(card_bg, (255, 255, 255), 0.16),
                        (body_rect.x + 12, body_rect.y + 7, body_rect.width - 24, 4),
                        border_radius=2,
                    )
                    surf.blit(tint(track, (14, 18, 48)), body_rect)
                else:
                    surf.blit(tint(border, PANEL_BORDER), body_rect)

                # Pixel-art X/O tile avatar
                draw_pixel_piece(surf, avatar_rect, i + 1, alpha=255 if active else 145, show_tile=True, glow=active)

                self._card_text(surf, i, active)
                pair.append(surf)
            self.cards.append(pair)

    def set_scores(self, scores):
        new_scores = [tuple(scores[0]), tuple(scores[1])]
        if new_scores != self.scores:
            self.scores = new_scores
            self._build_cards()

    def set_move_count(self, count):
        self.move_count = int(count)

    def _card_text(self, surf, index, active):
        left = self.PAD + 78
        max_w = self.card_w - 92
        label = str(self.names[index])
        # Truncate safely to fit card width
        test_img = render_pixel_text(label, 15, TEXT_WHITE, role="ui", shadow_color=None)
        if test_img.get_width() > max_w:
            while len(label) > 1:
                label = label[:-1]
                w = render_pixel_text(label + "..", 15, TEXT_WHITE, role="ui", shadow_color=None).get_width()
                if w <= max_w:
                    label += ".."
                    break

        text = render_pixel_text(
            label,
            15,
            self.TEXT_COLOR if active else TEXT_SOFT,
            role="ui",
            shadow_color=OUTLINE_DARK,
            shadow_offset=(0, 2),
        )
        mid = surf.get_height() // 2
        surf.blit(text, text.get_rect(midleft=(left, mid - 18)))

        # W/L/D compact row
        self._card_score(surf, (left, mid + 18), active, self.scores[index])

    def _card_score(self, surf, midleft, active, score=(0, 0, 0)):
        """Dòng W / L / D (xanh / đỏ / vàng) theo phong cách pixel."""
        wins, losses, draws = score
        parts = (
            (f"{wins}W", GREEN),
            ("/", TEXT_MUTED),
            (f"{losses}L", RED),
            ("/", TEXT_MUTED),
            (f"{draws}D", GOLD),
        )
        x, y = midleft
        for char, color in parts:
            if not active:
                color = mix(color, (45, 54, 96), 0.35)
            image = render_pixel_text(char, 13, color, role="ui", shadow_color=OUTLINE_DARK, shadow_offset=(0, 1))
            surf.blit(image, image.get_rect(midleft=(x, y)))
            x += image.get_width() + 3

    def _build_timer_border(self):
        s = LIVE_SS
        half = self.BORDER / 2
        self.path = rounded_rect_path(
            half * s,
            half * s,
            (self.card_w - self.BORDER) * s,
            (self.CARD_H - self.BORDER) * s,
            (self.CARD_RADIUS - half) * s,
            step=2,
        )
        self.live_layer = new_surface(self.card_w * s, self.CARD_H * s)

        g = self.GLOW
        self.spot = new_surface(2 * g + 1, 2 * g + 1, (255, 255, 255))
        for y in range(2 * g + 1):
            for x in range(2 * g + 1):
                d = max(0.0, math.hypot(x - g, y - g) - self.BORDER / 2)
                fade = max(0.0, 1 - d / (g - self.BORDER / 2))
                self.spot.set_at((x, y), (255, 255, 255, int(170 * fade ** 2)))
        self.spark_dot = new_surface(5, 5, (255, 255, 255))
        pygame.draw.rect(self.spark_dot, (255, 255, 255, 255), (0, 0, 5, 5))
        self.heads = []
        self.glow_layer = new_surface(self.card_w + 2 * self.PAD, self.CARD_H + 2 * self.PAD)

    def _draw_match_header(self, screen):
        w = self.card_w
        header_rect = pygame.Rect(self.center_x - w // 2, 92, w, 58)
        draw_pixel_badge(screen, header_rect, bg=PANEL_WELL, border=PANEL_BORDER, radius=12)

        mode_surf = render_pixel_text(
            self.mode_label,
            12,
            GOLD,
            role="ui",
            shadow_color=OUTLINE_DARK,
            shadow_offset=(0, 2),
        )
        screen.blit(mode_surf, mode_surf.get_rect(center=(header_rect.centerx, header_rect.top + 18)))

        moves_surf = render_pixel_text(
            f"MOVES: {self.move_count}",
            12,
            TEXT_SOFT,
            role="ui",
            shadow_color=OUTLINE_DARK,
            shadow_offset=(0, 1),
        )
        screen.blit(moves_surf, moves_surf.get_rect(center=(header_rect.centerx, header_rect.top + 40)))

    def _draw_vs_badge(self, screen):
        vs_rect = pygame.Rect(self.center_x - 32, self.center_y - 18, 64, 36)
        draw_pixel_badge(screen, vs_rect, bg=(42, 60, 142), border=GOLD, radius=10)
        vs_surf = render_pixel_text("VS", 14, GOLD, role="title", shadow_color=OUTLINE_DARK, shadow_offset=(0, 2))
        screen.blit(vs_surf, vs_surf.get_rect(center=vs_rect.center))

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

        self._draw_match_header(screen)
        self._draw_vs_badge(screen)

        card_centers = (
            (self.center_x, 260),
            (self.center_x, 480),
        )

        for i, center in enumerate(card_centers):
            target = 1.0 if i == self.current else 0.0
            self.level[i] += (target - self.level[i]) * ease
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

                # Digital pixel countdown / TURN pill on top-right of active card
                badge_txt = "INF" if (self.turn_time is None or left is None) else f"{math.ceil(left)}s"
                pill = pygame.Rect(
                    center[0] + self.card_w // 2 - 64,
                    center[1] - self.CARD_H // 2 - 12,
                    58,
                    24,
                )
                draw_pixel_badge(screen, pill, bg=(20, 28, 72), border=color, radius=7)
                t_surf = render_pixel_text(badge_txt, 12, color, role="ui", shadow_color=OUTLINE_DARK, shadow_offset=(0, 1))
                screen.blit(t_surf, t_surf.get_rect(center=pill.center))

        self.undo_button.draw(screen, dt)
        self.redo_button.draw(screen, dt)

    def _time_color(self, ratio):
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

        wash = tint(self.body_mask, (*color, int(20 * level)))
        stamp(screen, wash, center)

    def _draw_timer_border(self, screen, center, left, color, level):
        ratio = min(1.0, left / self.turn_time)
        if ratio <= 0.001:
            self.heads = []
            return

        pulse = 1.0
        if left <= 1.5:
            pulse = 0.65 + 0.35 * math.cos(pygame.time.get_ticks() / 1000 * 6 * math.pi)

        points = self._remaining_path(ratio)

        halo = self.glow_layer
        halo.fill((255, 255, 255, 0))
        shift = self.PAD - self.GLOW
        for x, y in points[::3] + [points[-1]]:
            halo.blit(
                self.spot,
                (round(x / LIVE_SS) + shift, round(y / LIVE_SS) + shift),
                special_flags=pygame.BLEND_RGBA_MAX,
            )
        stamp(screen, tint(halo, (*color, int(255 * level * pulse))), center)

        live = self.live_layer
        live.fill((*color, 0))
        brush = self.BORDER * LIVE_SS / 2
        self._draw_strip(live, color, points, brush)

        n = len(points)
        for k, point in enumerate(points):
            heat = max(0.0, 1 - min(k, n - 1 - k) / 45)
            core = mix(color, (255, 255, 255), 0.35 + 0.65 * heat)
            pygame.draw.circle(live, core, point, brush * (0.32 + 0.4 * heat))

        small = pygame.transform.smoothscale(live, (self.card_w, self.CARD_H))
        small.set_alpha(int(255 * level))
        stamp(screen, small, center)

        flicker = random.uniform(0.75, 1.0)
        for x, y in (points[0], points[-1]):
            head = (
                center[0] - self.card_w / 2 + x / LIVE_SS,
                center[1] - self.CARD_H / 2 + y / LIVE_SS,
            )
            stamp(screen, tint(self.spot, (255, 255, 255, int(255 * level * flicker))), head)

        self.heads = [
            (x / LIVE_SS - self.card_w / 2, y / LIVE_SS - self.CARD_H / 2)
            for x, y in (points[0], points[-1])
        ]

    def _remaining_path(self, ratio):
        last = len(self.path) - 1
        cut = (1.0 - min(1.0, ratio)) * last / 2

        def at(pos):
            i = min(int(pos), last - 1)
            f = pos - i
            (x0, y0), (x1, y1) = self.path[i], self.path[i + 1]
            return (x0 + (x1 - x0) * f, y0 + (y1 - y0) * f)

        middle = self.path[int(cut) + 1 : math.ceil(last - cut)]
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
        while self.spark_wait >= 0.04:
            self.spark_wait -= 0.04
            for x, y in self.heads:
                angle = random.uniform(0, 2 * math.pi)
                speed = random.uniform(18, 60)
                self.sparks.append(
                    [
                        x,
                        y,
                        math.cos(angle) * speed,
                        math.sin(angle) * speed,
                        0.0,
                        random.uniform(0.25, 0.50),
                    ]
                )

        alive = []
        for p in self.sparks:
            p[4] += dt
            if p[4] >= p[5]:
                continue
            p[3] += 90 * dt
            p[0] += p[2] * dt
            p[1] += p[3] * dt
            fade = 1 - p[4] / p[5]
            dot = tint(self.spark_dot, (*mix(color, (255, 255, 255), fade), int(255 * fade)))
            stamp(screen, dot, (center[0] + p[0], center[1] + p[1]))
            alive.append(p)
        self.sparks = alive
