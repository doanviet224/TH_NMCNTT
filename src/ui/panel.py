import pygame

OUTLINE_DARK = (9, 13, 36)
PANEL_BG = (23, 31, 78)
PANEL_WELL = (17, 23, 60)
PANEL_BORDER = (76, 98, 192)
PANEL_HIGHLIGHT = (118, 144, 240)
TEXT_WHITE = (246, 248, 255)
GOLD = (255, 214, 62)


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
