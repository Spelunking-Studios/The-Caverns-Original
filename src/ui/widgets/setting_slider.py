"""Horizontal slider widget for audio and numeric settings."""

import pygame

from src.graphics import colors


class SettingSlider(pygame.sprite.Sprite):
    """Draggable horizontal slider storing a normalized ratio in [0, 1]."""

    def __init__(self, game, pos, **kwargs):
        self.game = game
        self.bg_color = (0, 0, 0, 0)
        self.colors = (colors.orange_red, colors.yellow, colors.white)
        self.clicked = False
        self.text = ""
        self.center = False
        self.groups = []
        self.add_groups = []

        for key, value in kwargs.items():
            setattr(self, key, value)

        self.groups = list(self.groups) + list(self.add_groups)
        super().__init__(self.groups)

        self.rect = pygame.Rect(pos[0], pos[1], 200, 60)
        self.image = pygame.Surface(self.rect.size, pygame.SRCALPHA)
        self.slider_rect = pygame.Rect(0, 0, 20, 10)
        self.reset()

    def reset(self):
        """Move the slider handle back to the maximum (right) position."""
        self.slider_rect.centery = self.rect.height / 2
        self.slider_rect.x = self.rect.width - self.slider_rect.width

    def update(self):
        """Track mouse drag interaction and redraw the slider."""
        if self.clicked:
            if not pygame.mouse.get_pressed()[0]:
                self.clicked = False
            else:
                mouse_x = self.game.get_mouse_pos()[0]
                clamped_x = min(
                    self.rect.right - self.slider_rect.width,
                    mouse_x - self.slider_rect.width,
                ) - self.rect.x
                self.slider_rect.x = max(0, clamped_x)
        else:
            self.check_clicked()

        self.render()

    def get_ratio(self):
        """Return the handle position as a float between 0 and 1."""
        return self.slider_rect.x / (self.rect.width - self.slider_rect.width)

    def set_ratio(self, percent):
        """Set the handle position from a normalized float between 0 and 1."""
        self.slider_rect.x = (self.rect.width - self.slider_rect.width) * percent

    def render(self):
        """Draw track segments and slider handle."""
        self.image.fill(self.bg_color)
        mid_y = self.rect.height / 2
        pygame.draw.line(
            self.image,
            self.colors[1],
            (0, mid_y),
            (self.slider_rect.centerx, mid_y),
            4,
        )
        pygame.draw.line(
            self.image,
            self.colors[0],
            (self.slider_rect.centerx, mid_y),
            (self.rect.width, mid_y),
            4,
        )
        pygame.draw.rect(self.image, self.colors[2], self.slider_rect)

    def check_clicked(self):
        """Start dragging if the left mouse button is pressed over the slider."""
        if pygame.mouse.get_pressed()[0]:
            mouse_pos = self.game.get_mouse_pos()
            mouse_rect = pygame.Rect(mouse_pos[0], mouse_pos[1], 1, 1)
            if mouse_rect.colliderect(self.rect):
                self.clicked = True
