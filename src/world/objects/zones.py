"""Spawn zones used by nests and wandering enemies."""

import random

import pygame

from src.core import config
from src.graphics.sprite import Sprite


class Zone(Sprite):
    """Rectangular area marking valid spawn and wander locations."""

    def __init__(self, game, obj_t, **kwargs):
        self.game = game
        if config.DEBUG_RENDER:
            self.groups = (game.sprites, game.groups.zones, game.layer1)
        else:
            self.groups = (game.sprites, game.groups.zones)
        super().__init__(self.groups)

        self.dump(kwargs, obj_t.properties)
        self.lid = obj_t.id
        self.rect = pygame.Rect(obj_t.x, obj_t.y, obj_t.width, obj_t.height)

    def spawn(self, entity):
        """Instantiate `entity` and assign it a random position in this zone."""
        instance = entity()
        instance.position = self.random_position()
        return instance

    def random_position(self):
        """Return a uniformly sampled (x, y) tuple inside this zone."""
        return (
            random.uniform(self.rect.left, self.rect.right),
            random.uniform(self.rect.top, self.rect.bottom),
        )

    def draw(self, surf, transform):
        """Outline the zone in red when DEBUG_RENDER is enabled."""
        if config.DEBUG_RENDER:
            pygame.draw.rect(surf, (200, 0, 0), transform(self.rect), 6)
