import os

import pygame
from src.ui.font_manager import get_font, get_compatible_font
from src.utils.background import load_background


class Renderer:
    # ---------- Cấu hình ký hiệu X / O ----------
    # Ưu tiên DejaVuSans.ttf (bỏ cạnh file game) rồi tới font hệ thống có ký tự ✕ ○
    _SYMBOL_FONT_NAMES = ["segoeuisymbol", "dejavusans", "applesymbols",
                          "arialunicodems", "freesans"]
    X_CHAR = "✕"             # thử "✖" cho bản đậm sẵn
    O_CHAR = "○"             # thử "◯"
    FONT_RATIO = 0.8         # độ to chữ so với cell_size
    THICKNESS_RATIO = 0.05   # độ dày: 0.03 mỏng, 0.05 vừa, 0.08 rất đậm

    def __init__(self, board):
        self.board = board
        self.font = get_font(18, role="ui_reg")
        self._xo_font_cache = {}
        self._xo_font_path = self._find_font_path()
        self._symbol_cache = {}
        self._win_highlight_cache = None
        self.bg_image = load_background((board.WIDTH, board.HEIGHT))

    # ---------- Font ----------
    def _find_font_path(self):
        try:
            if os.path.exists("DejaVuSans.ttf"):
                return "DejaVuSans.ttf"
            return pygame.font.match_font(self._SYMBOL_FONT_NAMES)
        except Exception:
            return None

    def _get_xo_font(self, size):
        font = self._xo_font_cache.get(size)
        if font is None:
            if len(self._xo_font_cache) > 32:  # tránh phình cache khi zoom
                self._xo_font_cache.clear()
            try:
                font = pygame.font.Font(self._xo_font_path, size)
            except Exception:
                self._xo_font_path = None      # file font hỏng -> dùng font mặc định
                font = pygame.font.Font(None, size)
            self._xo_font_cache[size] = font
        return font

    @staticmethod
    def _has_glyph(font, ch):
        try:
            m = font.metrics(ch)
            return bool(m) and m[0] is not None
        except Exception:
            return False

    def _get_symbol(self, font, label, color, t):
        """Trả về (surface, bound) của ký hiệu đã làm dày t pixel, có cache."""
        key = (label, color, font.get_height(), t)
        hit = self._symbol_cache.get(key)
        if hit is not None:
            return hit

        if len(self._symbol_cache) > 64:
            self._symbol_cache.clear()

        base = font.render(label, True, color)
        if t <= 0:
            surf = base
        else:
            w, h = base.get_size()
            surf = pygame.Surface((w + 2 * t, h + 2 * t), pygame.SRCALPHA)
            for dx in range(-t, t + 1):
                for dy in range(-t, t + 1):
                    if dx * dx + dy * dy <= t * t:
                        surf.blit(base, (t + dx, t + dy))

        bound = surf.get_bounding_rect()
        if bound.width == 0 or bound.height == 0:
            bound = surf.get_rect()
        self._symbol_cache[key] = (surf, bound)
        return surf, bound

    # ---------- Vẽ khung / bàn ----------
    def draw_border(self, screen):
        b = self.board

        left = b.board_left - b.BORDER_PX
        top = b.board_top - b.BORDER_PX
        size = b.board_px + 2 * b.BORDER_PX

        pygame.draw.rect(screen, b.GOLD_COLOR, (left, top, size, size))

    def draw_board(self, screen):
        b = self.board

        pygame.draw.rect(
            screen,
            b.BOARD_COLOR,
            (b.board_left, b.board_top, b.board_px, b.board_px)
        )

        for i in range(b.real_cells + 1):
            x = b.real_left + i * b.cell_size
            y = b.real_top + i * b.cell_size

            if b.board_left <= x <= b.board_left + b.board_px:
                pygame.draw.line(
                    screen, b.LINE_COLOR,
                    (x, b.board_top),
                    (x, b.board_top + b.board_px)
                )

            if b.board_top <= y <= b.board_top + b.board_px:
                pygame.draw.line(
                    screen, b.LINE_COLOR,
                    (b.board_left, y),
                    (b.board_left + b.board_px, y)
                )

    # ---------- Debug info ----------
    def draw_mouse_pos(self, screen):
        b = self.board
        x, y = pygame.mouse.get_pos()

        text = self.font.render(f"({x}, {y})", True, b.TEXT_COLOR)
        screen.blit(
            text,
            text.get_rect(midright=(b.WIDTH - 10, b.HEIGHT // 2 - 20))
        )

    def draw_cell_info(self, screen):
        b = self.board
        cell = b.pos_to_cell(pygame.mouse.get_pos())

        if cell is None:
            label = "Cell: none"
        else:
            label = f"Cell: ({cell[0]}, {cell[1]})"

        text = self.font.render(label, True, b.RED_COLOR)
        screen.blit(
            text,
            text.get_rect(midright=(b.WIDTH - 10, b.HEIGHT // 2 + 20))
        )

    def draw_exit_button(self, screen):
        self.board.exit_button.draw(screen)

    def draw_pause_button(self, screen):
        self.board.pause_button.draw(screen)

    # ---------- Vẽ quân cờ ----------
    def draw_XO(self, screen, board_data):
        b = self.board

        clip_rect = pygame.Rect(b.board_left, b.board_top, b.board_px, b.board_px)
        screen.set_clip(clip_rect)

        cells = (
            board_data.items()
            if isinstance(board_data, dict)
            else (((r, c), val) for r, row in enumerate(board_data) for c, val in enumerate(row))
        )

        font_size = max(8, int(b.cell_size * self.FONT_RATIO))
        font = self._get_xo_font(font_size)
        t = max(1, int(b.cell_size * self.THICKNESS_RATIO))

        # Nếu font thiếu ký tự thì rơi về chữ X / O thường
        x_char = self.X_CHAR if self._has_glyph(font, self.X_CHAR) else "X"
        o_char = self.O_CHAR if self._has_glyph(font, self.O_CHAR) else "O"

        for (r, c), val in cells:
            if val == 0:
                continue

            (lx, ty), (rx, by) = b.cell_to_rect(r, c)

            # Bỏ qua ô nằm ngoài khung nhìn
            in_view = (rx > b.board_left and lx < b.board_left + b.board_px and
                       by > b.board_top  and ty < b.board_top  + b.board_px)
            if not in_view:
                continue

            label = x_char if val == 1 else o_char
            color = b.RED_COLOR if val == 1 else b.GOLD_COLOR

            cx, cy = b.cell_to_center(r, c)
            surf, bound = self._get_symbol(font, label, color, t)
            screen.blit(surf, (int(cx - bound.centerx), int(cy - bound.centery)))

        screen.set_clip(None)

    def _get_win_highlight_surface(self, cell_size):
        if self._win_highlight_cache is None or self._win_highlight_cache[0] != cell_size:
            surf = pygame.Surface((cell_size, cell_size), pygame.SRCALPHA)
            surf.fill((255, 212, 62, 90))
            self._win_highlight_cache = (cell_size, surf)
        return self._win_highlight_cache[1]

    def draw_winning_highlights(self, screen, winning_cells):
        b = self.board
        clip_rect = pygame.Rect(b.board_left, b.board_top, b.board_px, b.board_px)
        screen.set_clip(clip_rect)

        fill_surf = self._get_win_highlight_surface(b.cell_size)
        border_w = max(2, b.cell_size // 12)

        for r, c in winning_cells:
            (lx, ty), (rx, by) = b.cell_to_rect(r, c)
            in_view = (rx > b.board_left and lx < b.board_left + b.board_px and
                       by > b.board_top  and ty < b.board_top  + b.board_px)
            if not in_view:
                continue
            cell_rect = pygame.Rect(lx, ty, b.cell_size, b.cell_size)
            screen.blit(fill_surf, cell_rect.topleft)
            pygame.draw.rect(screen, (255, 212, 62), cell_rect, width=border_w)

        screen.set_clip(None)

    # ---------- Main draw ----------
    def draw(self, screen, board_data=None, winning_cells=None):
        b = self.board

        if self.bg_image is not None:
            screen.blit(self.bg_image, (0, 0))
        else:
            screen.fill(b.BG_COLOR)

        self.draw_border(screen)
        self.draw_board(screen)
        # self.draw_mouse_pos(screen)
        # self.draw_cell_info(screen)
        self.draw_exit_button(screen)
        self.draw_pause_button(screen)

        if winning_cells:
            self.draw_winning_highlights(screen, winning_cells)

        if board_data is not None:
            self.draw_XO(screen, board_data)