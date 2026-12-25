from pathlib import Path

import pygame

_BG_PATH = (
    Path(__file__).resolve().parents[2]
    / "assets"
    / "images"
    / "background"
    / "Glossy Tic-Tac-Toe Game Backdrop.png"
)


def load_background(size, overlay_alpha=80):
    """Load, scale, and optionally darken the game background image."""
    try:
        raw_bg = pygame.image.load(str(_BG_PATH)).convert()
        bg_image = pygame.transform.smoothscale(raw_bg, size)
        if overlay_alpha > 0:
            overlay = pygame.Surface(size, pygame.SRCALPHA)
            overlay.fill((0, 0, 0, overlay_alpha))
            bg_image.blit(overlay, (0, 0))
        return bg_image
    except Exception:
        return None
