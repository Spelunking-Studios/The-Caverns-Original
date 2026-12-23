"""Base class for full-screen menus."""

import math

import pygame

from src.core import config
from src.core.config import asset, now


class Menu:
    """Base loop runner shared by full-screen menu views."""

    def __init__(self, game):
        self.game = game
        self.comps = pygame.sprite.Group()
        self.hudlayer = pygame.sprite.Group()
        self.running = True
        self.color_transition_speed = 0.001

        self.bg = pygame.image.load(asset("loading screen (blur+noise).jpeg")).convert_alpha()
        self.bg.fill((50, 50, 50), special_flags=pygame.BLEND_RGBA_MIN)

    def run(self):
        """Run the menu loop until `self.running` becomes False."""
        while self.running:
            phase = now() * self.color_transition_speed
            self.game.display.set_ambient(
                220,
                200 + 40 * math.sin(phase),
                200 + 40 * math.sin(phase + 1.5),
            )
            self.game.clock.tick(config.FPS)
            self.game.window_events()
            self.game.refresh(self.bg)
            self.comps.update()
            self.update()
            self.render()
            self.game.display.update(self.game.bg, self.game.fg)

    def render(self):
        """Blit all sprites in `self.hudlayer` to the foreground surface."""
        for sprite in self.hudlayer:
            self.game.fg.blit(sprite.image, sprite.rect)

    def update(self):
        """Subclasses override to handle per-frame menu logic."""
