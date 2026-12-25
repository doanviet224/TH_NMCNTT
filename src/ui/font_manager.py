from pathlib import Path
import pygame

_ROOT_DIR = Path(__file__).resolve().parents[2]
_FONTS_DIR = _ROOT_DIR / "assets" / "fonts"

FONT_PATHS = {
    "title": str(_FONTS_DIR / "PressStart2P-Regular.ttf"),   # Tiêu đề lớn
    "ui": str(_FONTS_DIR / "Silkscreen-Bold.ttf"),          # Nút bấm, nhãn đậm
    "ui_reg": str(_FONTS_DIR / "Silkscreen-Regular.ttf"),   # Nội dung thường
    "text": str(_FONTS_DIR / "VT323-Regular.ttf"),          # Hỗ trợ tiếng Việt có dấu
}

_FONT_CACHE = {}

def get_font(size, role="ui"):
    if not pygame.font.get_init():
        pygame.font.init()
    size = max(8, int(size))
    key = (role, size)
    cached = _FONT_CACHE.get(key)
    if cached is not None:
        try:
            cached.size("A")
            return cached
        except pygame.error:
            _FONT_CACHE.clear()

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
        if any(ord(ch) > 127 for ch in text):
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
    """Dùng font pixel theo role; nếu chuỗi có tiếng Việt không hỗ trợ thì tự chuyển sang VT323."""
    font = get_font(size, role=role)
    if _has_all_glyphs(font, text):
        return font

    vt_size = max(14, int(size * 1.48))
    vt_font = get_font(vt_size, role="text")
    if _has_all_glyphs(vt_font, text):
        return vt_font

    key = ("fallback_sys", size)
    fb = _FONT_CACHE.get(key)
    if fb is not None:
        try:
            fb.size("A")
            return fb
        except pygame.error:
            _FONT_CACHE.pop(key, None)
    fb = pygame.font.SysFont("consolas,segoeui,dejavusans", size, bold=True)
    _FONT_CACHE[key] = fb
    return fb