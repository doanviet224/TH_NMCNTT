import math
import random
import pygame

from src.ui.theme import (
    BOARD_FRAME_BG,
    BOARD_FRAME_HL,
    BOARD_FRAME_SH,
    BOARD_WELL,
    CELL_ALT,
    CELL_DARK,
    CELL_LINE,
    GOLD,
    GOLD_LIGHT,
    O_COLOR,
    O_LIGHT,
    OUTLINE_DARK,
    TEXT_SOFT,
    X_COLOR,
    X_LIGHT,
    draw_caro_background,
    draw_pixel_badge,
    draw_pixel_piece,
    mix_color,
    render_pixel_text,
)


class Renderer:
    """Block Blast + Pixel Arcade board renderer with pop animations,
    hover cursor, last-move indicator, and burst particles."""

    def __init__(self, board):
        self.board = board
        self._piece_cache = {}
        self._known_cells = set()
        self._last_move = None
        self._pop_anims = {}      # (row, col) -> elapsed seconds
        self._particles = []      # [x, y, vx, vy, age, life, color, size]
        self._last_tick = pygame.time.get_ticks()

    # ---------- Piece Sprite Cache ----------
    def _get_piece_surface(self, player, cell_size, glow=False):
        key = (player, cell_size, glow)
        cached = self._piece_cache.get(key)
        if cached is not None:
            return cached
        if len(self._piece_cache) > 32:
            self._piece_cache.clear()

        surf = pygame.Surface((cell_size, cell_size), pygame.SRCALPHA)
        draw_pixel_piece(surf, pygame.Rect(0, 0, cell_size, cell_size), player, show_tile=True, glow=glow)
        self._piece_cache[key] = surf
        return surf

    def _spawn_burst(self, cx, cy, player):
        col = X_COLOR if player == 1 else O_COLOR
        light = X_LIGHT if player == 1 else O_LIGHT
        for _ in range(12):
            ang = random.uniform(0, math.tau)
            spd = random.uniform(45, 135)
            self._particles.append([
                float(cx),
                float(cy),
                math.cos(ang) * spd,
                math.sin(ang) * spd,
                0.0,
                random.uniform(0.24, 0.45),
                random.choice((col, light, GOLD)),
                random.choice((3, 4, 5)),
            ])

    @staticmethod
    def _iter_cells(board_data):
        if isinstance(board_data, dict):
            return list(board_data.items())
        items = []
        for r, row in enumerate(board_data):
            for c, val in enumerate(row):
                if val != 0:
                    items.append(((r, c), val))
        return items

    @staticmethod
    def _is_cell_occupied(board_data, cell):
        if board_data is None or cell is None:
            return False
        r, c = cell
        if isinstance(board_data, dict):
            return board_data.get((r, c), 0) != 0
        if 0 <= r < len(board_data) and 0 <= c < len(board_data[r]):
            return board_data[r][c] != 0
        return False

    # ---------- Board Frame ----------
    def draw_border(self, screen):
        b = self.board
        pad = b.BORDER_PX
        outer = pygame.Rect(
            b.board_left - pad,
            b.board_top - pad,
            b.board_px + 2 * pad,
            b.board_px + 2 * pad,
        )

        # Deep 3D drop shadow underneath the board tray
        sh = outer.move(0, 8)
        pygame.draw.rect(screen, OUTLINE_DARK, sh.inflate(6, 6), border_radius=18)

        # Outer dark pixel outline
        pygame.draw.rect(screen, OUTLINE_DARK, outer.inflate(6, 6), border_radius=18)

        # Bottom 3D lip of frame
        pygame.draw.rect(screen, BOARD_FRAME_SH, outer.move(0, 4), border_radius=16)

        # Main royal-blue beveled frame
        pygame.draw.rect(screen, BOARD_FRAME_BG, outer, border_radius=16)

        # Top glossy edge highlight
        pygame.draw.rect(
            screen,
            BOARD_FRAME_HL,
            (outer.x + 12, outer.y + 3, outer.width - 24, 4),
            border_radius=2,
        )
        pygame.draw.rect(screen, BOARD_FRAME_HL, outer, width=2, border_radius=16)

        # Recessed gold inner rim around the playable grid
        rim = pygame.Rect(b.board_left - 4, b.board_top - 4, b.board_px + 8, b.board_px + 8)
        pygame.draw.rect(screen, OUTLINE_DARK, rim.inflate(2, 2), border_radius=8)
        pygame.draw.rect(screen, GOLD, rim, width=2, border_radius=7)

        # Pixel corner rivets on the frame
        rivet_off = 7
        for rx, ry in (
            (outer.left + rivet_off, outer.top + rivet_off),
            (outer.right - rivet_off - 4, outer.top + rivet_off),
            (outer.left + rivet_off, outer.bottom - rivet_off - 4),
            (outer.right - rivet_off - 4, outer.bottom - rivet_off - 4),
        ):
            pygame.draw.rect(screen, OUTLINE_DARK, (rx - 1, ry - 1, 6, 6))
            pygame.draw.rect(screen, GOLD, (rx, ry, 4, 4))

        # Infinite board pan hint badge
        if b.infinite:
            hint_rect = pygame.Rect(outer.centerx - 165, outer.bottom + 8, 330, 26)
            draw_pixel_badge(screen, hint_rect, bg=(24, 34, 86), border=BOARD_FRAME_HL, radius=8)
            hint_surf = render_pixel_text("WASD / RIGHT-DRAG TO PAN", 11, TEXT_SOFT, role="ui", shadow_color=OUTLINE_DARK, shadow_offset=(0, 1))
            screen.blit(hint_surf, hint_surf.get_rect(center=hint_rect.center))

    # ---------- Grid & Highlights ----------
    def draw_board(self, screen, board_data=None, current_player=1):
        b = self.board
        board_rect = pygame.Rect(b.board_left, b.board_top, b.board_px, b.board_px)
        pygame.draw.rect(screen, BOARD_WELL, board_rect)

        screen.set_clip(board_rect)

        # Visible row/col range for fast checkerboard drawing (works for infinite 100x100 too!)
        c_min = max(0, int((b.board_left - b.real_left) // b.cell_size))
        c_max = min(b.real_cells - 1, int((b.board_left + b.board_px - b.real_left) // b.cell_size))
        r_min = max(0, int((b.board_top - b.real_top) // b.cell_size))
        r_max = min(b.real_cells - 1, int((b.board_top + b.board_px - b.real_top) // b.cell_size))

        cs = b.cell_size
        for r in range(r_min, r_max + 1):
            y = b.real_top + r * cs
            for c in range(c_min, c_max + 1):
                x = b.real_left + c * cs
                col = CELL_DARK if (r + c) % 2 == 0 else CELL_ALT
                pygame.draw.rect(screen, col, (x, y, cs, cs))

        # Crisp grid lines
        for c in range(c_min, c_max + 2):
            x = b.real_left + c * cs
            if b.board_left <= x <= b.board_left + b.board_px:
                pygame.draw.line(screen, CELL_LINE, (x, b.board_top), (x, b.board_top + b.board_px), 1)
        for r in range(r_min, r_max + 2):
            y = b.real_top + r * cs
            if b.board_top <= y <= b.board_top + b.board_px:
                pygame.draw.line(screen, CELL_LINE, (b.board_left, y), (b.board_left + b.board_px, y), 1)

        # Classic center star points on finite odd boards >= 9
        if not b.infinite and b.size >= 9 and b.size % 2 == 1:
            mid = b.size // 2
            pts = [(mid, mid)]
            if b.size >= 13:
                pts += [(3, 3), (3, b.size - 4), (b.size - 4, 3), (b.size - 4, b.size - 4)]
            for pr, pc in pts:
                cx, cy = b.cell_to_center(pr, pc)
                pygame.draw.rect(screen, (66, 86, 168), (cx - 3, cy - 3, 6, 6))

        # Hover cell preview cursor (when hovering over empty cell)
        hover = b.pos_to_cell(pygame.mouse.get_pos())
        if hover is not None and not self._is_cell_occupied(board_data, hover):
            hr, hc = hover
            if 0 <= hr < b.real_cells and 0 <= hc < b.real_cells:
                (lx, ty), _ = b.cell_to_rect(hr, hc)
                h_rect = pygame.Rect(lx + 1, ty + 1, cs - 2, cs - 2)
                accent = X_COLOR if current_player == 1 else O_COLOR
                glow_surf = pygame.Surface((h_rect.width, h_rect.height), pygame.SRCALPHA)
                glow_surf.fill((*accent, 34))
                screen.blit(glow_surf, h_rect.topleft)
                self._draw_corner_brackets(screen, h_rect, accent, length=max(5, cs // 4), width=2)

        screen.set_clip(None)

    @staticmethod
    def _draw_corner_brackets(screen, rect, color, length=8, width=2):
        l = min(length, rect.width // 3, rect.height // 3)
        x1, y1 = rect.left, rect.top
        x2, y2 = rect.right - 1, rect.bottom - 1
        # Top-left
        pygame.draw.line(screen, color, (x1, y1), (x1 + l, y1), width)
        pygame.draw.line(screen, color, (x1, y1), (x1, y1 + l), width)
        # Top-right
        pygame.draw.line(screen, color, (x2 - l, y1), (x2, y1), width)
        pygame.draw.line(screen, color, (x2, y1), (x2, y1 + l), width)
        # Bottom-left
        pygame.draw.line(screen, color, (x1, y2), (x1 + l, y2), width)
        pygame.draw.line(screen, color, (x1, y2 - l), (x1, y2), width)
        # Bottom-right
        pygame.draw.line(screen, color, (x2 - l, y2), (x2, y2), width)
        pygame.draw.line(screen, color, (x2, y2 - l), (x2, y2), width)

    def draw_exit_button(self, screen):
        self.board.exit_button.draw(screen)

    def draw_pause_button(self, screen):
        self.board.pause_button.draw(screen)

    # ---------- Pieces & Animations ----------
    def draw_XO(self, screen, board_data, dt=0.016, win_cells=None):
        b = self.board
        clip_rect = pygame.Rect(b.board_left, b.board_top, b.board_px, b.board_px)
        screen.set_clip(clip_rect)

        items = [(cell, val) for cell, val in self._iter_cells(board_data) if val != 0]
        current_keys = {cell for cell, _ in items}

        # Detect newly placed cells or undone cells
        added = current_keys - self._known_cells
        if len(current_keys) == 0:
            self._pop_anims.clear()
            self._last_move = None
        else:
            # Remove stale animations on undo
            for gone in list(self._pop_anims.keys()):
                if gone not in current_keys:
                    del self._pop_anims[gone]
            if len(added) == 1 and len(self._known_cells) > 0:
                new_cell = next(iter(added))
                self._pop_anims[new_cell] = 0.0
                val = board_data[new_cell] if isinstance(board_data, dict) else 1
                cx, cy = b.cell_to_center(*new_cell)
                self._spawn_burst(cx, cy, val)
            elif len(added) == 1 and len(self._known_cells) == 0 and len(current_keys) == 1:
                new_cell = next(iter(added))
                self._pop_anims[new_cell] = 0.0
                val = board_data[new_cell] if isinstance(board_data, dict) else 1
                cx, cy = b.cell_to_center(*new_cell)
                self._spawn_burst(cx, cy, val)

        self._known_cells = current_keys
        if isinstance(board_data, dict) and items:
            self._last_move = items[-1][0]
        elif not items:
            self._last_move = None

        win_set = set(win_cells) if win_cells else set()
        now = pygame.time.get_ticks() / 1000.0
        pulse = 0.5 + 0.5 * math.sin(now * 7.0)

        for (r, c), val in items:
            (lx, ty), (rx, by) = b.cell_to_rect(r, c)
            in_view = (
                rx > b.board_left
                and lx < b.board_left + b.board_px
                and by > b.board_top
                and ty < b.board_top + b.board_px
            )
            if not in_view:
                continue

            is_win = (r, c) in win_set
            sprite = self._get_piece_surface(val, b.cell_size, glow=is_win)

            if (r, c) in self._pop_anims:
                elapsed = self._pop_anims[(r, c)] + dt
                if elapsed >= 0.22:
                    del self._pop_anims[(r, c)]
                    screen.blit(sprite, (lx, ty))
                else:
                    self._pop_anims[(r, c)] = elapsed
                    t = elapsed / 0.22
                    # Elastic overshoot pop
                    scale = 0.55 + 0.60 * math.sin(t * math.pi * 0.78)
                    scaled_sz = max(6, int(b.cell_size * scale))
                    scaled = pygame.transform.scale(sprite, (scaled_sz, scaled_sz))
                    cx, cy = b.cell_to_center(r, c)
                    screen.blit(scaled, scaled.get_rect(center=(cx, cy)))
            else:
                screen.blit(sprite, (lx, ty))

            # Highlight last move with crisp golden corner brackets
            if self._last_move == (r, c) and not is_win:
                m_rect = pygame.Rect(lx + 1, ty + 1, b.cell_size - 2, b.cell_size - 2)
                self._draw_corner_brackets(screen, m_rect, GOLD, length=max(5, b.cell_size // 4), width=2)

            # Pulsing gold border on winning cells
            if is_win:
                w_rect = pygame.Rect(lx + 1, ty + 1, b.cell_size - 2, b.cell_size - 2)
                win_col = mix_color(GOLD, GOLD_LIGHT, pulse)
                pygame.draw.rect(screen, win_col, w_rect, width=3, border_radius=5)

        # Update & draw burst particles
        alive = []
        for p in self._particles:
            p[4] += dt
            if p[4] >= p[5]:
                continue
            p[3] += 180 * dt
            p[0] += p[2] * dt
            p[1] += p[3] * dt
            fade = 1.0 - p[4] / p[5]
            sz = max(2, int(p[7] * fade))
            dot = pygame.Surface((sz, sz), pygame.SRCALPHA)
            dot.fill((*p[6], int(235 * fade)))
            screen.blit(dot, (round(p[0] - sz / 2), round(p[1] - sz / 2)))
            alive.append(p)
        self._particles = alive

        screen.set_clip(None)

    # ---------- Main draw ----------
    def draw(self, screen, board_data=None, current_player=1, win_cells=None):
        now = pygame.time.get_ticks()
        dt = min(0.1, (now - self._last_tick) / 1000.0)
        self._last_tick = now

        draw_caro_background(screen, mode="game")

        self.draw_border(screen)
        self.draw_board(screen, board_data=board_data, current_player=current_player)
        self.draw_exit_button(screen)
        self.draw_pause_button(screen)

        if board_data is not None:
            self.draw_XO(screen, board_data, dt=dt, win_cells=win_cells)
