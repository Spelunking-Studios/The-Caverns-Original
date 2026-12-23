"""Zoom-on-hover menu item widget."""

import pygame


class MenuItem(pygame.sprite.Sprite):
    """Menu image widget that smoothly zooms in when hovered."""

    def __init__(self, game, pos, image_path, **kwargs):
        self.game = game
        self.rect = (0, 0, 180, 210)
        self.bg_color = (0, 0, 0, 0)
        self.hover = False
        self.zoom = 1.0
        self.zoom_max = 2.0
        self.zoom_min = 1.0
        self.zoom_speed = 0.4
        self.desc = ""
        self.text = ""
        self.groups = []

        for key, value in kwargs.items():
            setattr(self, key, value)

        super().__init__(self.groups)
        self.rect = pygame.Rect(self.rect)
        self.rect.topleft = pos
        self.image = pygame.Surface((self.rect.w, self.rect.h), pygame.SRCALPHA)
        self.image_src = pygame.image.load(image_path)

    def set_icon(self):
        """Scale the source image by the current zoom factor."""
        width = int(self.image_src.get_width() * self.zoom)
        height = int(self.image_src.get_height() * self.zoom)
        self.icon = pygame.transform.scale(self.image_src, (width, height))

    def set_rect(self):
        """Reset rect dimensions to the source image size."""
        self.rect = self.image_src.get_rect()

    def render(self):
        """Draw the zoomed icon centered inside the widget surface."""
        self.image.fill(self.bg_color)
        self.set_icon()
        icon_rect = self.icon.get_rect(center=(self.rect.w / 2, self.rect.h / 2))
        self.image.blit(self.icon, icon_rect)

    def update(self):
        """Animate zoom factor based on mouse hover."""
        mouse_pos = self.game.get_mouse_pos()
        mouse_rect = pygame.Rect(mouse_pos[0], mouse_pos[1], 1, 1)
        self.hover = mouse_rect.colliderect(self.rect)

        if self.hover:
            self.zoom = min(self.zoom_max, self.zoom + self.zoom_speed)
        else:
            self.zoom = max(self.zoom_min, self.zoom - self.zoom_speed)
        self.render()
