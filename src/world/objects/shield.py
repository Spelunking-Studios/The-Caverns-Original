"""Active physical shield sprite orbiting the player."""

import pygame
import pymunk
from pygame import Vector2 as Vec

from src.core.config import asset
from src.core.physics import CollisionType, PLAYER_GROUP
from src.graphics.sprite import Sprite


class Shield(Sprite):
    """Kinematic shield collider positioned in front of the player when raised."""

    image_path = asset("player/shield.png")

    def __init__(self, game, **kwargs):
        self.game = game
        self.groups = (game.sprites, game.layer1)
        super().__init__(self.groups)

        self.active = False
        self.src_image = pygame.image.load(self.image_path)
        self.image = self.src_image.copy()

        self.distance_from_player = 30
        self.padding = 10
        self.speed_penalty = 0.5
        self.item = None
        self.dump(kwargs)

        self.create_physics()

    def create_physics(self):
        """Create the kinematic shield body and box collider."""
        self.body = pymunk.Body(10000000, 200000000000, body_type=pymunk.Body.KINEMATIC)
        width, height = self.image.get_size()
        self.shape = pymunk.Poly.create_box(self.body, (width, height + self.padding))
        self.shape.collision_type = CollisionType.SHIELD
        self.shape.friction = 0.5
        self.shape.filter = pymunk.ShapeFilter(group=PLAYER_GROUP)
        self.rect = pygame.Rect(0, 0, width, height)

    def update(self):
        """Align the shield with the player's facing angle while raised."""
        player = self.game.player
        self.item = player.slot2
        if not self.active:
            return

        offset = Vec(0, -self.distance_from_player).rotate(-player.angle)
        self.body.position = player.body.position + offset
        self.body.angle = player.angle * -0.0175
        self.rect.center = self.body.position
        self.rotate(round(player.angle, 1))

    def activate(self):
        """Add the shield collider to the physics space."""
        if not self.active:
            self.game.space.add(self.body, self.shape)
            self.active = True

    def deactivate(self):
        """Remove the shield collider from the physics space."""
        if self.active:
            self.game.space.remove(self.body, self.shape)
            self.active = False

    def rotate(self, angle=0):
        """Rotate the shield image around its center."""
        self.image = pygame.transform.rotate(self.src_image, angle)
        self.rect = self.image.get_rect(center=self.rect.center)

    def draw(self, ctx, transform=None):
        """Draw the shield only while actively raised."""
        if self.active:
            super().draw(ctx, transform)

    def kill(self):
        """Ensure the shield body is removed cleanly when killed."""
        self.deactivate()
        super().kill()
