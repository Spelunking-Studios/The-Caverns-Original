"""Camouflaged RockCreature enemy definition."""

import pygame
from pygame import Vector2 as Vec

from src.core.config import asset, now
from src.core.physics import Chain
from src.graphics import Animator
from src.util import distance_squared, print_stats

from .beetle import Beetle


class RockCreature(Beetle):
    """Legless ambush predator that hides until the player draws near."""

    challenge_rating = 2
    splatter_asset = "enemies/splat_brown.png"

    @print_stats
    def set_stats(self):
        """Configure RockCreature stats."""
        self.health = 25
        self.vel = Vec(2, 0)
        self.speed = 1500
        self.rot_speed = 0.03
        self.attack_range = 3500
        self.attack_delay = 200
        self.aggro_range = 30000
        self.debug_render = []

    def upgrade_stats(self, multiplier=1.5):
        """Scale RockCreature stats for hard mode."""
        self.health *= multiplier
        self.speed *= multiplier
        self.attack_range *= multiplier
        self.alert_radius *= multiplier
        self.attack_delay /= multiplier

    def make_body(self):
        """Build 2-segment rock creature body and ambush head animation."""
        self.angle = -135
        self.chain = Chain(
            self.game,
            self,
            2,
            (self.obj_t.x, self.obj_t.y),
            10,
            20,
            self.head_movement,
            ball_weight=6000,
        )
        self.chain.pos = self.pos
        self.last_ouch = 0

        names = ["head", "head_attack", "body"]
        self.images = [
            pygame.image.load(asset(f"enemies/rock creature/rock_creature_{name}.png"))
            for name in names
        ]
        self.animations = [
            Animator({"static": self.images[0], "attack": self.images[1]}, hide=True),
            Animator({"static": self.images[2]}),
        ]
        self.animations[0].set_callback("attack", self.deal_damage)
        self.rect = pygame.Rect(0, 0, 20, 20)

    def make_legs(self):
        """RockCreature has no legs."""
        self.legs = []

    def get_state(self):
        """Toggle between hidden searching state, aggro, and attack."""
        pos = self.chain.balls[0].body.position
        match self.state:
            case "aggro":
                if distance_squared(pos, self.game.player.body.position) > self.aggro_range + 10000:
                    self.state = "searching"
                    self.animations[0].hide = True
                    for animator in self.animations:
                        animator.clear_fx()
            case "searching":
                if distance_squared(pos, self.game.player.body.position) < self.aggro_range:
                    self.aggravate()
            case "attack":
                if now() - self.last_attack > self.attack_delay:
                    self.animations[0].set_mode("attack")
                else:
                    self.animations[0].set_mode("static")

    def head_movement(self, body, gravity, damping, dt):
        """Stay motionless while hidden; lunge toward player when aggroed."""
        pos = body.position
        match self.state:
            case "aggro":
                old_vel = Vec(body.velocity)
                if distance_squared(pos, self.game.player.rect.center) > self.attack_range:
                    to_player = self.game.player.rect.center - Vec(pos)
                    if to_player.length() > 0:
                        desired = to_player.normalize() * self.speed
                        vel = old_vel.lerp(desired, self.rot_speed)
                        if vel.length() > 0:
                            vel.scale_to_length(min(vel.length(), self.speed * dt * 1000))
                            self.angle = vel.as_polar()[1]
                            body.velocity = tuple(vel)
                else:
                    self.state = "attack"
            case "searching":
                body.velocity = (0, 0)
            case "attack":
                if distance_squared(pos, self.game.player.rect.center) > self.attack_range:
                    self.state = "aggro"
                    self.animations[0].set_mode("static")
                    self.animations[0].frame_x = 0

    def update_legs(self):
        """No legs to update."""

    def take_damage(self, dmg, pierce=0):
        """Remain invulnerable while disguised in searching state."""
        if self.state != "searching":
            super().take_damage(dmg, pierce=pierce)

    def aggravate(self):
        """Reveal head when aggravated."""
        super().aggravate()
        self.animations[0].hide = False

    def splat(self, light=False):
        """Spawn an unlit rock splatter."""
        super().splat(False)
