from pathlib import Path
import math
import random
import pygame


_ROOT_DIR = Path(__file__).resolve().parents[2]
_FONTS_DIR = _ROOT_DIR / "assets" / "fonts"

FONT_PATHS = {
    "title": str(_FONTS_DIR / "PressStart2P-Regular.ttf"),
    "ui": str(_FONTS_DIR / "Silkscreen-Bold.ttf"),
    "ui_reg": str(_FONTS_DIR / "Silkscreen-Regular.ttf"),
    "text": str(_FONTS_DIR / "VT323-Regular.ttf"),
}

# =====================================================================
#  Block Blast + Pixel Arcade Palette
# =====================================================================
BG_TOP = (24, 34, 92)
BG_MID = (18, 26, 72)
BG_BOT = (12, 17, 48)

OUTLINE_DARK = (9, 13, 36)
PANEL_BG = (23, 31, 78)
PANEL_DARK = (15, 20, 54)
PANEL_WELL = (17, 23, 60)
PANEL_BORDER = (76, 98, 192)
PANEL_HIGHLIGHT = (118, 144, 240)

BOARD_FRAME_BG = (42, 58, 136)
BOARD_FRAME_HL = (102, 128, 230)
BOARD_FRAME_SH = (20, 28, 78)
BOARD_WELL = (14, 19, 50)

CELL_DARK = (21, 29, 72)
CELL_ALT = (26, 36, 86)
CELL_LINE = (44, 58, 126)

TEXT_WHITE = (246, 248, 255)
TEXT_SOFT = (186, 198, 242)
TEXT_MUTED = (122, 136, 194)

GOLD = (255, 214, 62)
GOLD_LIGHT = (255, 244, 170)
GOLD_DARK = (178, 118, 18)

GREEN = (62, 208, 108)
BLUE = (56, 148, 255)
PURPLE = (154, 96, 248)
PINK = (244, 94, 172)
RED = (242, 74, 96)
ORANGE = (255, 162, 46)
GRAY = (86, 100, 164)

X_COLOR = (255, 82, 108)
X_LIGHT = (255, 186, 198)
X_DARK = (166, 28, 60)

O_COLOR = (46, 212, 255)
O_LIGHT = (182, 245, 255)
O_DARK = (16, 118, 176)


def clamp_byte(val):
    return max(0, min(255, int(val)))


def mix_color(a, b, t):
    return tuple(clamp_byte(p + (q - p) * t) for p, q in zip(a[:3], b[:3]))


def shade_color(color, factor):
    if factor >= 1.0:
        t = min(1.0, factor - 1.0)
        return mix_color(color, (255, 255, 255), t)
    return tuple(clamp_byte(c * factor) for c in color[:3])


# =====================================================================
#  Pixel Font & Text Rendering
# =====================================================================
_FONT_CACHE = {}
_TEXT_CACHE = {}


def get_font(size, role="ui"):
    """Load and cache bundled pixel font by role ('title', 'ui', 'ui_reg', 'text')."""
    size = max(8, int(size))
    key = (role, size)
    cached = _FONT_CACHE.get(key)
    if cached is not None:
        return cached

    path = FONT_PATHS.get(role) or FONT_PATHS["ui"]
    font = None
    try:
        if path and Path(path).is_file():
            font = pygame.font.Font(path, size)
    except Exception:
        font = None

    if font is None:
        font = pygame.font.SysFont("consolas,couriernew,dejavusans", size, bold=(role != "ui_reg"))

    _FONT_CACHE[key] = font
    return font


def _has_all_glyphs(font, text):
    if not text:
        return True
    try:
        metrics = font.metrics(text)
        if not metrics or any(m is None for m in metrics):
            return False
        # Silkscreen / PressStart2P return replacement glyph on unsupported Vietnamese chars
        if any(ord(ch) > 127 for ch in text):
            # Compare against U+FFFD if needed
            for ch in text:
                if ord(ch) > 127:
                    s_ch = font.render(ch, False, (255, 255, 255))
                    s_rep = font.render("\ufffd", False, (255, 255, 255))
                    if s_ch.get_size() == s_rep.get_size() and pygame.image.tobytes(s_ch, "RGBA") == pygame.image.tobytes(s_rep, "RGBA"):
                        return False
        return True
    except Exception:
        return False


def get_compatible_font(text, size, role="ui"):
    """Return requested pixel font if it supports all characters in text, else fallback cleanly."""
    font = get_font(size, role=role)
    if _has_all_glyphs(font, text):
        return font

    # Try VT323 (supports full Vietnamese) scaled up for matching x-height
    vt_size = max(14, int(size * 1.48))
    vt_font = get_font(vt_size, role="text")
    if _has_all_glyphs(vt_font, text):
        return vt_font

    key = ("fallback_sys", size)
    fb = _FONT_CACHE.get(key)
    if fb is None:
        fb = pygame.font.SysFont("consolas,segoeui,dejavusans", size, bold=True)
        _FONT_CACHE[key] = fb
    return fb


def render_pixel_text(text, size, color, role="ui", shadow_color=OUTLINE_DARK, shadow_offset=(0, 3), outline=0):
    """Render pixel-crisp text with optional drop shadow or pixel outline."""
    key = (text, size, tuple(color), role, shadow_color, shadow_offset, outline)
    cached = _TEXT_CACHE.get(key)
    if cached is not None:
        return cached
    if len(_TEXT_CACHE) > 512:
        _TEXT_CACHE.clear()

    font = get_compatible_font(text, size, role=role)
    # Pixel TTFs look razor-sharp with antialiasing off at regular sizes, smooth for fallback
    aa = False if font in _FONT_CACHE.values() else True
    fg = font.render(text, aa, color)
    w, h = fg.get_size()

    sx, sy = shadow_offset if shadow_color is not None else (0, 0)
    pad_l = outline + max(0, -sx)
    pad_r = outline + max(0, sx)
    pad_t = outline + max(0, -sy)
    pad_b = outline + max(0, sy)

    surf = pygame.Surface((w + pad_l + pad_r, h + pad_t + pad_b), pygame.SRCALPHA)

    if shadow_color is not None and (sx != 0 or sy != 0):
        sh = font.render(text, aa, shadow_color)
        surf.blit(sh, (pad_l + sx, pad_t + sy))

    if outline > 0:
        out_col = shadow_color if shadow_color is not None else OUTLINE_DARK
        out_surf = font.render(text, aa, out_col)
        for dx in range(-outline, outline + 1):
            for dy in range(-outline, outline + 1):
                if dx == 0 and dy == 0:
                    continue
                if abs(dx) + abs(dy) <= outline + 1:
                    surf.blit(out_surf, (pad_l + dx, pad_t + dy))

    surf.blit(fg, (pad_l, pad_t))
    _TEXT_CACHE[key] = surf
    return surf


# =====================================================================
#  Block Blast + Pixel UI Drawing Primitives
# =====================================================================
def draw_pixel_panel(
    surface,
    rect,
    bg=PANEL_BG,
    border=PANEL_BORDER,
    highlight=PANEL_HIGHLIGHT,
    shadow_offset=6,
    radius=14,
    border_w=3,
    accent_corners=True,
):
    """Draw a Block-Blast inspired 3D beveled dark-navy pixel card."""
    r = pygame.Rect(rect)
    if shadow_offset > 0:
        sh = r.move(0, shadow_offset)
        pygame.draw.rect(surface, OUTLINE_DARK, sh.inflate(4, 4), border_radius=radius + 2)

    # Outer crisp dark outline
    pygame.draw.rect(surface, OUTLINE_DARK, r.inflate(4, 4), border_radius=radius + 2)
    # Main card body
    pygame.draw.rect(surface, bg, r, border_radius=radius)

    # Inner top highlight bar (Block Blast glossy rim)
    if r.width > 24 and r.height > 20:
        hl_rect = pygame.Rect(r.x + 8, r.y + 4, r.width - 16, 4)
        pygame.draw.rect(surface, mix_color(bg, highlight, 0.45), hl_rect, border_radius=2)

    # Border frame
    pygame.draw.rect(surface, border, r, width=border_w, border_radius=radius)

    # Subtle pixel rivets in corners
    if accent_corners and r.width >= 80 and r.height >= 80:
        rivet_col = mix_color(border, TEXT_WHITE, 0.35)
        off = 10
        for cx, cy in (
            (r.left + off, r.top + off),
            (r.right - off - 4, r.top + off),
            (r.left + off, r.bottom - off - 4),
            (r.right - off - 4, r.bottom - off - 4),
        ):
            pygame.draw.rect(surface, rivet_col, (cx, cy, 4, 4))


def draw_pixel_badge(surface, rect, bg, border=None, radius=8):
    """Small pill/badge with crisp pixel border and top shine."""
    r = pygame.Rect(rect)
    b_col = border or shade_color(bg, 1.35)
    pygame.draw.rect(surface, OUTLINE_DARK, r.inflate(4, 4), border_radius=radius + 1)
    pygame.draw.rect(surface, bg, r, border_radius=radius)
    if r.height >= 16:
        pygame.draw.rect(surface, shade_color(bg, 1.25), (r.x + 4, r.y + 2, r.width - 8, 3), border_radius=1)
    pygame.draw.rect(surface, b_col, r, width=2, border_radius=radius)


def draw_pixel_piece(surface, rect, player, alpha=255, show_tile=True, glow=False):
    """Draw a Block-Blast inspired pixel-art X or O tile inside rect."""
    r = pygame.Rect(rect)
    if r.width < 6 or r.height < 6:
        return

    if player == 1:
        main_col, light_col, dark_col = X_COLOR, X_LIGHT, X_DARK
    else:
        main_col, light_col, dark_col = O_COLOR, O_LIGHT, O_DARK

    # Work on temporary surface if alpha < 255
    if alpha < 255:
        tmp = pygame.Surface((r.width + 8, r.height + 8), pygame.SRCALPHA)
        local_rect = pygame.Rect(4, 4, r.width, r.height)
        draw_pixel_piece(tmp, local_rect, player, alpha=255, show_tile=show_tile, glow=glow)
        tmp.set_alpha(alpha)
        surface.blit(tmp, (r.x - 4, r.y - 4))
        return

    # Optional Block-Blast jewel tile pad underneath the piece
    if show_tile:
        pad = max(2, r.width // 14)
        tile = r.inflate(-pad * 2, -pad * 2)
        rad = max(3, min(8, tile.width // 6))
        tile_bg = mix_color(CELL_DARK, main_col, 0.28 if not glow else 0.45)
        tile_border = mix_color(main_col, TEXT_WHITE, 0.25 if glow else 0.0)

        pygame.draw.rect(surface, OUTLINE_DARK, tile, border_radius=rad)
        inner = tile.inflate(-2, -2)
        pygame.draw.rect(surface, dark_col, inner, border_radius=max(2, rad - 1))
        face = pygame.Rect(inner.x, inner.y, inner.width, max(4, inner.height - max(2, tile.height // 10)))
        pygame.draw.rect(surface, tile_bg, face, border_radius=max(2, rad - 1))
        # Top inner gloss line
        if face.width > 10:
            pygame.draw.rect(
                surface,
                mix_color(tile_bg, light_col, 0.45),
                (face.x + 3, face.y + 2, face.width - 6, max(2, tile.height // 14)),
                border_radius=1,
            )
        pygame.draw.rect(surface, tile_border, tile, width=max(1, r.width // 22), border_radius=rad)

    # Pixel-art X or O emblem centered inside r
    cx, cy = r.center
    span = max(8, int(r.width * 0.56))
    px = max(2, round(span / 7))
    half = span // 2

    if player == 1:
        # Pixel stepped X (7x7 / diagonal block strokes with 3D shadow & shine)
        steps = 7
        cell_p = max(2, span // steps)
        ox = cx - (steps * cell_p) // 2
        oy = cy - (steps * cell_p) // 2
        coords = set()
        for i in range(steps):
            for dx, dy in ((i, i), (steps - 1 - i, i)):
                coords.add((dx, dy))
                if i + 1 < steps:
                    coords.add((dx, dy))
        # Thicken slightly for chunky pixel look
        thick = set(coords)
        for gx, gy in coords:
            if gx + 1 < steps and (gx + 1, gy) not in coords:
                if gy == gx or gy == steps - 1 - gx:
                    pass
        # Draw 3D drop shadow first
        sh_off = max(2, cell_p // 2)
        for gx, gy in thick:
            pygame.draw.rect(surface, OUTLINE_DARK, (ox + gx * cell_p + sh_off, oy + gy * cell_p + sh_off, cell_p + 1, cell_p + 1))
        for gx, gy in thick:
            pygame.draw.rect(surface, dark_col, (ox + gx * cell_p, oy + gy * cell_p + max(1, cell_p // 3), cell_p + 1, cell_p + 1))
        # Main ruby pixels
        for gx, gy in thick:
            col = light_col if gy <= 1 else main_col
            pygame.draw.rect(surface, col, (ox + gx * cell_p, oy + gy * cell_p, cell_p + 1, cell_p + 1))
        # Center bright pixel glint
        pygame.draw.rect(surface, TEXT_WHITE, (ox, oy, max(2, cell_p // 2 + 1), max(2, cell_p // 2 + 1)))
    else:
        # Pixel stepped O ring (8x8 blocky pixel ring with 3D shadow & top shine)
        grid = [
            "..####..",
            ".######.",
            "##....##",
            "##....##",
            "##....##",
            "##....##",
            ".######.",
            "..####..",
        ]
        n = len(grid)
        cell_p = max(2, span // n)
        ox = cx - (n * cell_p) // 2
        oy = cy - (n * cell_p) // 2
        sh_off = max(2, cell_p // 2)

        for gy, row in enumerate(grid):
            for gx, ch in enumerate(row):
                if ch == "#":
                    pygame.draw.rect(surface, OUTLINE_DARK, (ox + gx * cell_p + sh_off, oy + gy * cell_p + sh_off, cell_p + 1, cell_p + 1))
        for gy, row in enumerate(grid):
            for gx, ch in enumerate(row):
                if ch == "#":
                    pygame.draw.rect(surface, dark_col, (ox + gx * cell_p, oy + gy * cell_p + max(1, cell_p // 3), cell_p + 1, cell_p + 1))
        for gy, row in enumerate(grid):
            for gx, ch in enumerate(row):
                if ch == "#":
                    col = light_col if (gy <= 1 or (gy == 2 and gx <= 1)) else main_col
                    pygame.draw.rect(surface, col, (ox + gx * cell_p, oy + gy * cell_p, cell_p + 1, cell_p + 1))
        # Top-left bright glint pixel
        pygame.draw.rect(surface, TEXT_WHITE, (ox + 2 * cell_p, oy, max(2, cell_p // 2 + 1), max(2, cell_p // 2 + 1)))


# =====================================================================
#  Animated Pixel Caro Background
# =====================================================================
class PixelCaroBackground:
    """Renders a deep Block-Blast navy backdrop tiled with a pixel Caro grid
    containing placed X / O pieces, a glowing winning line, and floating pixel sparks."""

    # Deterministic decorative Caro clusters (row, col, player) on a 44px grid
    # Designed so clusters decorate the sides, corners, and center pleasantly.
    _PATTERN = [
        # Top-left cluster (O vs X skirmish)
        (1, 1, 1), (1, 2, 2), (2, 1, 2), (2, 2, 1), (2, 3, 2), (3, 3, 1), (3, 2, 2), (4, 4, 1), (1, 4, 2),
        # Top-right winning 5-in-a-row diagonal O!
        (1, 17, 2), (2, 18, 2), (3, 19, 2), (4, 20, 2), (5, 21, 2),
        (2, 17, 1), (3, 18, 1), (1, 20, 1), (4, 18, 1), (5, 19, 1),
        # Bottom-left winning 5-in-a-row horizontal X!
        (14, 1, 1), (14, 2, 1), (14, 3, 1), (14, 4, 1), (14, 5, 1),
        (13, 2, 2), (13, 4, 2), (15, 1, 2), (15, 3, 2), (15, 5, 2),
        # Bottom-right battle cluster
        (12, 18, 1), (13, 19, 2), (13, 20, 1), (14, 18, 2), (14, 19, 1), (14, 20, 2), (15, 19, 2), (15, 21, 1), (16, 20, 1),
        # Mid-left & mid-right accents
        (7, 1, 2), (8, 2, 1), (9, 1, 1), (9, 2, 2), (10, 3, 1),
        (7, 20, 1), (8, 21, 2), (9, 20, 2), (9, 21, 1), (10, 19, 2),
        # Bottom-center subtle Caro duel
        (15, 10, 2), (16, 11, 1), (16, 12, 2), (15, 13, 1),
    ]

    _WIN_HIGHLIGHT = {(1, 17), (2, 18), (3, 19), (4, 20), (5, 21), (14, 1), (14, 2), (14, 3), (14, 4), (14, 5)}

    def __init__(self):
        self._cache = {}
        self._sparkles = []
        rng = random.Random(707)
        colors = [GOLD, X_COLOR, O_COLOR, GREEN, PURPLE]
        for _ in range(28):
            self._sparkles.append({
                "x": rng.uniform(0.0, 1.0),
                "y": rng.uniform(0.0, 1.0),
                "speed": rng.uniform(0.012, 0.032),
                "size": rng.choice((3, 4, 5)),
                "phase": rng.uniform(0.0, math.tau),
                "color": rng.choice(colors),
            })

    def _build_base(self, width, height, mode):
        surf = pygame.Surface((width, height))
        # Vertical deep-space Block Blast gradient
        for y in range(height):
            t = y / max(1, height - 1)
            if t < 0.5:
                col = mix_color(BG_TOP, BG_MID, t * 2.0)
            else:
                col = mix_color(BG_MID, BG_BOT, (t - 0.5) * 2.0)
            pygame.draw.line(surf, col, (0, y), (width, y))

        # Caro grid cells
        cell = 44
        cols = width // cell + 2
        rows = height // cell + 2
        grid_layer = pygame.Surface((width, height), pygame.SRCALPHA)

        tile_alpha = 26 if mode == "menu" else 16
        line_alpha = 55 if mode == "menu" else 34

        for r in range(rows):
            for c in range(cols):
                rx, ry = c * cell, r * cell
                if (r + c) % 2 == 0:
                    pygame.draw.rect(grid_layer, (120, 145, 255, tile_alpha), (rx, ry, cell, cell))
                pygame.draw.rect(grid_layer, (90, 115, 220, line_alpha), (rx, ry, cell, cell), 1)

        # Marked Caro cells (X and O)
        piece_alpha = 115 if mode == "menu" else 56
        for r, c, player in self._PATTERN:
            # Wrap nicely if screen is narrower/shorter
            rr = r % max(1, rows - 1)
            cc = c % max(1, cols - 1)
            rect = pygame.Rect(cc * cell + 2, rr * cell + 2, cell - 4, cell - 4)
            is_win = (r, c) in self._WIN_HIGHLIGHT
            if is_win:
                glow_col = (*GOLD, 48 if mode == "menu" else 22)
                pygame.draw.rect(grid_layer, glow_col, rect.inflate(4, 4), border_radius=6)
                pygame.draw.rect(grid_layer, (*GOLD, 95 if mode == "menu" else 42), rect, width=2, border_radius=5)
            draw_pixel_piece(grid_layer, rect, player, alpha=piece_alpha, show_tile=True, glow=is_win)

        surf.blit(grid_layer, (0, 0))

        # Soft vignette around edges so UI in center reads effortlessly
        vig = pygame.Surface((width, height), pygame.SRCALPHA)
        for i in range(6):
            pad = i * 18
            alpha = max(0, 36 - i * 6)
            pygame.draw.rect(vig, (6, 9, 26, alpha), (pad, pad, width - 2 * pad, height - 2 * pad), width=18)
        surf.blit(vig, (0, 0))

        return surf

    def draw(self, screen, mode="menu"):
        w, h = screen.get_size()
        key = (w, h, mode)
        base = self._cache.get(key)
        if base is None:
            base = self._build_base(w, h, mode)
            self._cache[key] = base

        screen.blit(base, (0, 0))

        # Lightweight animated pixel sparkles & gentle pulse on winning Caro cells
        now = pygame.time.get_ticks() / 1000.0
        if mode == "menu":
            cell = 44
            pulse = 0.5 + 0.5 * math.sin(now * 2.6)
            pulse_alpha = int(18 + 24 * pulse)
            cols = max(2, w // cell + 1)
            rows = max(2, h // cell + 1)
            for r, c in self._WIN_HIGHLIGHT:
                rr = r % max(1, rows - 1)
                cc = c % max(1, cols - 1)
                rect = pygame.Rect(cc * cell + 2, rr * cell + 2, cell - 4, cell - 4)
                hl = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
                pygame.draw.rect(hl, (*GOLD, pulse_alpha), hl.get_rect(), width=2, border_radius=5)
                screen.blit(hl, rect.topleft)

        spark_alpha_mul = 1.0 if mode == "menu" else 0.45
        for sp in self._sparkles:
            y_frac = (sp["y"] - now * sp["speed"]) % 1.0
            px = int(sp["x"] * w)
            py = int(y_frac * h)
            twinkle = 0.35 + 0.65 * (0.5 + 0.5 * math.sin(now * 3.0 + sp["phase"]))
            a = int(150 * twinkle * spark_alpha_mul)
            sz = sp["size"]
            dot = pygame.Surface((sz * 3, sz * 3), pygame.SRCALPHA)
            col = (*sp["color"], a)
            # Little pixel plus/diamond sparkle
            pygame.draw.rect(dot, col, (sz, 0, sz, sz * 3))
            pygame.draw.rect(dot, col, (0, sz, sz * 3, sz))
            pygame.draw.rect(dot, (255, 255, 255, min(255, a + 40)), (sz, sz, sz, sz))
            screen.blit(dot, (px - sz, py - sz))


_SHARED_BG = PixelCaroBackground()


def draw_caro_background(screen, mode="menu"):
    _SHARED_BG.draw(screen, mode=mode)
