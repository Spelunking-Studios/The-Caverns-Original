"""Explosive BoomBug enemy definition."""

import pygame
from pygame import Vector2 as Vec

from src.core.config import asset
from src.graphics import Animator, colors
from src.graphics.fx import ExplosionFx, SlowGlowParticles
from src.util import distance, print_stats

from .enemy import SimpleEnemy


class BoomBug(SimpleEnemy):
    """Fast charging bug that detonates on proximity to the player."""

    challenge_rating = 1

    def __init__(self, game, obj_t):
        super().__init__(game, obj_t)
        self.set_stats()
        self.create_body()
        self.create_physics(500, 5, self.movement, (obj_t.x, obj_t.y))

    @print_stats
    def set_stats(self):
        """Configure BoomBug stats."""
        self.health = 8
        self.speed = 800
        self.angle = 0
        self.rot_speed = 0.05
        self.charge_range = 800
        self.boom_range = 50
        self.boom_damage = 20
        self.damage = self.boom_damage
        self.boom_power = 200000

    def create_body(self):
        """Load walking/explosion animations and attach glowing trail particles."""
        self.animations = Animator(
            {
                "walking": pygame.image.load(asset("enemies/boom bug/boombug.png")),
                "boom": pygame.image.load(asset("enemies/boom bug/boombug_boom.png")),
            },
            60,
            mode="walking",
            transforms=[self.rot_center],
        )
        self.animations.set_callback("boom", self.boom)
        self.image = self.animations.get_first_frame()
        self.rect = pygame.Rect(self.obj_t.x, self.obj_t.y, *self.image.get_size())
        self.particles = SlowGlowParticles(self.game, color=colors.wheat_gold, speed=0.5)
        self.particles.position = self.rect.center

    def update(self):
        """Sync position, trigger detonation when close, and update animation."""
        super().update()
        pos = self.body.position
        self.rect.center = pos
        self.particles.position = pos
        if distance(self.rect.center, self.game.player.rect.center) <= self.boom_range:
            self.animations.set_mode("boom")

        self.animations.update()
        self.image = self.animations.get_image()

    def boom(self):
        """Deal explosion damage, spawn blast FX, knock the player back, and remove self."""
        ExplosionFx(self.game, self.body.position, radius=76.0, particle_count=26)
        super().deal_damage()
        diff = Vec(self.game.player.body.position) - Vec(self.body.position)
        if diff.length() > 0:
            diff.scale_to_length(self.boom_power)
            self.game.player.body.apply_impulse_at_local_point(tuple(diff), (0, 0))
        self.kill()

    def death(self):
        """Trigger a smaller explosion burst when killed before detonating."""
        ExplosionFx(self.game, self.body.position, radius=56.0, particle_count=18)
        super().death()

    def movement(self, body, gravity, damping, dt):
        """Steer toward the player while inside `charge_range`."""
        old_vel = Vec(body.velocity)
        pos = body.position
        if distance(pos, self.game.player.rect.center) < self.charge_range:
            to_player = self.game.player.rect.center - Vec(pos)
            if to_player.length() > 0:
                desired = to_player.normalize() * self.speed
                vel = old_vel.lerp(desired, self.rot_speed)
                if vel.length() > 0:
                    vel.scale_to_length(min(vel.length(), self.speed * dt * 1000))
                    self.angle = vel.as_polar()[1]
                    body.velocity = tuple(vel)

    def rot_center(self, image):
        """Rotate frame image around its center."""
        rotated = pygame.transform.rotate(image, round(-self.angle - 90, 1))
        self.rect = rotated.get_rect(center=self.rect.center)
        return rotated

    def kill(self):
        """Clean up particle emitter when removed."""
        super().kill()
        if self.particles is not None:
            self.particles.kill()
