"""Temporary red-flash hurt effect for sprites."""

import pygame

from .effect import Effect


class HurtEffect(Effect):
    """Generic multiplicative red tint that fades back to normal."""

    def __init__(self, sprite, **kwargs):
        super().__init__(sprite.game, sprite)
        self.duration = 0.25
        self.dump(kwargs)

    def update(self):
        """Advance timer and tint the target sprite's image."""
        super().update()
        brightness = min(255, max(0, round(255 * (self.accumulator / self.duration))))
        self.sprite.image.fill(
            (255, brightness, brightness),
            special_flags=pygame.BLEND_MULT,
        )
        self.check_for_end()
