"""Ambient GlowTick creature definition."""

import random

import pygame

from src.core.config import asset
from src.graphics import Animator, LightSource

from .enemy import SimpleEnemy


class GlowTick(SimpleEnemy):
    """Small glowing critter that wanders erratically inside spawn zones."""

    def __init__(self, game, pos, **kwargs):
        self.speed = 4
        self.erraticness = 5

        super().__init__(game, None, **kwargs)

        self.animations = Animator({"static": asset("enemies/glow tick/glow_tick.png")})
        self.image = self.animations.get_first_frame()
        self.rect = pygame.Rect(0, 0, 4, 4)
        self.rect.center = pos
        self.vel = pygame.Vector2(self.speed, 0)
        self.light = LightSource(game, self.rect.copy(), power=0.6, radius=20)

    def update(self):
        """Wander inside zones and keep attached point light synced."""
        super().update()
        self.move(1)
        self.light.pos = pygame.Vector2(self.rect.center)

    def move(self, dt):
        """Move along the current axis and turn occasionally or at zone edges."""
        self.rect.x += self.vel.x * dt
        self.rect.y += self.vel.y * dt
        for zone in self.game.groups.zones:
            if self.rect.colliderect(zone.rect):
                if random.randint(1, self.erraticness) == 1:
                    if self.vel.x == 0:
                        self.vel.x = self.speed * random.randrange(-1, 2, 2)
                        self.vel.y = 0
                    else:
                        self.vel.y = self.speed * random.randrange(-1, 2, 2)
                        self.vel.x = 0
                return

        self.vel *= random.randrange(-1, 2, 2)

    def draw(self, ctx, transform=None):
        """Refresh image from animator before drawing."""
        self.image = self.animations.get_image()
        return super().draw(ctx, transform)
