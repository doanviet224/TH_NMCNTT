import pygame

OUTLINE_DARK = (9, 13, 36)
PANEL_BG = (23, 31, 78)
PANEL_WELL = (17, 23, 60)
PANEL_BORDER = (76, 98, 192)
PANEL_HIGHLIGHT = (118, 144, 240)
TEXT_WHITE = (246, 248, 255)
GOLD = (255, 214, 62)

CELL_DARK = (21, 29, 72)

X_COLOR = (255, 82, 108)
X_LIGHT = (255, 186, 198)
X_DARK = (166, 28, 60)

O_COLOR = (46, 212, 255)
O_LIGHT = (182, 245, 255)
O_DARK = (16, 118, 176)


def clamp_byte(val):
    return max(0, min(255, int(val)))


def mix_color(a, b, t):
    return tuple(clamp_byte(a[i] + (b[i] - a[i]) * t) for i in range(3))


def shade_color(color, factor):
    return tuple(clamp_byte(c * factor) for c in color[:3])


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
    """Draw a 3D beveled dark-navy pixel card."""
    r = pygame.Rect(rect)
    if shadow_offset > 0:
        sh = r.move(0, shadow_offset)
        pygame.draw.rect(surface, OUTLINE_DARK, sh.inflate(4, 4), border_radius=radius + 2)

    pygame.draw.rect(surface, OUTLINE_DARK, r.inflate(4, 4), border_radius=radius + 2)
    pygame.draw.rect(surface, bg, r, border_radius=radius)

    if r.width > 24 and r.height > 20:
        hl_rect = pygame.Rect(r.x + 8, r.y + 4, r.width - 16, 4)
        pygame.draw.rect(surface, mix_color(bg, highlight, 0.45), hl_rect, border_radius=2)

    pygame.draw.rect(surface, border, r, width=border_w, border_radius=radius)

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
    """Draw a header pill/badge with crisp pixel border and top shine."""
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

    if alpha < 255:
        tmp = pygame.Surface((r.width + 8, r.height + 8), pygame.SRCALPHA)
        local_rect = pygame.Rect(4, 4, r.width, r.height)
        draw_pixel_piece(tmp, local_rect, player, alpha=255, show_tile=show_tile, glow=glow)
        tmp.set_alpha(alpha)
        surface.blit(tmp, (r.x - 4, r.y - 4))
        return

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
        if face.width > 10:
            pygame.draw.rect(
                surface,
                mix_color(tile_bg, light_col, 0.45),
                (face.x + 3, face.y + 2, face.width - 6, max(2, tile.height // 14)),
                border_radius=1,
            )
        pygame.draw.rect(surface, tile_border, tile, width=max(1, r.width // 22), border_radius=rad)

    cx, cy = r.center
    span = max(8, int(r.width * 0.56))

    if player == 1:
        steps = 7
        cell_p = max(2, span // steps)
        ox = cx - (steps * cell_p) // 2
        oy = cy - (steps * cell_p) // 2
        coords = set()
        for i in range(steps):
            for dx, dy in ((i, i), (steps - 1 - i, i)):
                coords.add((dx, dy))
        sh_off = max(2, cell_p // 2)
        for gx, gy in coords:
            pygame.draw.rect(surface, OUTLINE_DARK, (ox + gx * cell_p + sh_off, oy + gy * cell_p + sh_off, cell_p + 1, cell_p + 1))
        for gx, gy in coords:
            pygame.draw.rect(surface, dark_col, (ox + gx * cell_p, oy + gy * cell_p + max(1, cell_p // 3), cell_p + 1, cell_p + 1))
        for gx, gy in coords:
            col = light_col if gy <= 1 else main_col
            pygame.draw.rect(surface, col, (ox + gx * cell_p, oy + gy * cell_p, cell_p + 1, cell_p + 1))
        pygame.draw.rect(surface, TEXT_WHITE, (ox, oy, max(2, cell_p // 2 + 1), max(2, cell_p // 2 + 1)))
    else:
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
        pygame.draw.rect(surface, TEXT_WHITE, (ox + 2 * cell_p, oy, max(2, cell_p // 2 + 1), max(2, cell_p // 2 + 1)))
