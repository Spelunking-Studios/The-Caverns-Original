"""Utility for loading and slicing horizontal spritesheets."""

import pygame


class Spritesheet:
    """Loads a surface or image file and caches sliced rectangular frames."""

    def __init__(self, source):
        if isinstance(source, pygame.Surface):
            self.image = source.copy().convert_alpha()
        else:
            self.image = pygame.image.load(source).convert_alpha()

        self.width = self.image.get_width()
        self.height = self.image.get_height()
        self._frame_cache = {}

    def get_image(self, x, y, width, height):
        """Extract and cache a sub-rectangle from the spritesheet as an alpha surface."""
        key = (x, y, width, height)
        cached = self._frame_cache.get(key)
        if cached is not None:
            return cached
        img = pygame.Surface((width, height), pygame.SRCALPHA)
        img.blit(self.image, (0, 0), key)
        img = img.convert_alpha()
        self._frame_cache[key] = img
        return img
