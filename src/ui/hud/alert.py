"""Off-screen threat indicator arrow HUD."""

import pygame

from src.core.config import asset

from .base import Hud


class AlertHud(Hud):
    """Draws directional arrows pointing toward charging off-screen bats."""

    _image = None

    def __init__(self, game, **kwargs):
        super().__init__(game)
        self.dump(kwargs)
        self.active = False
        self.distance = 200
        self.min_distance = 140
        if AlertHud._image is None:
            AlertHud._image = pygame.image.load(asset("objects/arrow.png")).convert_alpha()

    def draw(self, ctx, transform=lambda x: x):
        """Render pointing arrows for each charging bat outside `min_distance`."""
        if not self.active:
            return

        screen_rect = pygame.Rect(0, 0, *self.game.size())
        for bat in self.game.groups.bats:
            if not bat.charging:
                continue
            offset = pygame.Vector2(self.game.cam.apply_rect(bat.rect).center) - screen_rect.center
            if offset.magnitude() > self.min_distance:
                offset.clamp_magnitude_ip(self.distance)
                angle = -offset.as_polar()[1] - 90
                arrow = pygame.transform.rotate(self._image, angle)
                pos = offset + screen_rect.center
                ctx.blit(arrow, arrow.get_rect(center=pos))
