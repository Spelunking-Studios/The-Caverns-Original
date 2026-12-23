"""Base overlay class and translucent surface helper."""

import pygame

from src.graphics.sprite import Sprite


def transparent_rect(size, alpha, color=(0, 0, 0)):
    """Return an alpha-blended solid surface filled with `(color, alpha)`."""
    surf = pygame.Surface(size, pygame.SRCALPHA)
    surf.fill((color[0], color[1], color[2], alpha))
    return surf.convert_alpha()


class Overlay(Sprite):
    """Base full- or partial-screen UI overlay sprite."""

    def __init__(self, game):
        super().__init__(game.overlayer)
        self.game = game
        self.width = 200
        self.height = 200
        self.image = pygame.Surface((self.width, self.height), pygame.SRCALPHA).convert_alpha()
        self.rect = pygame.Rect(0, 0, self.width, self.height)
        self.comps = pygame.sprite.Group()
        self.active = False

    def activate(self):
        """Show the overlay."""
        self.active = True

    def deactivate(self):
        """Hide the overlay."""
        self.active = False

    def update(self):
        """Re-render while active."""
        if self.active:
            self.render()

    def render(self):
        """Fill with default translucent dark backdrop."""
        self.image.fill((0, 0, 0, 190))
