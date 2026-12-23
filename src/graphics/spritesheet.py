"""Utility for loading and slicing horizontal spritesheets."""

import pygame


class Spritesheet:
    """Loads a surface or image file and extracts rectangular frames."""

    def __init__(self, source):
        if isinstance(source, pygame.Surface):
            self.image = source.copy().convert_alpha()
        else:
            self.image = pygame.image.load(source).convert_alpha()

        self.width = self.image.get_width()
        self.height = self.image.get_height()

    def get_image(self, x, y, width, height):
        """Extract a sub-rectangle from the spritesheet as an alpha surface."""
        img = pygame.Surface((width, height), pygame.SRCALPHA)
        img.blit(self.image, (0, 0), (x, y, width, height))
        img = pygame.transform.scale(img, (width, height))
        return img.convert_alpha()
