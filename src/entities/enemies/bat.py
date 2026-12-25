"""Bat and DemonBat flying enemy definitions."""

import random

import pygame
from pygame import Vector2 as Vec

from src.core.config import asset, now
from src.graphics.animation import Animator
from src.graphics.fx import PhantomTrail
from src.util import distance, print_stats

from .enemy import SimpleEnemy


class Bat(SimpleEnemy):
    """Fast flying enemy that swoops toward the player."""

    challenge_rating = 1

    def __init__(self, game, obj_t):
        super().__init__(game, obj_t)
        game.groups.bats.add(self)

        self.last_attack = 0
        self.attack_delay = 400
        self.set_stats()
        self.create_body()
        self.create_physics(10, 5, self.fake_move, self.rect.center, self.collision_type)
        self.charging = False
        self.sound_played = False

        self.pos = Vec(self.rect.center)
        self.vel = Vec(0, 0)
        self.direction = 1
        self.change_direction_time = 1000
        self.last_change_direction = now()

    @print_stats
    def set_stats(self):
        """Configure base bat stats."""
        self.health = 5
        self.speed = 30 + random.randint(-5, 5)
        self.angle = 0
        self.rot_speed = 0.01
        self.charge_range = 800
        self.attack_range = 20
        self.boom_range = 50
        self.damage = 3

    def create_body(self):
        """Load bat flying animation and initialize bounding rect."""
        self.animations = Animator(
            {"flying": pygame.image.load(asset("enemies/bat/bat_flying.png"))},
            60,
            mode="flying",
            transforms=[self.rot_center],
        )
        self.image = self.animations.get_first_frame()
        self.rect = pygame.Rect(self.obj_t.x, self.obj_t.y, *self.image.get_size())

    def update(self):
        """Move toward player, play squeak when charging, and deal contact damage."""
        super().update()
        self.move()
        self.rect.center = tuple(self.pos)

        if (
            now() - self.last_attack > self.attack_delay
            and distance(self.rect.center, self.game.player.rect.center) <= self.attack_range
        ):
            self.attack()

        if not self.sound_played and self.charging:
            self.game.mixer.play_fx("bat_squeak")
            self.sound_played = True

        self.animations.update()
        self.image = self.animations.get_image()

    def attack(self):
        """Deal melee contact damage."""
        super().deal_damage()

    def fake_move(self, body, *args):
        """Synchronize the pymunk body position with the vector position."""
        body.position = tuple(self.pos)

    def move(self):
        """Steer toward the player when within charge_range."""
        dt = self.game.dt()
        old_vel = self.vel.copy()
        if distance(tuple(self.pos), self.game.player.rect.center) < self.charge_range:
            to_player = self.game.player.rect.center - self.pos
            if to_player.length() > 0:
                desired = to_player.normalize() * self.speed
                turn_factor = 1.0 - (1.0 - self.rot_speed) ** (dt * 60.0)
                self.vel = old_vel.lerp(desired, min(1.0, max(0.0, turn_factor)))
                if self.change_direction():
                    self.vel.rotate_ip(5 * self.direction)
                if self.vel.length() > 0:
                    self.vel.scale_to_length(self.speed * dt * 10)
            self.charging = True
        else:
            self.charging = False

        if self.vel.length() > 0:
            self.angle = self.vel.as_polar()[1]
        self.pos += self.vel

    def rot_center(self, image):
        """Rotate the sprite frame to match flight heading."""
        rotated = pygame.transform.rotate(image, round(-self.angle - 90, 1))
        self.rect = rotated.get_rect(center=self.rect.center)
        return rotated

    def change_direction(self):
        """Return True during brief periodic steering perturbations."""
        elapsed = now() - self.last_change_direction
        if elapsed >= self.change_direction_time:
            if elapsed >= self.change_direction_time + 160:
                self.direction = -1 + 2 * random.randint(0, 1)
                self.change_direction_time = random.randint(400, 1400)
                self.last_change_direction = now()
            return True
        return False


class DemonBat(Bat):
    """Faster, higher-damage bat leaving a crimson afterimage trail."""

    def set_stats(self):
        """Configure demon bat stats."""
        self.health = 8
        self.speed = 50
        self.speed_norm = 30
        self.speed_zoom = 40 + random.random() * 20
        self.angle = 0
        self.rot_speed = 0.01
        self.rot_speed_norm = 0.02
        self.rot_speed_zoom = 0.03
        self.charge_range = 800
        self.attack_range = 40
        self.boom_range = 50
        self.damage = 8

    def create_body(self):
        """Load demon bat sprite and attach a PhantomTrail."""
        self.animations = Animator(
            {"flying": pygame.image.load(asset("enemies/bat/demon_bat_flying.png"))},
            60,
            mode="flying",
            transforms=[self.rot_center],
        )
        self.image = self.animations.get_first_frame()
        self.rect = pygame.Rect(self.obj_t.x, self.obj_t.y, *self.image.get_size())
        self.particles = PhantomTrail(self.game)

    def update(self):
        """Adjust turn/flight speed when close to the player and update trail."""
        if distance(tuple(self.pos), self.game.player.rect.center) < self.charge_range / 2:
            self.rot_speed = self.rot_speed_zoom
            self.speed = self.speed_zoom
        else:
            self.rot_speed = self.rot_speed_norm
            self.speed = self.speed_norm
        super().update()
        self.particles.update(self.image, self.rect.copy())

    def kill(self):
        """Clean up afterimage trail when killed."""
        super().kill()
        if self.particles is not None:
            self.particles.kill()
