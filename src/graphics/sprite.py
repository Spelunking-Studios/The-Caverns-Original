"""Base Sprite class integrating pygame sprites with pymunk physics."""

import pygame
import pymunk


class Sprite(pygame.sprite.Sprite):
    """Base entity sprite supporting optional physics bodies and transforms."""

    collision_type = None

    def __init__(self, *args):
        super().__init__(*args)

    def start(self):
        """Hook invoked after the room loads and before the first gameplay frame."""

    def dump(self, *mappings):
        """Copy key/value pairs from one or more dictionaries onto this instance."""
        for mapping in mappings:
            for key, value in mapping.items():
                setattr(self, key, value)

    def create_physics(
        self,
        mass,
        radius,
        vel_func=None,
        pos=(0, 0),
        collision_type=None,
    ):
        """Create and register a dynamic pymunk body and circular shape."""
        if collision_type is not None:
            self.collision_type = collision_type

        self.body = pymunk.Body(mass, 2)
        self.body.position = pos
        self.body.friction = 99
        self.body.owner = self

        self.create_shape(radius, pos)
        self.game.space.add(self.body, self.shape)

        if vel_func:
            self.body.velocity_func = vel_func

    def create_shape(self, radius, pos=(0, 0)):
        """Attach a circular pymunk shape to self.body."""
        self.shape = pymunk.Circle(self.body, radius, (0, 0))
        self.shape.elasticity = 0
        self.shape.friction = 1
        self.shape.sensor = False
        if self.collision_type is not None:
            self.shape.collision_type = self.collision_type

    def set_position(self, pos, centered=False):
        """Set world position across physics body, Vector2 pos, or rect."""
        if hasattr(self, "body"):
            self.body.position = pos
            if centered:
                self.rect.center = pos
            else:
                self.rect.topleft = pos
        elif hasattr(self, "pos"):
            self.pos = pygame.Vector2(pos)
        else:
            if centered:
                self.rect.center = pos
            else:
                self.rect.topleft = pos

    def draw(self, ctx, transform=None):
        """Blit this sprite onto `ctx`, optionally transforming its rect."""
        if transform:
            ctx.blit(self.image, transform(self.rect))
        else:
            ctx.blit(self.image, self.rect)

    def kill(self):
        """Remove this sprite from pygame groups and its pymunk space."""
        super().kill()
        if hasattr(self, "body") and getattr(self, "game", None) is not None:
            shapes = list(self.body.shapes)
            if self.body in self.game.space.bodies:
                self.game.space.remove(self.body, *shapes)
