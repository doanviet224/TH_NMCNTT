import pygame

try:
    from .theme import (
        OUTLINE_DARK,
        TEXT_WHITE,
        TEXT_MUTED,
        GOLD,
        GREEN,
        GRAY,
        PANEL_WELL,
        mix_color,
        shade_color,
        get_compatible_font,
        render_pixel_text,
    )
except ImportError:
    from theme import (
        OUTLINE_DARK,
        TEXT_WHITE,
        TEXT_MUTED,
        GOLD,
        GREEN,
        GRAY,
        PANEL_WELL,
        mix_color,
        shade_color,
        get_compatible_font,
        render_pixel_text,
    )


class Button:
    """Block-Blast & pixel-arcade inspired 3D glossy button."""

    def __init__(
        self,
        text,
        width,
        height,
        pos,
        color,
        font=None,
        size_text=30,
        shadow_color=None,
        border_radius=12,
        disable=False,
        elevate=6,
        disable_text=None,
        sound=None,
        subtitle=None,
        role="ui",
    ):
        self.original_y = pos[1]
        self.elevate = elevate
        self.top_rect = pygame.Rect(pos, (width, height))
        self.top_color = color
        self.bottom_rect = pygame.Rect((pos[0], pos[1] + elevate), (width, height))
        self.click_area = pygame.Rect((pos[0], pos[1]), (width, height + elevate))

        # Scale pixel font slightly so Silkscreen fits comfortably in legacy button boxes
        px_size = max(11, int(size_text * 0.72))
        self.font = get_compatible_font(text, px_size, role=role)
        self._px_size = px_size
        self._role = role
        self.text = text
        self.subtitle = subtitle

        self.disable = disable
        self.is_pressed = False
        self.border_radius = min(border_radius, 12)

        if shadow_color is None:
            self.shadow_color = shade_color(color, 0.56)
        else:
            self.shadow_color = shadow_color

        if disable_text is None:
            disable_text = text

        self.text_surf_normal = render_pixel_text(
            text, px_size, TEXT_WHITE, role=role, shadow_color=shade_color(color, 0.42), shadow_offset=(0, 2)
        )
        self.text_surf_disable = render_pixel_text(
            disable_text, px_size, (134, 146, 188), role=role, shadow_color=OUTLINE_DARK, shadow_offset=(0, 2)
        )
        self.sub_surf_normal = (
            render_pixel_text(
                subtitle, max(9, px_size - 6), (234, 244, 255), role="ui_reg", shadow_color=None
            )
            if subtitle
            else None
        )
        self.is_hover = False
        self.sound = sound

    def draw(self, surface):
        self.is_hover = self.click_area.collidepoint(pygame.mouse.get_pos())
        if self.disable:
            bg_color = (50, 58, 98)
            sh_color = (28, 34, 66)
            border_col = (74, 86, 136)
            hl_col = (68, 78, 124)
            text_surf = self.text_surf_disable
        else:
            if self.is_hover:
                bg_color = mix_color(self.top_color, (255, 255, 255), 0.16)
                border_col = mix_color(self.top_color, (255, 255, 255), 0.55)
            else:
                bg_color = self.top_color
                border_col = shade_color(self.top_color, 1.32)
            sh_color = self.shadow_color
            hl_col = mix_color(bg_color, (255, 255, 255), 0.45)
            text_surf = self.text_surf_normal

        if self.is_pressed and not self.disable:
            self.top_rect.y = self.original_y + self.elevate
        else:
            self.top_rect.y = self.original_y

        r = self.border_radius
        # Outer dark pixel outline wrapping both top & 3D lip
        frame_rect = self.top_rect.union(self.bottom_rect).inflate(4, 4)
        pygame.draw.rect(surface, OUTLINE_DARK, frame_rect, border_radius=r + 2)

        # Hover outer bright halo
        if self.is_hover and not self.disable:
            pygame.draw.rect(surface, border_col, self.top_rect.inflate(4, 4), width=2, border_radius=r + 2)

        # 3D bottom lip
        pygame.draw.rect(surface, sh_color, self.bottom_rect, border_radius=r)

        # Main glossy face
        pygame.draw.rect(surface, bg_color, self.top_rect, border_radius=r)

        # Block Blast inner glossy top bar & pixel shine glint
        if self.top_rect.width > 20 and self.top_rect.height > 18:
            shine_w = max(8, self.top_rect.width - 14)
            shine_h = max(3, min(5, self.top_rect.height // 9))
            pygame.draw.rect(
                surface, hl_col, (self.top_rect.x + 7, self.top_rect.y + 4, shine_w, shine_h), border_radius=2
            )
            # Small bright corner pixel glint
            pygame.draw.rect(surface, (255, 255, 255), (self.top_rect.x + 9, self.top_rect.y + 4, 6, shine_h), border_radius=1)

        # Crisp bevel border on top face
        pygame.draw.rect(surface, border_col, self.top_rect, width=2, border_radius=r)

        # Text (+ optional subtitle)
        if self.sub_surf_normal is not None and not self.disable:
            total_h = text_surf.get_height() + 2 + self.sub_surf_normal.get_height()
            ty = self.top_rect.centery - total_h // 2
            surface.blit(text_surf, text_surf.get_rect(midtop=(self.top_rect.centerx, ty)))
            surface.blit(
                self.sub_surf_normal,
                self.sub_surf_normal.get_rect(midtop=(self.top_rect.centerx, ty + text_surf.get_height() + 2)),
            )
        else:
            text_rect = text_surf.get_rect(center=self.top_rect.center)
            surface.blit(text_surf, text_rect)

    def is_click(self, event):
        if self.disable:
            return False

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.click_area.collidepoint(event.pos):
                self.is_pressed = True
        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1 and self.is_pressed:
            self.is_pressed = False
            if self.click_area.collidepoint(event.pos):
                if self.sound:
                    self.sound.play()
                return True
        return False


class ToggleSwitch:
    """Pixel-beveled Block Blast toggle switch."""

    def __init__(self, pos, width=96, height=44, is_on=False, font=None, sound=None):
        self.rect = pygame.Rect(pos, (width, height))
        self.is_on = is_on
        self.radius = 12

        self.anim_progress = 1.0 if is_on else 0.0

        self.on_color = GREEN
        self.off_color = (42, 54, 112)
        self.knob_color = TEXT_WHITE
        self.sound = sound

        self.on_text = render_pixel_text("ON", 15, TEXT_WHITE, role="ui", shadow_color=shade_color(GREEN, 0.45), shadow_offset=(0, 2))
        self.off_text = render_pixel_text("OFF", 14, (176, 192, 240), role="ui", shadow_color=OUTLINE_DARK, shadow_offset=(0, 2))

    def _lerp_color(self, c1, c2, t):
        return tuple(int(c1[i] + (c2[i] - c1[i]) * t) for i in range(3))

    def draw(self, surface):
        target = 1.0 if self.is_on else 0.0
        self.anim_progress += (target - self.anim_progress) * 0.25
        if abs(target - self.anim_progress) < 0.01:
            self.anim_progress = target

        # Outer dark pixel border
        pygame.draw.rect(surface, OUTLINE_DARK, self.rect.inflate(6, 6), border_radius=self.radius + 3)

        bg_color = self._lerp_color(self.off_color, self.on_color, self.anim_progress)
        pygame.draw.rect(surface, shade_color(bg_color, 0.65), self.rect, border_radius=self.radius)
        inner = self.rect.inflate(-4, -4)
        pygame.draw.rect(surface, bg_color, inner, border_radius=max(4, self.radius - 2))

        border_col = mix_color(bg_color, TEXT_WHITE, 0.35)
        pygame.draw.rect(surface, border_col, self.rect, width=2, border_radius=self.radius)

        knob_y = self.rect.centery
        if self.anim_progress > 0.5:
            text_rect = self.on_text.get_rect(center=(self.rect.x + self.rect.width * 0.30, knob_y))
            surface.blit(self.on_text, text_rect)
        else:
            text_rect = self.off_text.get_rect(center=(self.rect.x + self.rect.width * 0.68, knob_y))
            surface.blit(self.off_text, text_rect)

        # Chunky 3D pixel block knob
        knob_w = self.rect.height - 10
        knob_h = self.rect.height - 10
        left_x = self.rect.left + 5
        right_x = self.rect.right - knob_w - 5
        knob_x = int(left_x + (right_x - left_x) * self.anim_progress)
        knob_rect = pygame.Rect(knob_x, self.rect.y + 5, knob_w, knob_h)

        pygame.draw.rect(surface, OUTLINE_DARK, knob_rect.move(0, 2).inflate(2, 2), border_radius=8)
        pygame.draw.rect(surface, (186, 200, 228), knob_rect, border_radius=8)
        face_rect = pygame.Rect(knob_rect.x, knob_rect.y, knob_rect.width, knob_rect.height - 4)
        pygame.draw.rect(surface, self.knob_color, face_rect, border_radius=7)
        pygame.draw.rect(surface, (255, 255, 255), (face_rect.x + 5, face_rect.y + 3, 6, 3), border_radius=1)

    def is_click(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.rect.collidepoint(event.pos):
                self.is_on = not self.is_on
                if self.sound:
                    self.sound.play()
                return True
        return False


class OptionButton(Button):
    """Selectable pixel option chip with glowing gold border when active."""

    def __init__(
        self,
        text,
        pos,
        width=120,
        height=46,
        selected=False,
        icon_color=None,
        font=None,
        size_text=24,
        elevate=5,
        sound=None,
    ):
        super().__init__(
            text=text,
            width=width,
            height=height,
            pos=pos,
            color=(42, 62, 138),
            font=font,
            size_text=size_text,
            shadow_color=(20, 32, 82),
            border_radius=10,
            elevate=elevate,
            sound=sound,
        )
        self.selected = selected
        self.icon_color = icon_color
        self.selected_color = (56, 118, 232)
        self.border_normal = (78, 102, 186)
        self.border_selected = GOLD

    def draw(self, surface):
        if self.is_pressed and not self.disable:
            self.top_rect.y = self.original_y + self.elevate
        else:
            self.top_rect.y = self.original_y

        is_hover = self.top_rect.collidepoint(pygame.mouse.get_pos())
        if self.selected:
            bg_color = self.selected_color
            sh_color = (26, 64, 152)
        elif is_hover:
            bg_color = mix_color(self.top_color, (255, 255, 255), 0.14)
            sh_color = self.shadow_color
        else:
            bg_color = self.top_color
            sh_color = self.shadow_color

        r = self.border_radius
        frame_rect = self.top_rect.union(self.bottom_rect).inflate(4, 4)
        pygame.draw.rect(surface, OUTLINE_DARK, frame_rect, border_radius=r + 2)
        pygame.draw.rect(surface, sh_color, self.bottom_rect, border_radius=r)
        pygame.draw.rect(surface, bg_color, self.top_rect, border_radius=r)

        if self.top_rect.width > 16:
            pygame.draw.rect(
                surface,
                mix_color(bg_color, TEXT_WHITE, 0.35),
                (self.top_rect.x + 6, self.top_rect.y + 3, self.top_rect.width - 12, 3),
                border_radius=1,
            )

        if self.selected:
            pygame.draw.rect(surface, self.border_selected, self.top_rect, width=3, border_radius=r)
        else:
            pygame.draw.rect(surface, self.border_normal, self.top_rect, width=2, border_radius=r)

        if self.icon_color is not None:
            icon_x = self.top_rect.x + 22
            icon_y = self.top_rect.centery
            icon_rect = pygame.Rect(icon_x - 9, icon_y - 9, 18, 18)
            pygame.draw.rect(surface, OUTLINE_DARK, icon_rect.inflate(2, 2), border_radius=5)
            pygame.draw.rect(surface, TEXT_WHITE, icon_rect, border_radius=4)
            pygame.draw.rect(surface, self.icon_color, icon_rect.inflate(-4, -4), border_radius=3)
            text_rect = self.text_surf_normal.get_rect(midleft=(icon_x + 15, icon_y))
        else:
            text_rect = self.text_surf_normal.get_rect(center=self.top_rect.center)

        surface.blit(self.text_surf_normal, text_rect)
