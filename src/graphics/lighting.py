"""Dynamic 2D point light sprites."""

import pygame
import pygame_light2d as pl2d

from src.core.config import now
from src.graphics.sprite import Sprite


class LightSource(Sprite):
    """Point light synchronized with a world position and camera offset."""

    def __init__(self, game, obj_or_rect, **kwargs):
        self.groups = game.sprites, game.groups.light_sources
        self.img_choice = 0
        self.game = game
        self.radius = 450
        self.power = 0.8
        self.color = (255, 255, 255)

        self.dump(kwargs)
        super().__init__(self.groups)

        if isinstance(obj_or_rect, pygame.Rect):
            self.rect = obj_or_rect
        else:
            self.dump(obj_or_rect.properties)
            self.rect = pygame.Rect(
                obj_or_rect.x,
                obj_or_rect.y,
                obj_or_rect.width,
                obj_or_rect.height,
            )

        self.pos = pygame.Vector2(self.rect.center)
        screen_pos = (
            self.game.cam.apply_tuple(self.pos)
            if getattr(self.game, "cam", None) is not None
            else self.rect.center
        )
        self.point_light = pl2d.PointLight(
            screen_pos,
            power=self.power,
            radius=self.radius,
        )
        self.point_light.set_color(*self.color)
        self.game.display.add_light(self.point_light)

    def resize_wh(self, width, height=None):
        """Placeholder hook for resizing lights."""

    def update(self):
        """Sync the point light position, power, and off-screen visibility with the camera."""
        sx, sy = self.game.cam.apply_tuple(self.pos)
        self.point_light.position = (sx, sy)
        self.point_light.power = self.power
        margin = self.radius + 64
        visible = (
            -margin <= sx <= self.game.width() + margin
            and -margin <= sy <= self.game.height() + margin
        )
        if hasattr(self.point_light, "enabled"):
            self.point_light.enabled = visible

    def kill(self):
        """Detach the point light from the lighting engine and kill the sprite."""
        self.game.display.remove_light(self.point_light)
        super().kill()


class LightEffect(LightSource):
    """A temporary LightSource that kills itself after `lifespan` milliseconds."""

    def __init__(self, game, rect, **kwargs):
        self.lifespan = 900
        self.scale = 1
        self.init = now()
        super().__init__(game, rect, **kwargs)

    def update(self):
        """Update the light and expire it once its lifespan elapses."""
        super().update()
        if now() - self.init >= self.lifespan:
            self.kill()
